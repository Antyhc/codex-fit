"use strict";
const {test} = require("node:test");
const assert = require("node:assert/strict");
const {spawnSync} = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const fit = require("../tools/usage.cjs");

const usage = {input_tokens:1000, cached_input_tokens:800, output_tokens:150,
               reasoning_output_tokens:100, cache_write_input_tokens:25};
const record = {task:"private-task", trial:1, version:"private-cli", model:"private-model", effort:"medium",
                conditions:"private-test", quality:"pass", activation:"not_seen", expected:"on",usage};
const summary = (...rows) => fit.parse(JSON.stringify({format:"codex-fit/1", runs:rows}));
const run = (changes={}) => summary({...record,...changes});
const candidate = (changes={}) => run({activation:"seen", ...changes});
const jsonl = rows => rows.map(e=>JSON.stringify(e)).join("\r\n");
const start = {type:"thread.started", thread_id:"private-chat"};
const turn = {type:"turn.started"};
const end = {type:"turn.completed",usage};
const event = (id,kind,fields={},state="completed") => ({type:"item."+state,item:{type:kind,id,...fields}});
const cmd = (id,command="cat private-file",output="private-text",extra={}) =>
  event(id,"command_execution",{command,aggregated_output:output,status:"completed",exit_code:0,...extra});
const cli = (...commands) => fit.parse(jsonl([start,turn,...commands,end]));
const mcp = {server:"private-server", tool:"private-tool", arguments:{input:"private-input"}};
const name = mcp.server+"/"+mcp.tool;
const target = (...args) => fit.compare([],cli(...args),name).rows[0].b.activation;

test("usage belongs to a completed turn, nested counters are never added back",()=>{
  const [row] = fit.parse("\uFEFF"+jsonl([start,turn,end,turn,end]));
  assert.equal(row.turns,2);
  assert.deepEqual(row.values,{input:2000,cached:1600,uncached:400,output:300,reasoning:200,total:2300,
                               calls:0,reads:null,repeats:null});
});
test("no cache count means unknown, while zero is a measurement",()=>{
  const a = fit.manual({input_tokens:0,output_tokens:0}), b=fit.manual({...usage,cached_input_tokens:0});
  assert.equal(a.values.cached,null);
  assert.equal(a.values.uncached,null);
  assert.equal(b.values.uncached,1000);
  assert.equal(fit.compare([a],[b]).change,null);
  assert(fit.compare([a],[b]).flags.includes("zero_base"));
});
test("invalid metrics and contradictory counters are rejected",()=>{
  for(const key of Object.keys(usage).filter(k=>k!=="cache_write_input_tokens")){
    for(const n of ["1",false,1.1,-1,Number.MAX_SAFE_INTEGER]) assert.throws(()=>fit.manual({...usage,[key]:n}),/counter/);
  }
  assert.throws(()=>fit.manual({...usage,cached_input_tokens:1001}),/counter/);
  assert.throws(()=>fit.manual({...usage,reasoning_output_tokens:151}),/counter/);
  assert.throws(()=>run({reads:1,repeats:1}),/counter/);
  assert.throws(()=>run({activation:"private"}),/format/);
});
test("missing and partial turns suppress full totals, with no silent dropping",()=>{
  const a = fit.parse(jsonl([start,turn,end,turn,{type:"turn.completed",usage:{input_tokens:1}}]));
  assert.equal(a[0].values.total,null);
  assert.equal(a[0].values.input,1001);
  assert.equal(a[0].values.cached,null);
  assert(fit.compare(a,cli()).flags.includes("usage"));
  for(const status of ["partial","failed"]){
    const trace = [start,turn,end,turn];
    if(status==="failed") trace.push({type:"turn.failed",error:{message:"private-error"}});
    const report = fit.compare(fit.parse(jsonl(trace)),cli());
    assert(report.flags.includes(status));
    assert.equal(report.change,null);
    assert.equal(report.totals.a.total,null);
    assert.equal(report.matched,0);
  }
});
test("unrelated rollouts, mixed threads and malformed streams are refused",()=>{
  for(const text of ["", "not-json", "{", "[]", '{"type":"event_msg"}', jsonl([start,turn,start,end]),
                     jsonl([start,end]),jsonl([start,turn,end,end]),jsonl([start,turn,end])+"\n{"])
    assert.throws(()=>fit.parse(text));
  assert.equal(fit.parse(jsonl([start,turn,{type:"new.unknown"},end]))[0].status,"partial");
  assert(fit.compare(cli(),cli()).flags.includes("same_thread"));
});
test("completed calls counted once, function returns are not calls",()=>{
  const a=cli(event("1","mcp_tool_call",mcp,"started"),event("1","mcp_tool_call",mcp,"updated"),
              event("1","mcp_tool_call",{...mcp,status:"completed"}),cmd("2"),
              event("3","function_call_output"),event("4","agent_message",{text:"private-message"}));
  assert.equal(a[0].values.calls,2);
  const report=fit.compare(a,run({task:"one"}),name);
  assert(report.flags.includes("baseline_active"));
  assert(report.flags.includes("source"));
  assert(!JSON.stringify(report).includes("private-"));
});
test("MCP evidence uses the exact server and tool, failure is distinct",()=>{
  const ok=event("1","mcp_tool_call",{...mcp,status:"completed"});
  assert.equal(target(ok),"seen");
  assert.equal(target(event("2","agent_message",{text:name})),"not_seen");
  assert.equal(target(event("2","mcp_tool_call",{...mcp,tool:mcp.tool+"x",status:"completed"})),"not_seen");
  assert.equal(target(event("2","mcp_tool_call",{...mcp,status:"failed"}),ok),"failed");
  assert.equal(target(event("3","mcp_tool_call",{...mcp,status:"completed",result:{isError:true}})),"failed");
  assert.equal(target(event("2","mcp_tool_call",mcp,"started")),"unknown");
  assert.equal(target(event("2","future_kind")),"unknown");
  assert.equal(cli(event("1","tool_call"),event("1","tool_call"))[0].values.calls,null);
  assert.throws(()=>fit.compare([],cli(),"private-tool"),/target/);
  assert.throws(()=>fit.compare(run(),candidate(),name),/target/);
});
test("repeated reads require the same command, range and output",()=>{
  const sh="/bin/bash -lc 'cat private-file'";
  const a=cli(cmd("1",sh),cmd("2",sh),cmd("3",sh,"different"),cmd("4","head -n 40 foo"),
              cmd("5","head -n 60 foo"),cmd("6","Get-Content 'one file'"),cmd("7","Get-Content 'one file'"));
  assert.equal(a[0].values.reads,7);
  assert.equal(a[0].values.repeats,2);
  assert.equal(cli(cmd("1"),event("2","file_change"),cmd("3"))[0].values.repeats,0);
  assert.equal(cli(cmd("1"),cmd("2","other tool"),cmd("3"))[0].values.repeats,0);
  for (const command of ["cat x && cat y","cat a b","cat file | sort","cat file > data","cat *.js"])
    assert.equal(cli(cmd("1",command),cmd("2",command))[0].values.reads,null);
  assert.equal(cli(cmd("1","cat data","text",{exit_code:1}))[0].values.reads,null);
});
test("pairs are matched by independent task and trial identifiers, order is irrelevant",()=>{
  const second={...record,task:"two",expected:"off"}, first={...record,activation:"seen"};
  const r=fit.compare(summary(record,second),summary(second,first));
  assert.equal(r.matched,2);
  assert.deepEqual(r.flags,[]);
  assert.equal(r.change,0);
  assert.throws(()=>fit.compare(summary(record,record),candidate()),/duplicate/);
  const incomplete=fit.compare(summary(record,second),candidate());
  assert.equal(incomplete.pairs,2);
  assert.equal(incomplete.matched,1);
  assert(incomplete.flags.includes("missing"));
  assert.equal(incomplete.change,null);
  assert.equal(fit.compare(run(),candidate({trial:2})).pairs,2);
});
test("no verdict from mismatched conditions or quality loss",()=>{
  for(const key of ["model","version","effort","conditions"]) {
    const report=fit.compare(run(),candidate({[key]:"other"}));
    assert(report.flags.includes(key));
    assert.equal(report.matched,0);
    assert(fit.compare(run(),candidate({[key]:null})).flags.includes("unverified"));
  }
  for(const [changes,flag] of [[{quality:"fail"},"quality"],[{quality:"unknown"},"ungraded"],
      [{activation:"unknown"},"unknown_tool"],[{activation:"failed"},"tool_failed"],
      [{activation:"not_seen"},"not_used"],[{expected:"off"},"unexpected"]]){
    const report=fit.compare(run(),candidate(changes));
    assert(report.flags.includes(flag));
    assert.equal(report.matched,0);
  }
});
test("one task dominates the total, aggregate change and median have opposite signs",()=>{
  const report=fit.compare(...fit.demo());
  assert.equal(report.totals.a.total,60000);
  assert.equal(report.totals.b.total,50000);
  assert.equal(report.influence.length,4);
  assert(report.change<0 && report.spread.median>0);
  assert.deepEqual(report.influence.filter(t=>t.flip).map(t=>t.task),[4]);
  assert.equal(report.matched,3);
  assert.equal(report.matchedChange,100*1500/33000);
  assert.deepEqual(report.matchedInfluence.map(t=>t.task),[1,2,3]);
  assert(report.matchedInfluence.every(t=>!t.flip));
  for(const code of ["cache","sensitive","not_used"]) assert(report.flags.includes(code));
});
function series(a,b,options=[]) {
  const side=(values,candidate)=>summary(...values.map((input_tokens,i)=>({
    ...record,task:"case"+i,usage:{input_tokens,output_tokens:0},
    ...(candidate ? {activation:"seen",...options[i]} : {})
  })));
  return fit.compare(side(a,false),side(b,true));
}
test("a flat total can hide opposite changes, unlike identical runs",()=>{
  const offset=series([100,100],[50,150]);
  assert.equal(offset.change,0);
  assert(offset.flags.includes("conflicting"));
  assert(offset.flags.includes("sensitive"));
  assert.deepEqual(offset.influence,[{task:1,change:50,flip:true},{task:2,change:-50,flip:true}]);
  assert.deepEqual(offset.matchedInfluence,offset.influence);
  const same=series([100,100],[100,100]);
  assert.deepEqual(same.flags,[]);
  assert(same.influence.every(row=>!row.flip));
  assert.deepEqual(series([100,100],[100,120]).influence.map(t=>t.flip),[false,true]);
});
test("a zero baseline in one pair surfaces in the report without erasing valid totals",()=>{
  const r=series([0,100],[10,115]);
  assert.deepEqual(r.rows[0].flags,["zero_base"]);
  assert(r.flags.includes("zero_base"));
  assert.equal(r.change,25);
  assert.equal(r.spread.n,1);
  assert.equal(r.matched,1);
  assert.equal(r.matchedChange,15);
  assert.deepEqual(r.influence[1],{task:2,change:null,flip:false});
  const zero=series([0,0],[10,15]);
  assert.equal(zero.matchedChange,null);
  assert.equal(zero.change,null);
  assert.deepEqual(zero.matchedInfluence,[]);
});
test("sensitivity of unflagged pairs uses their own baseline, tasks and direction",()=>{
  const r=series([100,100,100],[15,150,60],[{quality:"fail"}]);
  assert.equal(r.change,-25);
  assert.equal(r.matchedChange,5);
  assert.deepEqual(r.matchedInfluence,[{task:2,change:-40,flip:true},{task:3,change:50,flip:false}]);
  assert.equal(r.influence.find(row=>row.task===2).flip,false);
  const incomplete=series([100,100,100],[15,150,60],[{status:"partial"}]);
  assert.equal(incomplete.change,null);
  assert.deepEqual(incomplete.influence,[]);
  assert.equal(incomplete.matchedChange,5);
  assert.deepEqual(incomplete.matchedInfluence,r.matchedInfluence);
});
test("opposite trials of a single task are reported without a fictitious task removal",()=>{
  const attempts = (values,activation)=>summary(...values.map((input_tokens,i)=>({
    ...record,trial:i+1,activation,usage:{input_tokens,output_tokens:0}
  })));
  const report=fit.compare(attempts([100,100],"not_seen"),attempts([50,150],"seen"));
  assert.equal(report.matchedChange,0);
  assert.deepEqual(report.influence,[]);
  assert(report.flags.includes("conflicting"));
  assert(!report.flags.includes("sensitive"));
});
test("sensitivity removes every trial of a task and keeps other trials",()=>{
  const rows=[record,{...record,trial:2},{...record,task:"second"}];
  const r=fit.compare(summary(...rows),summary(...rows.map((x,i)=>({...x,activation:"seen",
                  usage:{input_tokens:i===2?1150:900,output_tokens:150}}))));
  assert.equal(r.influence.length,2);
  assert.equal(r.influence[0].flip,true);
  assert.equal(r.spread.n,3);
  assert.equal(r.totals.b.uncached,null);
});
test("CLI exposes no raw input, target, private path or parsing exception text",()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),"fit-"));
  const file=path.join(dir,"private-path");
  const invoke=()=>spawnSync(process.execPath,["tools/compare.cjs",file,file,"--mcp",name],{encoding:"utf8"});
  try {
    fs.writeFileSync(file,jsonl([start,turn,cmd("1"),end]));
    let r=invoke();
    assert.equal(r.status,0);
    assert(JSON.parse(r.stdout).flags.includes("same_thread"));
    assert(!r.stdout.includes("private-"));
    fs.writeFileSync(file,"{private-text");
    r=invoke();
    assert.equal(r.status,2);
    assert(!r.stderr.includes("private-"));
    fs.unlinkSync(file);
    assert(!invoke().stderr.includes("private-"));
  } finally { fs.rmSync(dir,{recursive:true,force:true}); }
});

test("the two downloadable examples reproduce the offline demo",()=>{
  const files=["A","B"].map(key=>fit.parse(fs.readFileSync("docs/examples/usage/"+key+".json","utf8")));
  assert.deepEqual(fit.compare(...files),fit.compare(...fit.demo()));
});

// Invoke the real CLI against synthetic streams outside the project.
function compareFiles(t, left, right=left) {
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),"fit-stats-"));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const files=[left,right].map((text,i)=>{
    const file=path.join(dir,"private-path-"+i);
    fs.writeFileSync(file,text);
    return file;
  });
  return (...args)=>spawnSync(process.execPath,["tools/compare.cjs",...files,...args],{encoding:"utf8"});
}
const stream=(...items)=>jsonl([start,turn,...items,end]);
function stats(t, left, right=left) {
  const r=compareFiles(t,left,right)("--output-stats");
  assert.equal(r.status,0,r.stderr);
  return JSON.parse(r.stdout).outputStats;
}

test("output stats are opt-in and preserve comparison and MCP results",t=>{
  const text=stream(cmd("1"),cmd("2"),event("3","mcp_tool_call",{...mcp,status:"completed"}));
  const invoke=compareFiles(t,text);
  for (const flags of [[],["--mcp",name]]) {
    const plain=invoke(...flags);
    const expected={demo:false,...fit.compare(fit.parse(text),fit.parse(text),flags[1])};
    assert.equal(plain.status,0);
    assert.equal(plain.stdout,JSON.stringify(expected,null,2)+"\n");
    const result=invoke(...flags,"--output-stats");
    assert.equal(result.status,0);
    const {outputStats,...rest}=JSON.parse(result.stdout);
    assert.deepEqual(rest,expected);
    assert.equal(outputStats.a.count,2);
    assert.equal(rest.rows[0].a.values.repeats,1);
    if (flags.length) assert.equal(invoke("--output-stats",...flags).stdout,result.stdout);
  }
});
test("the 16 KiB boundary is exclusive and each side has its own totals",t=>{
  const exact="x".repeat(16384);
  const out=stats(t,stream(cmd("1","foo",exact)),stream(cmd("1","bar",exact+"x"),cmd("2","baz","abc")));
  assert.deepEqual(out.a,{count:1,totalBytes:16384,over16KiB:0,maxBytes:16384,missing:0});
  assert.deepEqual(out.b,{count:2,totalBytes:16388,over16KiB:1,maxBytes:16385,missing:0});
});
test("output size uses decoded UTF-8 bytes including newlines",t=>{
  const input="\uFEFF"+stream(cmd("1","foo","ёж🙂\n"),cmd("2","bar","я".repeat(8193)));
  assert.deepEqual(stats(t,input).a,{count:2,totalBytes:16395,over16KiB:1,maxBytes:16386,missing:0});
});
test("empty output is measured while absent and non-string values are missing",t=>{
  const a=stream(cmd("1","foo",""),event("2","command_execution"),cmd("3","bar",null),
                 cmd("4","baz",{text:"private-data"}));
  assert.deepEqual(stats(t,a).a,{count:1,totalBytes:0,over16KiB:0,maxBytes:0,missing:3});
});
test("only completed command outputs count, including commands that exit nonzero",t=>{
  const partial={aggregated_output:"private-draft"};
  const a=stream(event("1","command_execution",partial,"started"),
                 event("1","command_execution",partial,"updated"),
                 cmd("1","test","err",{exit_code:1,status:"failed"}),
                 event("2","mcp_tool_call",{...mcp,...partial,status:"completed"}),
                 event("3","agent_message",partial),event("4","function_call_output",partial));
  assert.deepEqual(stats(t,a).a,{count:1,totalBytes:3,over16KiB:0,maxBytes:3,missing:0});
});
test("duplicate completions are ambiguous, but IDs may be reused across turns",t=>{
  const repeated=stream(cmd("1"),cmd("1"));
  const valid=jsonl([start,turn,cmd("1"),end,turn,cmd("1"),end]);
  const out=stats(t,repeated,valid);
  assert.equal(out.a,null);
  assert.equal(out.b.count,2);
});
test("partial and failed streams never present partial output totals",t=>{
  const partial=jsonl([start,turn,cmd("1")]);
  assert.deepEqual(stats(t,partial,partial+'\n{"type":"turn.failed"}'),{a:null,b:null});
});
test("summaries and demo have no output evidence, distinct from zero commands",t=>{
  const sum=JSON.stringify({format:"codex-fit/1",runs:[record]});
  const out=stats(t,sum,stream());
  assert.equal(out.a,null);
  assert.deepEqual(out.b,{count:0,totalBytes:0,over16KiB:0,maxBytes:0,missing:0});
  const demo=(...args)=>spawnSync(process.execPath,["tools/compare.cjs","--demo",...args],{encoding:"utf8"});
  const expected={demo:true,...fit.compare(...fit.demo())};
  assert.equal(demo().stdout,JSON.stringify(expected,null,2)+"\n");
  const flagged={...expected,outputStats:{a:null,b:null}};
  assert.equal(demo("--output-stats").stdout,JSON.stringify(flagged,null,2)+"\n");
});
test("output stats cannot expose command text, paths, output, IDs or MCP names",t=>{
  const a=stream(cmd("private-id"),event("2","mcp_tool_call",{...mcp,status:"completed"}));
  const r=compareFiles(t,a)("--mcp",name,"--output-stats");
  assert.equal(r.status,0);
  assert(!r.stdout.includes("private-"));
  assert.equal(r.stderr,"");
  for (const side of Object.values(JSON.parse(r.stdout).outputStats)) {
    assert(Object.values(side).every(Number.isSafeInteger));
  }
});
test("invalid inputs and repeated switches fail without disclosing raw values",t=>{
  const bad=compareFiles(t,stream(cmd("1"))+"\n{private-text");
  const plain=bad(), flagged=bad("--output-stats");
  assert.equal(flagged.status,2);
  assert.equal(flagged.stdout,"");
  assert.equal(flagged.stderr,plain.stderr);
  assert.deepEqual(JSON.parse(flagged.stderr),{error:"format"});
  const duplicate=compareFiles(t,stream())("--output-stats","--output-stats");
  assert.equal(duplicate.status,2);
  assert.deepEqual(JSON.parse(duplicate.stderr),{error:"arguments"});
});

test("Doctor counts completed turns once and never returns user-supplied strings",()=>{
  const text="\uFEFF"+jsonl([start,turn,event("private-id","command_execution",{},"started"),
    cmd("private-id"),event("2","agent_message",{text:"private-message"}),end,
    turn,cmd("private-id"),event("3","mcp_tool_call",{...mcp,status:"completed"}),end]);
  const report=fit.doctor(text);
  assert.deepEqual(report,{
    status:"ok",turns:2,
    values:{input:2000,cached:1600,uncached:400,output:300,reasoning:200,total:2300,
            calls:3,reads:2,repeats:0},
    outputStats:{count:2,totalBytes:24,maxBytes:12,over16KiB:0,missing:0},
    polls:0,repeatedPolls:0,failedCommands:0,recommendation:"none"
  });
  assert(!JSON.stringify(report).includes("private-"));
});
test("Doctor leaves unmeasured usage unknown and distinguishes a zero count",()=>{
  const missing=fit.doctor(jsonl([start,turn,{type:"turn.completed"}]));
  assert.equal(missing.recommendation,"missing");
  assert.equal(missing.values.total,null);
  assert.equal(missing.values.calls,0);
  assert.equal(missing.outputStats.count,0);
  const zero=fit.doctor(jsonl([start,turn,{type:"turn.completed",usage:{input_tokens:0,output_tokens:0}}]));
  assert.equal(zero.values.total,0);
  assert.equal(zero.values.cached,null);
  assert.equal(zero.values.uncached,null);
  assert.equal(zero.recommendation,"none");
});
test("Doctor follows unchanged reads only within one turn, including Windows and POSIX wrappers",()=>{
  for (const command of ["cat private-file","/bin/bash -lc 'head -n 4 private-file'",
      '"C:\\Program Files\\PowerShell\\7\\pwsh.exe" -NoProfile -Command "Get-Content -LiteralPath private-file"']) {
    const read=n=>cmd(String(n),command);
    const r=fit.doctor(stream(read(1),read(2)));
    assert.equal(r.values.reads,2);
    assert.equal(r.values.repeats,1);
    assert.equal(r.recommendation,"reads");
    for (const middle of [event("3","file_change"),cmd("3","echo change"),cmd("3",command,"changed")]) {
      assert.equal(fit.doctor(stream(read(1),middle,read(2))).values.repeats,0);
    }
    assert.equal(fit.doctor(jsonl([start,turn,read(1),end,turn,read(2),end])).values.repeats,0);
  }
});
test("Doctor requires consecutive identical successful status checks for a wait suggestion",()=>{
  for (const command of ["git status --short","gh run view 321 --json status,conclusion",
      "gh pr checks 5","/bin/sh -lc 'git status --porcelain=v1'"]) {
    const poll=(n,out)=>cmd(String(n),command,out);
    const r=fit.doctor(stream(poll(1),poll(2),poll(3)));
    assert.equal(r.polls,3);
    assert.equal(r.repeatedPolls,2);
    assert.equal(r.recommendation,"wait");
    const split=fit.doctor(stream(poll(1),poll(2),poll(3,"next"),poll(4,"next")));
    assert.equal(split.repeatedPolls,2);
    assert.equal(split.recommendation,"none");
    for (const other of [cmd("4","echo status"),event("4","file_change"),poll(4,"changed"),poll(4,"")]) {
      assert.equal(fit.doctor(stream(poll(1),other,poll(2))).repeatedPolls,0);
    }
    assert.equal(fit.doctor(jsonl([start,turn,poll(1),end,turn,poll(2),end])).repeatedPolls,0);
  }
  for (const command of ["echo git status","gh run watch 123","gh pr checks --watch",
      "git status | head","git status && git push","git status --short; exit"]) {
    const r=fit.doctor(stream(...["1","2","3"].map(id=>cmd(id,command))));
    assert.equal(r.polls,0);
    assert.equal(r.recommendation,"none");
  }
});
test("Doctor checks errors before optimization and does not infer a failed session from an exit code",()=>{
  const fail=cmd("4","private-command","private-output",{exit_code:1});
  const r=fit.doctor(stream(cmd("1"),cmd("2"),fail,cmd("5","test","x".repeat(17000),{status:"failed"})));
  assert.equal(r.status,"ok");
  assert.equal(r.failedCommands,2);
  assert.equal(r.recommendation,"failure");
  assert.equal(r.outputStats.over16KiB,1);
  assert.equal(r.values.repeats,1);
  assert(!JSON.stringify(r).includes("private-"));
});
test("Doctor and --output-stats agree on UTF-8 bytes and omitted output",t=>{
  const a=stream(cmd("1","foo","я".repeat(8192)),cmd("2","bar","я".repeat(8192)+"🙂"),
    cmd("3","empty",""),cmd("4","foo",null),event("5","mcp_tool_call",{...mcp,status:"completed"}));
  const r=fit.doctor(a);
  assert.equal(r.recommendation,"large");
  assert.deepEqual(r.outputStats,stats(t,a).a);
  assert.deepEqual(r.outputStats,{count:3,totalBytes:32772,maxBytes:16388,over16KiB:1,missing:1});
  const unknown=fit.doctor(stream(event("1","command_execution")));
  assert.equal(unknown.failedCommands,null);
  assert.equal(unknown.recommendation,"missing");
});
test("Doctor refuses to diagnose duplicate, unknown or unfinished actions",()=>{
  for (const action of [cmd("1"),event("2","new_tool"),event("2","command_execution",{},"started")]) {
    const r=fit.doctor(stream(cmd("1"),action));
    assert.equal(r.values.total,1150);
    assert.equal(r.values.calls,null);
    for(const k of ["polls","repeatedPolls","failedCommands","outputStats"]) assert.equal(r[k],null);
    assert.equal(r.recommendation,"incomplete");
  }
});
test("Doctor suppresses all partial sums and hides failure payloads",()=>{
  for(const status of ["partial","failed"]){
    const events=[start,turn,cmd("1"),end,turn,cmd("1")];
    if(status==="failed") events.push({type:"turn.failed",error:{message:"private-error"}});
    const r=fit.doctor(jsonl(events));
    assert.equal(r.status,status);
    assert.equal(r.turns,1);
    assert(Object.values(r.values).every(v=>v===null));
    assert.equal(r.outputStats,null);
    assert.equal(r.recommendation,status==="failed"?"failure":"incomplete");
    assert(!JSON.stringify(r).includes("private-"));
  }
});
test("Doctor rejects summaries, raw rollouts, corrupt streams and oversized UTF-8 text",()=>{
  for (const text of [JSON.stringify({format:"codex-fit/1",runs:[record]}),
      '{"type":"event_msg"}',jsonl([start,turn,end,start,turn,end]),stream()+"\n{private",
      jsonl([start,turn,{type:"turn.completed",usage:{input_tokens:-1}}])]) {
    assert.throws(()=>fit.doctor(text),/^(Error: )?(format|counter|stream)$/);
  }
  assert.throws(()=>fit.doctor("я".repeat(fit.maxBytes/2+1)),/size/);
});
test("Doctor CLI accepts one local file only, with sanitized errors and no writes",t=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),"fit-doctor-"));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const file=path.join(dir,"private-single-file");
  const invoke=(...args)=>spawnSync(process.execPath,["tools/compare.cjs","--doctor",...args],{encoding:"utf8"});
  const text=stream(cmd("1"),cmd("2"));
  fs.writeFileSync(file,text);
  const ok=invoke(file);
  assert.equal(ok.status,0,ok.stderr);
  assert.equal(ok.stderr,"");
  assert.deepEqual(JSON.parse(ok.stdout),fit.doctor(text));
  assert.equal(fs.readFileSync(file,"utf8"),text);
  assert.deepEqual(fs.readdirSync(dir),[path.basename(file)]);
  const errors=[invoke(),invoke(file,file),invoke(file,"--output-stats"),invoke("--doctor"),
                invoke(dir),invoke(file+"-missing")];
  for (const content of ["{private-data",Buffer.from([0xff]),"x".repeat(fit.maxBytes+1)]) {
    fs.writeFileSync(file,content);
    errors.push(invoke(file));
  }
  for (const r of errors) {
    assert.equal(r.status,2);
    assert.equal(r.stdout,"");
    assert.match(r.stderr,/^\{"error":"(arguments|size|read|format)"\}\s*$/);
  }
});

function trials(values, activation, updates=[]) {
  return values.map((input_tokens,i)=>({
    ...record,activation,trial:i+1,usage:{input_tokens,output_tokens:0},...updates[i]
  }));
}
function stabilityOf(a,b,base=[],candidate=[]) {
  return fit.stability(summary(...trials(a,"not_seen",base)),summary(...trials(b,"seen",candidate)));
}
test("stability recomputes paired totals and spread per task, independent of trial order",()=>{
  const second=[{task:"private-other"},{task:"private-other"}];
  const a=summary(...trials([100,110],"not_seen"),...trials([400,400],"not_seen",second));
  const b=summary(...trials([300,300],"seen",second),...trials([50,55],"seen").reverse());
  const r=fit.stability(a,b);
  assert.deepEqual(r.tasks,[
    {task:1,pairs:2,matched:2,baselineSpread:10,candidateSpread:10,change:-50,flags:[]},
    {task:2,pairs:2,matched:2,baselineSpread:0,candidateSpread:0,change:-25,flags:[]}
  ]);
  assert.deepEqual(r.a,{attempts:4,accepted:4,total:1010,tokensPerAccepted:252.5});
  assert.deepEqual(r.b,{attempts:4,accepted:4,total:705,tokensPerAccepted:176.25});
  assert(!JSON.stringify(r).includes("private-"));
  assert.throws(()=>fit.stability([...a,a[0]],b),/duplicate/);
});
test("stability warns about mixed signs and change inside either observed spread",()=>{
  const [task]=stabilityOf([100,100],[70,110]).tasks;
  assert.equal(task.change,-10);
  assert.equal(task.baselineSpread,0);
  assert.equal(task.candidateSpread,4000/70);
  assert.deepEqual(task.flags,["conflicting","within_spread"]);
  const [equal]=stabilityOf([100,120],[80,96]).tasks;
  assert.equal(equal.change,-20);
  assert.deepEqual(equal.flags,["within_spread"]);
  const [control]=stabilityOf([59073,25232],[12418,12426]).tasks;
  assert(control.baselineSpread>134);
  assert(control.candidateSpread<0.1);
  assert.deepEqual(control.flags,["within_spread"]);
});
test("stability refuses to pool repeated trials across changed conditions",()=>{
  for (const key of ["model","effort","version","conditions"]) {
    const changed=[{},{[key]:"private-other"}];
    for (const base of [[],changed]) {
      const [task]=stabilityOf([100,110],[80,85],base,changed).tasks;
      assert.equal(task.change,null);
      assert.equal(task.baselineSpread,null);
      assert(task.flags.includes("conditions"));
      assert(task.flags.includes("insufficient"));
    }
  }
  const [unknown]=stabilityOf([100,110],[80,85],[{conditions:null}]).tasks;
  assert.equal(unknown.matched,1);
  assert.equal(unknown.change,null);
  assert(unknown.flags.includes("conditions"));
});
test("stability requires known quality and evidence that the treatment ran only in B",()=>{
  for (const [base,candidate,flag] of [
    [{quality:"fail"},{},"quality"],[{}, {quality:"unknown"},"quality"],
    [{activation:"seen"},{},"activation"],[{}, {activation:"not_seen"},"activation"],
    [{expected:"unknown"},{},"activation"],[{}, {activation:"failed"},"activation"],
    [{expected:"off"},{expected:"off",activation:"not_seen"},"activation"]
  ]) {
    const [task]=stabilityOf([100,100],[80,80],[base],[candidate]).tasks;
    assert.equal(task.matched,1);
    assert.equal(task.change,null);
    assert(task.flags.includes(flag));
    assert(task.flags.includes("insufficient"));
  }
});
test("stability includes failed attempts in token cost while keeping them out of comparable pairs",()=>{
  const r=stabilityOf([100,100,100,100],[80,80,40,60],[],[{},{},{quality:"fail"},{status:"failed",quality:"fail"}]);
  assert.deepEqual(r.b,{attempts:4,accepted:2,total:260,tokensPerAccepted:130});
  assert.equal(r.tasks[0].matched,2);
  assert.equal(r.tasks[0].pairs,4);
  assert.equal(r.tasks[0].change,-20);
  assert(r.tasks[0].flags.includes("quality"));
  const rejected=stabilityOf([10],[50],[],[{quality:"fail"}]);
  assert.deepEqual(rejected.b,{attempts:1,accepted:0,total:50,tokensPerAccepted:null});
});
test("stability keeps missing, partial and ungraded attempts distinct from zero tokens",()=>{
  const explicit=stabilityOf([100,110],[80,90],[],[{}, {status:"missing",usage:null}]);
  const absent=stabilityOf([100,110],[80]);
  for(const r of [explicit,absent]) {
    assert.deepEqual(r.b,{attempts:1,accepted:1,total:null,tokensPerAccepted:null});
    assert(r.tasks[0].flags.includes("missing"));
  }
  for(const wrong of [{status:"partial"},{usage:null}]){
    const r=stabilityOf([100,110],[80,90],[],[{},wrong]);
    assert.equal(r.b.attempts,2);
    assert.equal(r.b.total,null);
    assert.equal(r.b.tokensPerAccepted,null);
  }
  const unknown=stabilityOf([100,110],[80,90],[],[{}, {quality:"unknown"}]);
  assert.deepEqual(unknown.b,{attempts:2,accepted:1,total:170,tokensPerAccepted:null});
  const zero=stabilityOf([0,0],[0,0]);
  assert.equal(zero.b.tokensPerAccepted,0);
  assert.equal(zero.tasks[0].baselineSpread,null);
  assert.equal(zero.tasks[0].candidateSpread,null);
  assert.equal(zero.tasks[0].change,null);
  assert(zero.tasks[0].flags.includes("zero"));
});
test("stability keeps unknown CLI quality explicit, never estimates a failed stream from earlier turns",()=>{
  const ok=cli(cmd("1"));
  const failed=fit.parse(jsonl([start,turn,end,turn,{type:"turn.failed",error:{message:"private-error"}}]));
  const r=fit.stability(ok,failed,name);
  assert.equal(r.a.total,1150);
  assert.equal(r.a.tokensPerAccepted,null);
  assert.equal(r.b.total,null);
  assert.equal(r.tasks[0].change,null);
  assert(r.tasks[0].flags.includes("quality"));
  assert(r.tasks[0].flags.includes("activation"));
  assert(!JSON.stringify(r).includes("private-"));
});
test("stability CLI is opt-in, private and compatible with output stats and MCP switches",t=>{
  const file=runs=>JSON.stringify({format:"codex-fit/1",runs});
  const invoke=compareFiles(t,file(trials([110,100],"not_seen")),file(trials([55,50],"seen")));
  const plain=invoke("--output-stats");
  assert.equal(plain.status,0);
  for (const flags of [["--output-stats","--stability"],["--stability","--output-stats"]]) {
    const result=invoke(...flags);
    assert.equal(result.status,0,result.stderr);
    const {stability,...rest}=JSON.parse(result.stdout);
    assert.equal(JSON.stringify(rest,null,2)+"\n",plain.stdout);
    assert.deepEqual(stability,stabilityOf([110,100],[55,50]));
    assert(!result.stdout.includes("private-"));
  }
  const tool=compareFiles(t,stream(event("1","mcp_tool_call",{...mcp,status:"completed"})));
  const mcpReport=tool("--stability","--mcp",name,"--output-stats");
  assert.equal(mcpReport.status,0,mcpReport.stderr);
  assert(JSON.parse(mcpReport.stdout).stability.tasks[0].flags.includes("activation"));
  assert(!mcpReport.stdout.includes("private-"));
  for (const bad of [invoke("--stability","--stability"),invoke("--mcp","--stability",name),
                     invoke("--stability","private-invalid"),invoke("--stability","--doctor")]) {
    assert.equal(bad.status,2);
    assert.equal(bad.stdout,"");
    assert.deepEqual(JSON.parse(bad.stderr),{error:"arguments"});
  }
});

test("Windows exec startup warnings and nested shell actions are accounted once",()=>{
  const warning=event("start","error",{severity:"warning",message:"private notice"});
  const shell=(id,command)=>[
    event("w"+id,"tool_call",{tool:"exec"},"started"),
    event(id,"command_execution",{},"started"),
    cmd(id,'"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '+ "'" + command + "'"),
    event("w"+id,"tool_call",{tool:"exec"})];
  const rows=[start,warning,turn,...shell("a","Get-Content sample.txt"),...shell("b","Get-Content sample.txt"),end];
  const d=fit.doctor(jsonl(rows));
  assert.equal(d.values.calls,2);
  assert.equal(d.values.total,1150);
  assert.equal(d.recommendation,"reads");
  assert.equal(d.values.repeats,1);
  assert.equal(fit.parse(jsonl(rows))[0].values.calls,2);
  assert(!JSON.stringify(d).includes("private"));
  const polls=fit.doctor(stream(...["a","b","c"].flatMap(id=>shell(id,"git status --short"))));
  assert.equal(polls.repeatedPolls,2);
  assert.equal(polls.recommendation,"wait");
  assert.equal(fit.doctor(jsonl([start,event("pre","error",{severity:"error"}),turn,end])).status,"partial");
  assert.equal(fit.doctor(stream(event("unpaired","tool_call",{tool:"exec"}))).values.calls,1);
});
