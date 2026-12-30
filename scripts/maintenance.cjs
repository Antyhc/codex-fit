// Pure offline checks. Only the scenario ID and answer style may leave the builder.
const FitMaintenance = (() => {
  "use strict";
  const choices = {
    issue: ["start","limits","wait","rules","rereads","overlap"],
    task: ["api","logs","dotnet","python","ui","large"]
  };
  const names = ["AGENTS.override.md","AGENTS.md","config.toml"];
  const commands = ["codex","git","rg","fastsh","ast-grep","ilspycmd",
    "python3","python","dotnet","node","cargo","pre-commit","betterleaks"];
  const issues = ["unavailable","too_large","skipped"];
  const hash = x => typeof x === "string" && /^[a-f0-9]{64}$/.test(x);
  const known = x => x === "missing" || hash(x);
  const count = x => Number.isInteger(x) && x >= 0 && x <= 512;
  const exact = (obj,keys) => obj && typeof obj === "object" && !Array.isArray(obj) &&
    Object.keys(obj).length === keys.length && keys.every(k=>Object.prototype.hasOwnProperty.call(obj,k));
  function requireValue(test, code="format") {
    if (!test) throw new Error(code);
  }
  function parse(text, max) {
    requireValue(typeof text === "string" && text.length <= max,"size");
    try { return JSON.parse(text.replace(/^\uFEFF/,"")); }
    catch { throw new Error("format"); }
  }

  function preferences(scenario, detail) {
    requireValue([...choices.issue,...choices.task].includes(scenario) &&
      ["short","steps"].includes(detail), "preference");
    return {format:"codex-fit/preferences/1", scenario, detail};
  }
  function readPreferences(text) {
    const data = parse(text,1024);
    // Flat enum-only format. Reject duplicate keys as well as added fields.
    requireValue(exact(data,["format","scenario","detail"]) &&
      data.format === "codex-fit/preferences/1" && text.split(":").length === 4, "preference");
    return preferences(data.scenario, data.detail);
  }
  function readSnapshot(text) {
    const s = parse(text,65536);
    requireValue(exact(s,["format","scope","location","system","time","version",
      "commands","files","candidate","mcp","skills"]) && s.format === "codex-fit/snapshot/1","snapshot");
    requireValue(["global","project"].includes(s.scope) && hash(s.location));
    requireValue(["Linux","Windows","Darwin","WSL","other"].includes(s.system));
    requireValue(typeof s.time === "string" && /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{3})?Z$/.test(s.time) &&
      Number.isFinite(Date.parse(s.time)) &&
      new Date(s.time).toISOString() === (s.time.length === 20 ? s.time.replace("Z",".000Z") : s.time));
    requireValue(s.version === null || (s.scope === "global" && typeof s.version === "string" &&
      /^\d{1,5}\.\d{1,5}\.\d{1,5}(?:-[a-z]+\.\d{1,5})?$/.test(s.version)));
    requireValue(Array.isArray(s.commands) && s.commands.every(k=>commands.includes(k)) &&
      new Set(s.commands).size === s.commands.length);
    requireValue(exact(s.files,names) && names.every(k=>known(s.files[k]) || issues.includes(s.files[k])));
    requireValue([null,"unknown",...names.slice(0,2)].includes(s.candidate) &&
      (!s.candidate || s.candidate === "unknown" || hash(s.files[s.candidate])));
    const skills = s.scope === "project" ? ["project"] : ["profile","user"];
    requireValue(exact(s.skills,skills) && skills.every(k=>s.skills[k] === null || count(s.skills[k])));
    const m = s.mcp;
    if (m !== null) {
      requireValue(hash(s.files["config.toml"]) && exact(m,["enabled","disabled","duplicates"]) &&
        count(m.enabled) && count(m.disabled) && m.enabled + m.disabled <= 512 && Array.isArray(m.duplicates));
      const ids = new Set();
      for (const group of m.duplicates) {
        requireValue(Array.isArray(group) && group.length > 1);
        for (const id of group) {
          requireValue(count(id) && id > 0 && id <= m.enabled + m.disabled && !ids.has(id));
          ids.add(id);
        }
      }
      requireValue(ids.size <= m.enabled);
    }
    return s;
  }

  // Parse only explicitly supported labels. Never follow a filename from a record.
  function readRecord(text) {
    requireValue(typeof text === "string" && text.length <= 16384, "size");
    const rows = new Map();
    for (const line of text.replace(/^\uFEFF/,"").split(/\r?\n/)) {
      if (!line.trim()) continue;
      const match = line.match(/^([a-f0-9]{64}|missing)  (before|after)\/(rules\.md|AGENTS(?:\.override)?\.md|config\.toml)$/);
      requireValue(match, "record");
      const [,value,side,raw] = match;
      const key = raw === "rules.md" ? "AGENTS.md" : raw;
      if (!rows.has(key)) rows.set(key,{});
      const pair = rows.get(key);
      requireValue(!pair[side] && (!pair.raw || pair.raw === raw), "record");
      pair.raw = raw;
      pair[side] = value;
    }
    requireValue(rows.size && [...rows.values()].every(row=>row.before && row.after), "record");
    return rows;
  }
  function compare(a,b,record=new Map()) {
    requireValue(a.scope === b.scope, "scope");
    requireValue(a.system === b.system && a.location === b.location, "location");
    // Older snapshots only recorded whole seconds. Compare at the coarser precision.
    const ambiguousOrder = (a.time.length === 20 || b.time.length === 20)
      ? a.time.slice(0,19) === b.time.slice(0,19) : a.time === b.time;
    requireValue(ambiguousOrder || Date.parse(a.time) < Date.parse(b.time), "order");
    const files = names.map(name=>{
      const x = a.files[name], y = b.files[name], entry = record.get(name);
      const state = !known(x) || !known(y) ? "unknown" : x === y ? "same" :
          x === "missing" ? "added" : y === "missing" ? "removed" : "edited";
      const proof = !entry ? "none" : state === "unknown" ? "unknown" :
        entry.before !== x ? "baseline" : entry.after !== y ? "drift" :
        x === "missing" && y === "missing" ? "absent" : "match";
      return {name,state,proof};
    });
    const first = a.commands, last = b.commands;
    const added = last.filter(k=>!first.includes(k)), lost = first.filter(k=>!last.includes(k));
    const kept = first.filter(k=>last.includes(k));
    const changedFiles = files.filter(f=>!["same","unknown"].includes(f.state));
    const changes = changedFiles.length;
    const verified = changedFiles.filter(f=>f.proof === "match").length;
    const unrecorded = changedFiles.filter(f=>f.proof === "none").map(f=>f.name);
    const mismatch = files.some(f=>!["none","match","absent"].includes(f.proof));
    const incompleteData = [a,b].some(s=>s.candidate === "unknown" || Object.values(s.skills).includes(null) ||
      (!s.mcp && s.files["config.toml"] !== "missing")) || files.some(f=>f.state === "unknown");
    const incomplete = incompleteData || verified < changes;
    const updated = !!a.version && !!b.version && a.version !== b.version;
    const skills = Object.keys(a.skills).filter(k=>a.skills[k] != null && b.skills[k] != null &&
      a.skills[k] !== b.skills[k]);
    const duplicates = b.mcp ? b.mcp.duplicates : [];
    return {files, changes, verified, unrecorded, ambiguousOrder, incompleteData,
      mismatch, incomplete, updated, skills, added, lost, kept, duplicates,
      changed: !!(changes || updated || added.length || lost.length || skills.length)};
  }
  function demo() {
    // The rule hashes are from docs/examples/rollback. All other fields are fictional.
    const start = {format:"codex-fit/snapshot/1",scope:"global",location:"a".repeat(64),system:"Windows",
      time:"2026-12-20T08:00:00Z",version:"0.1.0",commands:["codex","git","rg","python"],
      files:{"AGENTS.override.md":"missing",
        "AGENTS.md":"a68ae18fbde14c98692721328f49e13833878c4250bddd4f60a7c60bbce22258",
        "config.toml":"b".repeat(64)},candidate:"AGENTS.md",
      mcp:{enabled:2,disabled:1,duplicates:[]},skills:{profile:2,user:1}};
    const end = {...start, time:"2026-12-21T11:00:00Z",version:"0.2.0",commands:[...start.commands,"fastsh"],
      files:{...start.files,"AGENTS.md":"5bc64bdcba9d6e1764cb9772b7404ce0b2779685a21aa37398e72d4d5f85fe8f",
        "config.toml":"c".repeat(64)},mcp:{enabled:3,disabled:1,duplicates:[[1,4]]}};
    const receipt = start.files["AGENTS.md"]+"  before/rules.md\n"+end.files["AGENTS.md"]+"  after/rules.md";
    return [readSnapshot(JSON.stringify(start)),readSnapshot(JSON.stringify(end)),readRecord(receipt)];
  }
  return {choices,preferences,readPreferences,readSnapshot,readRecord,compare,demo};
})();
if (typeof module !== "undefined" && module.exports) module.exports = FitMaintenance;
