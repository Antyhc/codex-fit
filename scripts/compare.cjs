#!/usr/bin/env node
// Optional offline CLI. No dependency installation. Use one explicit file per side.
"use strict";
const fs = require("node:fs");
const usage = require("./usage.cjs");

// Called only after usage.parse validated the stream and checked IDs within each turn.
// Reuse that same text in memory. Keep command strings and output out of the report.
function outputStats(text, run) {
  if (run.source !== "cli" || run.status !== "ok" || run.values.calls == null) return null;
  const stats = {count:0, totalBytes:0, over16KiB:0, maxBytes:0, missing:0};
  for (const line of text.trim().split(/\r?\n/)) {
    if (!line.trim()) continue;
    const event = JSON.parse(line);
    if (event.type !== "item.completed" || event.item?.type !== "command_execution") continue;
    const output = event.item.aggregated_output;
    if (typeof output !== "string") {
      stats.missing++;
      continue;
    }
    const bytes = Buffer.byteLength(output, "utf8");
    stats.count++;
    stats.totalBytes += bytes;
    if (bytes > 16 * 1024) stats.over16KiB++;
    stats.maxBytes = Math.max(stats.maxBytes, bytes);
  }
  return stats;
}

function read(file, withStats) {
  const stat = fs.lstatSync(file);
  if (!stat.isFile() || stat.size > usage.maxBytes) throw new Error("size");
  const buffer = fs.readFileSync(file);
  if (buffer.length > usage.maxBytes) throw new Error("size");
  const text = new TextDecoder("utf-8",{fatal:true}).decode(buffer);
  const runs = usage.parse(text);
  return {runs, stats:withStats ? outputStats(text,runs[0]) : null};
}

const args = process.argv.slice(2);
if (args.length === 1 && args[0] === "--help") {
  console.log("node scripts/compare.cjs A B [--mcp server/tool]\nnode scripts/compare.cjs --demo");
} else {
  try {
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
    console.log(JSON.stringify(report,null,2));
  } catch (error) {
    // OS and JSON parser errors can contain private paths or excerpts.
    const known = ["size","format","stream","counter","duplicate","target","arguments"];
    console.error(JSON.stringify({error:known.includes(error.message) ? error.message : "read"}));
    process.exitCode = 2;
  }
}
