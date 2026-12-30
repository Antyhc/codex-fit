#!/usr/bin/env node
// Optional offline CLI. No dependency installation. Use one explicit file per side.
"use strict";
const fs = require("node:fs");
const usage = require("./usage.cjs");

function readText(file) {
  const stat = fs.lstatSync(file);
  if (!stat.isFile() || stat.size > usage.maxBytes) throw new Error("size");
  const buffer = fs.readFileSync(file);
  if (buffer.length > usage.maxBytes) throw new Error("size");
  return new TextDecoder("utf-8",{fatal:true}).decode(buffer);
}
function read(file, withStats) {
  const text = readText(file);
  return withStats ? usage.withOutputStats(text) : {runs:usage.parse(text), stats:null};
}

const args = process.argv.slice(2);
if (args.length === 1 && args[0] === "--help") {
  console.log("node tools/compare.cjs A B [--mcp server/tool] [--output-stats] [--stability]\nnode tools/compare.cjs --demo\nnode tools/compare.cjs --doctor FILE");
} else {
  try {
    if (args.includes("--doctor")) {
      if (args.length !== 2 || args[0] !== "--doctor" || args[1].startsWith("--")) throw new Error("arguments");
      console.log(JSON.stringify(usage.doctor(readText(args[1])),null,2));
      return;
    }
    const stabilityPos = args.indexOf("--stability");
    if (stabilityPos !== -1) {
      if (stabilityPos < 2 || args.slice(0,2).some(x=>x.startsWith("--")) ||
          args[stabilityPos-1] === "--mcp" || stabilityPos !== args.lastIndexOf("--stability")) {
        throw new Error("arguments");
      }
      args.splice(stabilityPos,1);
    }
    const pos = args.indexOf("--output-stats");
    const withStats = pos !== -1;
    if (withStats) {
      if ((pos !== 2 && pos !== args.length-1) || pos !== args.lastIndexOf("--output-stats")) {
        throw new Error("arguments");
      }
      args.splice(pos,1);
    }
    const demo = args.length === 1 && args[0] === "--demo";
    if (!demo && !(args.length === 2 || (args.length === 4 && args[2] === "--mcp" && args[3]))) {
      throw new Error("arguments");
    }
    const [a,b] = demo ? usage.demo().map(runs=>({runs,stats:null}))
                       : [read(args[0],withStats),read(args[1],withStats)];
    const report = {demo,...usage.compare(a.runs,b.runs,args[3])};
    if (withStats) report.outputStats = {a:a.stats, b:b.stats};
    if (stabilityPos !== -1) report.stability = usage.stability(a.runs,b.runs,args[3]);
    console.log(JSON.stringify(report,null,2));
  } catch (error) {
    // OS and JSON parser errors can contain private paths or excerpts.
    const known = ["size","format","stream","counter","duplicate","target","arguments"];
    console.error(JSON.stringify({error:known.includes(error.message) ? error.message : "read"}));
    process.exitCode = 2;
  }
}
