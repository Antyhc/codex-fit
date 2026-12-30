"use strict";
const assert = require("node:assert/strict");
const test = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const fit = require("../scripts/maintenance.cjs");
const example = p => fs.readFileSync(path.join(__dirname, "../docs/examples", p), "utf8");
const check = x=>fit.readSnapshot(JSON.stringify(x));

test("all twelve choices travel as three constrained fields",()=>{
  for (const id of [...fit.choices.task,...fit.choices.issue]) for (const style of ["short","steps"]) {
    const data = fit.preferences(id,style);
    assert.deepEqual(Object.keys(data),["format","scenario","detail"]);
    assert.deepEqual(fit.readPreferences(JSON.stringify(data)),data);
  }
  assert.deepEqual(fit.readPreferences(example("preferences.json")),fit.preferences("logs","steps"));
});
test("no paths, free text, authority, duplicate keys or future formats",()=>{
  const base = fit.preferences("limits","short");
  for (const extra of [{path:"private"}, {mode:"confirm"},{scope:"both"},{cmd:"test"},
    {scenario:"other"},{detail:"full"},{scenario:["logs"]},{format:"codex-fit/preferences/2"}]) {
    assert.throws(()=>fit.readPreferences(JSON.stringify({...base,...extra})));
  }
  for(const s of ["{", "x".repeat(1025), "[]", "null",JSON.stringify(base).replace("{",'{"detail":"steps",'),
      JSON.stringify(base).replace("{",'{"__proto__":{},')]) assert.throws(()=>fit.readPreferences(s));
});
test("two real fixture hashes match exactly and unrecorded edits stay separate",()=>{
  const [a,b] = fit.demo();
  const result = fit.compare(a,b,fit.readRecord(example("rollback/SHA256SUMS")));
  assert.equal(result.changes,2);
  assert.equal(result.verified,1);
  assert.deepEqual(result.unrecorded,["config.toml"]);
  assert(result.incomplete && !result.incompleteData);
  assert(result.updated && !result.mismatch);
  assert.equal(result.files.find(x=>x.name==="AGENTS.md").proof,"match");
  assert.equal(result.files.find(x=>x.name==="config.toml").proof,"none");
  assert.deepEqual(result.added,["fastsh"]);
  assert.deepEqual(result.kept,a.commands);
  assert.deepEqual(result.duplicates,[[1,4]]);
  const exported = JSON.stringify(result);
  assert(!exported.includes(a.location) && !exported.includes(a.files["AGENTS.md"]));
});
test("coverage counts only changes covered by matching before and after entries",()=>{
  const [a,b] = fit.demo();
  const plain=fit.compare(a,b);
  assert.equal(plain.verified,0);
  assert(plain.incomplete && !plain.mismatch);
  assert.deepEqual(plain.unrecorded,["AGENTS.md","config.toml"]);
  const hashes=example("rollback/SHA256SUMS").trim()+"\n"+a.files["config.toml"]+
    "  before/config.toml\n"+b.files["config.toml"]+"  after/config.toml";
  const result=fit.compare(a,b,fit.readRecord(hashes));
  assert.equal(result.verified,2);
  assert(!result.incomplete && !result.mismatch);
  assert.deepEqual(result.unrecorded,[]);
  const absent=fit.readRecord("missing  before/AGENTS.override.md\nmissing  after/AGENTS.override.md");
  const unchanged=fit.compare(a,a,absent);
  assert.equal(unchanged.files[0].proof,"absent");
  assert.equal(unchanged.verified,0);
  assert(!unchanged.mismatch && !unchanged.incomplete);
  const partial=fit.compare(a,b,absent);
  assert.equal(partial.verified,0);
  assert(partial.incomplete && !partial.mismatch);
});
test("a later edit or different baseline prevents a match",()=>{
  const [a,b,record] = fit.demo();
  for (const item of [a,b]) {
    const saved=item.files["AGENTS.md"];
    item.files["AGENTS.md"]=saved.slice(0,63)+"0";
    if(item.files["AGENTS.md"]===saved)item.files["AGENTS.md"]=saved.slice(0,63)+"1";
    const result = fit.compare(a,b,record);
    assert(result.mismatch);
    assert.equal(result.verified,0);
    assert.equal(result.files[1].proof,item===a?"baseline":"drift");
    item.files["AGENTS.md"]=saved;
  }
});
test("explicitly missing files and incomplete checks",()=>{
  const [a,b] = fit.demo();
  const key="AGENTS.override.md";
  b.files[key] = "d".repeat(64);
  const rec=fit.readRecord("missing  before/"+key+"\r\n"+b.files[key]+"  after/"+key+"\r\n");
  assert.deepEqual(fit.compare(a,b,rec).files[0],{name:key,state:"added",proof:"match"});
  const removed=fit.readRecord(b.files[key]+"  before/"+key+"\nmissing  after/"+key);
  const deletion=fit.compare({...a,files:b.files},{...b,files:a.files},removed);
  assert.deepEqual(deletion.files[0],{name:key,state:"removed",proof:"match"});
  assert.equal(deletion.verified,1);
  b.files[key]="skipped";
  const result=fit.compare(a,b,rec);
  assert(result.mismatch && result.incomplete);
  assert.equal(result.files[0].state,"unknown");
});
test("compare milliseconds and defer unresolved ties, including old whole-second snapshots",()=>{
  const [s]=fit.demo();
  const at=t=>check({...s,time:"2026-03-01T10:00:"+t+"Z"});
  const a=at("20.012"),b=at("20.013"),legacy=at("20");
  assert(!fit.compare(a,b).ambiguousOrder);
  assert(!fit.compare(b,at("21")).ambiguousOrder);
  assert.throws(()=>fit.compare(b,a),/order/);
  assert.throws(()=>fit.compare(legacy,at("19.999")),/order/);
  for(const [x,y] of [[a,a],[legacy,legacy],[legacy,b],[b,legacy]]) {
    assert(fit.compare(x,y).ambiguousOrder);
  }
  for(const invalid of ["20.","20.12","20.0001","60.123"])assert.throws(()=>at(invalid));
  assert.throws(()=>check({...s,time:"2026-02-31T12:00:00.001Z"}));
});
test("mismatched scope, location, platform and reversed time are rejected",()=>{
  const [a,b]=fit.demo();
  assert.throws(()=>fit.compare(a,{...b,scope:"project"}),/scope/);
  assert.throws(()=>fit.compare(a,{...b,location:"f".repeat(64)}),/location/);
  assert.throws(()=>fit.compare(a,{...b,system:"WSL"}),/location/);
  assert.throws(()=>fit.compare(b,a),/order/);
});
test("repeated comparison leaves inputs and saved preferences alone",()=>{
  const [a,b]=fit.demo();
  const raw=JSON.stringify([a,b]);
  assert.deepEqual(fit.compare(a,b),fit.compare(a,b));
  assert.equal(JSON.stringify([a,b]),raw);
  assert(!fit.compare(a,a).changed);
  const edited={...a,commands:["git"],skills:{user:4,profile:2},version:null};
  const r=fit.compare(a,check(edited));
  assert.deepEqual(r.lost,["codex","rg","python"]);
  assert.deepEqual(r.skills,["user"]);
  assert(!r.updated);
});
test("project with no toml, partial scans and unknown counts",()=>{
  const [s]=fit.demo();
  const project={...s,scope:"project",version:null,skills:{project:0},mcp:null,
    files:{...s.files,"config.toml":"missing"}};
  assert(!fit.compare(check(project),check(project)).incomplete);
  for(const edited of [{skills:{project:null}},{files:s.files},{candidate:"unknown"}]){
    assert(fit.compare(check(project),check({...project,...edited})).incomplete);
  }
});
test("reject unrelated data and invalid snapshot fields",()=>{
  const [s]=fit.demo();
  for (const patch of [{commands:["private"]},{commands:["rg","rg"]},{time:"2026-02-31T12:00:00Z"},
    {candidate:"other"},{files:{...s.files,"AGENTS.md":"hello"}},{extra:"text"},{location:"path"},
    {version:"version 1"},{skills:{profile:-1,user:1}},{skills:{profile:0,user:1.2}},
    {mcp:{enabled:1,disabled:1,duplicates:[[1,2]]}},{mcp:{enabled:2,disabled:1,duplicates:[[1,1]]}},
    {mcp:{enabled:2,disabled:1,duplicates:[[1,4]]}},{mcp:{enabled:true,disabled:1,duplicates:[]}}]){
    assert.throws(()=>check({...s,...patch}));
  }
  assert.throws(()=>fit.readSnapshot(example("preferences.json")));
  assert.throws(()=>fit.readSnapshot("x".repeat(65537)),/size/);
});
test("a record is never a directory listing or a file instruction",()=>{
  const ok=example("rollback/SHA256SUMS").trim();
  for(const x of [ok+"\n"+ok,"",ok.split("\n")[0],ok.replace("after/","../"),
    ok.replace("before/","/before/"),ok.replace("rules.md","AGENTS.md"),"private",ok.slice(1)]){
    assert.throws(()=>fit.readRecord(x),/record/);
  }
});
