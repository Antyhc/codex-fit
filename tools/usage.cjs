// Shared by the offline page and the optional Node CLI. No file or network access.
const FitUsage = (() => {
  "use strict";
  const maxBytes = 16 * 1024 * 1024;
  const limit = 1e12;
  const measures = ["input", "cached", "uncached", "output", "reasoning", "total",
                    "duration_ms", "calls", "reads", "repeats"];
  const fields = ["version", "model", "effort", "conditions"];
  const actions = new Set(["command_execution", "file_change", "mcp_tool_call", "tool_call",
                           "collab_tool_call", "web_search", "dynamic_tool_call"]);
  const passive = new Set(["agent_message", "reasoning", "function_call_output", "todo_list",
                           "hook_prompt", "sub_agent_activity"]);
  const object = x => x !== null && typeof x === "object" && !Array.isArray(x);
  const number = x => Number.isSafeInteger(x) && x >= 0 && x <= limit;
  const fail = code => { throw new Error(code); };
  function parseJSON(text) {
    try { return JSON.parse(text); } catch { fail("format"); }
  }
  function count(x) {
    if (x == null) return null;
    return number(x) ? x : fail("counter");
  }
  function label(x) {
    if (x == null || x === "") return null;
    if (typeof x !== "string" || !x.trim() || x.length > 120) fail("format");
    return x.trim();
  }
  function choice(x, allowed, fallback = "unknown") {
    return x == null ? fallback : allowed.includes(x) ? x : fail("format");
  }
  // Missing values are never inferred from zero, total_tokens or another run.
  function counters(usage) {
    if (usage == null) usage = {};
    if (!object(usage)) fail("counter");
    const input = count(usage.input_tokens), cached = count(usage.cached_input_tokens);
    const output = count(usage.output_tokens), reasoning = count(usage.reasoning_output_tokens);
    if ((input !== null && cached > input) || (output !== null && reasoning > output)) fail("counter");
    const uncached = input === null || cached === null ? null : input - cached;
    const total = input === null || output === null ? null : input + output;
    return {input, cached, uncached, output, reasoning, total};
  }
  function sum(values) {
    if (!values.length || values.some(x => x == null)) return null;
    const n = values.reduce((a,b) => a+b, 0);
    return Number.isSafeInteger(n) ? n : fail("counter");
  }
  function metrics(rows, keys = measures) {
    return Object.fromEntries(keys.map(k => [k, sum(rows.map(r => r[k]))]));
  }
  function metadata(data) {
    const meta = Object.fromEntries(fields.map(k => [k, label(data[k])]));
    meta.quality = choice(data.quality, ["pass","fail","unknown"]);
    meta.activation = choice(data.activation, ["seen","not_seen","failed","unknown"]);
    meta.expected = choice(data.expected, ["on","off","unknown"]);
    meta.duration_ms = count(data.duration_ms);
    return meta;
  }
  function summary(data) {
    if (!object(data) || !label(data.task) || !number(data.trial) || !data.trial) fail("format");
    const status = choice(data.status, ["ok","partial","failed","missing"], "ok");
    const reads = count(data.reads), repeats = count(data.repeats);
    if (repeats !== null && (reads === null || repeats > Math.max(0, reads-1))) fail("counter");
    const usage = counters(data.usage);
    if (status === "missing" && (data.usage != null || data.calls != null)) fail("format");
    return {task:data.task.trim(), trial:data.trial, source:"summary", ...metadata(data), status,
            values:{...usage, reads, repeats, calls:count(data.calls)}};
  }
  function manual(usage, data = {}) {
    return {...summary({...data, usage, task:"one", trial:1}), source:"manual"};
  }

  // A hint only. Recognize standalone, successful, simple reads. Match the exact
  // command AND output in memory. An intervening write or unknown command clears it.
  function simpleCommand(item, doctor) {
    if (item.exit_code !== 0 || item.status !== "completed" ||
        typeof item.command !== "string" || typeof item.aggregated_output !== "string" ||
        !item.aggregated_output || item.command.length > 2048) return "";
    let cmd = item.command.trim();
    // PowerShell 7 often has a quoted absolute path with spaces on Windows.
    if (doctor) cmd = cmd.replace(/^"[^"\r\n]*[\\/](pwsh|powershell)\.exe" /i, "$1 ");
    const wrapped = cmd.match(/^(?:\S*[\\/])?(?:ba|z)?sh -lc (['"])(.*)\1$/);
    if (wrapped) cmd = wrapped[2];
    const ps = cmd.match(/^(?:\S*[\\/])?(?:pwsh|powershell)(?:\.exe)? (?:-NoProfile )?-Command "([^"]+)"$/i);
    if (ps) cmd = ps[1];
    // Windows CLI may quote the entire -Command argument with single quotes.
    const literal = cmd.match(/^(?:\S*[\\/])?(?:pwsh|powershell)(?:\.exe)? (?:-NoProfile )?-Command '([^']+)'$/i);
    if (literal && doctor) cmd = literal[1];
    if (/[\n\r;&|<>$*?()[\]{}!]/.test(cmd) || cmd.includes(String.fromCharCode(96))) return "";
    return cmd;
  }
  function readLike(cmd) {
    return /^(?:cat(?: --)?|(?:head|tail) -n \d+|sed -n ['"]?\d+(?:,\d+)?p['"]?|Get-Content(?: -LiteralPath| -Path)?) +(?:[^\s'"]+|'[^']+'|"[^"]+")$/i.test(cmd);
  }
  function trace(text, observer) {
    let thread = null, open = false, failed = false, complete = true, known = true;
    // Some CLI builds emit a generic exec wrapper around a real shell command.
    let wrapper = null, nested = false;
    const turns = [], tools = new Map(), pending = new Map(), done = new Set(), seen = new Map();
    let calls = 0, reads = 0, repeats = 0, lines = 0;
    for (const line of text.split(/\r?\n/)) {
      if (!line.trim()) continue;
      if (++lines > 100000) fail("size");
      const e = parseJSON(line);
      if (!object(e)) fail("format");
      if (e.type === "thread.started") {
        if (thread || lines !== 1 || !label(e.thread_id)) fail("stream");
        thread = e.thread_id;
      } else if (!thread) {
        fail("stream");
      } else if (!open && !failed && !turns.length && e.type === "item.completed" &&
                 e.item?.type === "error" && e.item.severity === "warning") {
        // Startup notices can precede the first turn. Never export their contents.
        continue;
      } else if (e.type === "turn.started") {
        if (open || failed) fail("stream");
        open = true;
        done.clear();
        wrapper = null;
        nested = false;
        if (observer?.doctor) {
          seen.clear();
          observer.reset();
        }
      } else if (e.type === "turn.completed") {
        if (!open || failed) fail("stream");
        open = false;
        turns.push(counters(e.usage));
        if (pending.size) known = false;
        pending.clear();
      } else if (e.type === "error" || e.type === "turn.failed") {
        failed = true;
        open = false;
      } else if (open && ["item.started","item.updated","item.completed"].includes(e.type) && object(e.item)) {
        const item = e.item, kind = item.type, id = item.id;
        if (passive.has(kind)) continue;
        if (!actions.has(kind) || typeof id !== "string" || !id || done.has(id)) {
          known = false;
          continue;
        }
        if (pending.has(id) && (pending.get(id) !== kind || e.type === "item.started")) known = false;
        if (e.type !== "item.completed") {
          if (e.type === "item.started" && kind === "tool_call" && item.tool === "exec" && !pending.size) {
            wrapper = id;
            nested = false;
          }
          pending.set(id,kind);
          continue;
        }
        const wrapped = wrapper !== null && kind === "command_execution" &&
          pending.has(id) && pending.has(wrapper) && pending.size === 2;
        pending.delete(id);
        done.add(id);
        if (id === wrapper) {
          wrapper = null;
          if (nested && item.tool === "exec") continue;
        }
        if (wrapped) nested = true;
        calls++;
        if (kind === "mcp_tool_call") {
          if (![item.server,item.tool].every(v => typeof v === "string" && v && !v.includes("/"))) {
            known = false;
          } else {
            const key = item.server + "/" + item.tool;
            const toolError = object(item.result) && (item.result.isError === true || item.result.is_error === true);
            const state = item.status === "failed" || item.error || toolError ? "failed" :
                          item.status === "completed" ? "seen" : "unknown";
            if (tools.get(key) !== "failed") tools.set(key,state);
          }
        }
        const cmd = kind === "command_execution" ? simpleCommand(item,observer?.doctor) : "";
        observer?.record(item, cmd);
        if (readLike(cmd)) {
          reads++;
          if (seen.get(item.command) === item.aggregated_output) repeats++;
          seen.set(item.command,item.aggregated_output);
        } else {
          seen.clear();
        }
      } else {
        complete = false;
      }
    }
    if (!thread) fail("stream");
    const status = failed ? "failed" : open || !turns.length || !complete ? "partial" : "ok";
    const usage = metrics(turns, ["input","cached","uncached","output","reasoning","total"]);
    if (Object.values(usage).some(x => x !== null && x > 2*limit)) fail("counter");
    const counted = known && status === "ok";
    return {source:"cli", task:"one", trial:1, ...metadata({}), status, thread, tools,
            turns:turns.length, values:{...usage, calls:counted ? calls : null,
            reads:counted && reads ? reads : null, repeats:counted && reads ? repeats : null}};
  }
  function parse(text) {
    return decode(text);
  }
  function decode(text, observer) {
    if (typeof text !== "string" || text.length > maxBytes) fail("size");
    text = text.replace(/^\uFEFF/,"").trim();
    if (!text) fail("format");
    // A summary is an explicit document. Never search arbitrary session logs for usage.
    let doc;
    try { doc = JSON.parse(text); } catch { /* JSONL is checked line by line below. */ }
    if (object(doc) && doc.format === "codex-fit/1") {
      if (!Array.isArray(doc.runs) || !doc.runs.length || doc.runs.length > 500) fail("format");
      return doc.runs.map(summary);
    }
    return [trace(text, observer)];
  }
  // The same validated completions feed --output-stats and Doctor. A command
  // stays in memory only for matching, never in the returned diagnostics.
  function inspect(text, doctor) {
    const encoder = new TextEncoder();
    const stats = {count:0, totalBytes:0, over16KiB:0, maxBytes:0, missing:0};
    let polls = 0, repeatedPolls = 0, failedCommands = 0, unknownCommand = false;
    let last = null, streak = 0, wait = false;
    function reset() { last = null; streak = 0; }
    function record(item, cmd) {
      if (item.type !== "command_execution") return reset();
      const output = item.aggregated_output;
      if (typeof output === "string") {
        const bytes = encoder.encode(output).byteLength;
        stats.count++;
        stats.totalBytes += bytes;
        if (bytes > 16 * 1024) stats.over16KiB++;
        stats.maxBytes = Math.max(stats.maxBytes, bytes);
      } else {
        stats.missing++;
      }
      if (!doctor) return;
      if (item.status === "failed" || (Number.isSafeInteger(item.exit_code) && item.exit_code !== 0)) {
        failedCommands++;
      } else if (item.status !== "completed" || item.exit_code !== 0 || typeof item.command !== "string") {
        unknownCommand = true;
      }
      // Only consecutive, successful checks with identical non-empty results.
      // Exclude pipelines, watch mode and arbitrary commands mentioning status.
      if (!/^(?:git status(?: (?:-s|-b|--short|--branch|--porcelain(?:=v[12])?))*|gh (?:run view|pr checks)(?: \d+)?(?: --json [\w,]+)?)$/i.test(cmd)) return reset();
      polls++;
      if (last && last.command === item.command && last.aggregated_output === output) {
        repeatedPolls++;
        if (++streak >= 2) wait = true;
      } else {
        streak = 0;
      }
      last = item;
    }
    const runs = decode(text, {doctor, reset, record});
    const measured = runs[0].source === "cli" && runs[0].values.calls !== null;
    return {runs, stats:measured ? stats : null, polls, repeatedPolls, failedCommands, unknownCommand, wait};
  }
  function withOutputStats(text) {
    const {runs,stats} = inspect(text,false);
    return {runs,stats};
  }
  function doctor(text) {
    if (typeof text !== "string" || text.length > maxBytes || new TextEncoder().encode(text).byteLength > maxBytes) fail("size");
    const {runs:[run],stats,polls,repeatedPolls,failedCommands,unknownCommand,wait} = inspect(text,true);
    if (run.source !== "cli") fail("stream");
    const {status,turns} = run;
    const values = status === "ok" ? run.values : metrics([],Object.keys(run.values));
    // One conservative suggestion. A nonzero exit can be intentional (e.g. grep).
    // A repeat is a clue, never a measurement of wasted tokens or lost quota.
    const recommendation = status === "failed" ? "failure" :
      !stats ? "incomplete" : failedCommands ? "failure" :
      wait ? "wait" : values.repeats ? "reads" : stats.over16KiB ? "large" :
      unknownCommand || stats.missing || values.total === null ? "missing" : "none";
    return {status,turns,values,outputStats:stats,polls:stats ? polls : null,
            repeatedPolls:stats ? repeatedPolls : null,
            failedCommands:stats && !unknownCommand ? failedCommands : null,recommendation};
  }
  function delta(a,b) {
    if (a == null || b == null || !a) return null;
    return 100 * (b-a) / a;
  }
  function spread(nums) {
    const sorted = nums.filter(Number.isFinite).sort((a,b) => a-b);
    const n = sorted.length;
    return n ? {min:sorted[0], median:(sorted[Math.floor((n-1)/2)]+sorted[Math.floor(n/2)])/2,
                max:sorted[n-1], n} : null;
  }
  // Explicit allowlist for the report. Never include chat text, paths, command
  // strings, task keys, thread IDs, tool names or user-supplied metadata values.
  function reportRow(run, target) {
    if (!run) return {status:"missing", quality:"unknown", activation:"unknown", values:{}};
    const values = {...run.values, duration_ms:run.duration_ms};
    let activation = run.activation;
    if (target && run.source === "cli") {
      activation = run.tools.get(target) || (values.calls == null ? "unknown" : "not_seen");
    }
    return {status:run.status, quality:run.quality, source:run.source, activation, values, turns:run.turns};
  }
  // Compare sums, so a task with several trials is removed as a whole. A flat
  // result is a direction in its own right. An undefined ratio has no direction.
  function sensitivity(rows) {
    const change = delta(sum(rows.map(r => r.a.values.total)), sum(rows.map(r => r.b.values.total)));
    const influence = [];
    if (change == null) return {change, influence};
    const tasks = new Set(rows.map(r => r.task));
    if (tasks.size > 1) {
      for (const task of tasks) {
        const subset = rows.filter(r => r.task !== task);
        const ratio = delta(sum(subset.map(r=>r.a.values.total)),sum(subset.map(r=>r.b.values.total)));
        const flip = ratio != null && Math.sign(change) !== Math.sign(ratio);
        influence.push({task, change:ratio, flip});
      }
    }
    return {change, influence};
  }
  // Keep the original runs private. Both reports use the same validated trial
  // keys and flags, but only the sanitized row can leave the pairing step.
  function pairRuns(a, b, target) {
    if (target && !/^[^/\s]{1,120}\/[^/\s]{1,120}$/.test(target)) fail("target");
    if (target && ![...a,...b].some(r=>r.source==="cli")) fail("target");
    const groups = new Map(), tasks = new Map();
    for (const [side, runs] of [["a",a],["b",b]]) {
      for (const run of runs) {
        const key = JSON.stringify([run.task,run.trial]);
        if (!tasks.has(run.task)) tasks.set(run.task,tasks.size+1);
        if (!groups.has(key)) groups.set(key,{task:tasks.get(run.task), trial:run.trial});
        const entry = groups.get(key);
        if (entry[side]) fail("duplicate");
        entry[side] = run;
      }
    }
    if (!groups.size) fail("format");
    const pairs = [];
    for (const {task,trial,a:left,b:right} of groups.values()) {
      const flags = new Set(), x = reportRow(left,target), y = reportRow(right,target);
      const expected = right ? right.expected : "unknown";
      for (const run of [x,y]) {
        if (run.status !== "ok") flags.add(run.status);
        else if (run.values.total == null) flags.add("usage");
        if (run.quality === "fail") flags.add("quality");
        if (run.quality === "unknown" && run.status === "ok") flags.add("ungraded");
      }
      if (left && right) {
        if (left.thread && left.thread === right.thread) flags.add("same_thread");
        if (left.source !== right.source) flags.add("source");
        for (const key of fields) {
          if (!left[key] || !right[key]) flags.add("unverified");
          else if (left[key] !== right[key]) flags.add(key);
        }
        if (left.expected !== "unknown" && left.expected !== expected) flags.add("expectation");
        if (x.activation === "failed" || y.activation === "failed") flags.add("tool_failed");
        if (x.activation === "seen") flags.add("baseline_active");
        if (expected === "on" && y.activation === "not_seen") flags.add("not_used");
        if (expected === "off" && y.activation === "seen") flags.add("unexpected");
        if (expected === "unknown" || x.activation === "unknown" || y.activation === "unknown") flags.add("unknown_tool");
      }
      const usable = [x,y].every(r => r.status === "ok" && r.values.total != null);
      if (usable && !x.values.total) flags.add("zero_base");
      const change = usable ? delta(x.values.total,y.values.total) : null;
      const row = {task, trial, a:x, b:y, expected, flags:[...flags], change};
      pairs.push({row,left,right});
    }
    return pairs;
  }
  function compare(a, b, target = "") {
    const rows = pairRuns(a,b,target).map(pair=>pair.row);
    const all = new Set(rows.flatMap(r=>r.flags));
    const totals = {};
    for (const side of ["a","b"]) {
      const runs = rows.map(r => r[side]);
      totals[side] = metrics(runs.map(run => run.status === "ok" ? run.values : {}));
    }
    const change = delta(totals.a.total,totals.b.total);
    if (totals.a.total === 0) all.add("zero_base");
    if (change < 0 && totals.a.uncached != null && totals.b.uncached > totals.a.uncached) all.add("cache");
    const influence = change == null ? [] : sensitivity(rows).influence;
    if (influence.some(item => item.flip)) all.add("sensitive");
    if (rows.some(r => r.change < 0) && rows.some(r => r.change > 0)) all.add("conflicting");
    const clean = rows.filter(r => !r.flags.length);
    // Keep the original result visible. A clean subset is a diagnostic only.
    const checked = clean.length === rows.length ? {change, influence} : sensitivity(clean);
    return {pairs:rows.length, matched:clean.length, matchedChange:checked.change,
            matchedInfluence:checked.influence, totals, change, spread:spread(rows.map(r=>r.change)),
            flags:[...all], influence, rows};
  }
  // Pay for every recorded attempt, even a rejected answer. Explicit totals
  // for failed summary runs count, but an interrupted CLI can omit the last turn.
  function allAttempts(runs) {
    const present = runs.filter(r=>r && r.status !== "missing");
    const accepted = present.filter(r=>r.status === "ok" && r.quality === "pass").length;
    const total = present.length !== runs.length ? null : sum(present.map(r=>r.status === "ok" || (r.source === "summary" && r.status === "failed")
      ? r.values.total : null));
    const graded = present.every(r=>r.status !== "ok" || r.quality !== "unknown");
    return {attempts:present.length, accepted, total,
            tokensPerAccepted:graded && accepted && total !== null ? total / accepted : null};
  }
  function trialStability(task, pairs) {
    const flags = new Set(), clean = [], conditions = new Set();
    for (const {row,left,right} of pairs) {
      const {a,b} = row;
      if (a.status !== "ok" || b.status !== "ok" || a.values.total == null || b.values.total == null) {
        flags.add("missing");
      }
      if (!left || !right) continue;
      const quality = a.quality === "pass" && b.quality === "pass";
      const active = left.expected === "on" && right.expected === "on" &&
                     a.activation === "not_seen" && b.activation === "seen";
      if (!quality) flags.add("quality");
      if (!active) flags.add("activation");
      if (row.flags.some(k=>fields.includes(k) || ["source","same_thread","unverified"].includes(k))) {
        flags.add("conditions");
      }
      if (a.values.total === 0 || b.values.total === 0) flags.add("zero");
      if (!quality || !active || row.flags.some(k=>k !== "zero_base")) continue;
      conditions.add(JSON.stringify([left.source,...fields.map(k=>left[k])]));
      clean.push(row);
    }
    // Matching within each A/B pair does not make different setups comparable
    // across trials. Do not select one of several configurations post hoc.
    if (conditions.size > 1) {
      flags.add("conditions");
      clean.length = 0;
    }
    let baselineSpread = null, candidateSpread = null, change = null;
    if (clean.length < 2) {
      flags.add("insufficient");
    } else {
      const a = clean.map(r=>r.a.values.total), b = clean.map(r=>r.b.values.total);
      baselineSpread = delta(Math.min(...a),Math.max(...a));
      candidateSpread = delta(Math.min(...b),Math.max(...b));
      change = delta(sum(a),sum(b));
      if (clean.some(r=>r.change < 0) && clean.some(r=>r.change > 0)) flags.add("conflicting");
      if (change !== null && [baselineSpread,candidateSpread].some(n=>n !== null && Math.abs(change) <= n)) {
        flags.add("within_spread");
      }
    }
    return {task,pairs:pairs.length,matched:clean.length,baselineSpread,candidateSpread,change,flags:[...flags]};
  }
  function stability(a,b,target = "") {
    const pairs = pairRuns(a,b,target), groups = new Map();
    for (const pair of pairs) {
      const task = pair.row.task;
      if (!groups.has(task)) groups.set(task,[]);
      groups.get(task).push(pair);
    }
    return {a:allAttempts(pairs.map(p=>p.left)), b:allAttempts(pairs.map(p=>p.right)),
            tasks:Array.from(groups,([task,rows])=>trialStability(task,rows))};
  }
  // Four synthetic tasks. The fourth accounts for the entire reduction, yet
  // there is no evidence that the candidate ran on that task.
  function demo() {
    const data = [
      [[9600,7200,400,15,7,3,1],[14600,12000,400,19,8,2,0],[7000,5200,1000,9,5,2,0],[26000,22500,1000,41,12,6,3]],
      [[10500,7100,500,17,7,3,1],[14600,10800,400,17,7,2,0],[7500,6000,1000,10,5,1,0],[14500,10700,1000,23,6,4,0]]
    ];
    return data.map((side,s) => side.map(([input,cached,output,time,calls,reads,repeats],i) =>
      summary({task:"demo"+i, trial:1, version:"sample", model:"sample", effort:"medium",
        conditions:"same", quality:"pass", activation:s && i<2 ? "seen":"not_seen",
        expected:i===2 ? "off":"on", duration_ms:time*1000, calls, reads, repeats,
        usage:{input_tokens:input, cached_input_tokens:cached, output_tokens:output,
               reasoning_output_tokens:output/2}})));
  }
  return {parse, compare, manual, metadata, maxBytes, delta, demo, doctor, withOutputStats, stability};
})();
if (typeof module !== "undefined" && module.exports) module.exports = FitUsage;
