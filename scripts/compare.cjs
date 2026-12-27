#!/usr/bin/env node
// Optional offline CLI. No dependency installation. Use one explicit file per side.
"use strict";
const fs = require("node:fs");
const usage = require("./usage.cjs");

function read(file) {
  const stat = fs.lstatSync(file);
  if (!stat.isFile() || stat.size > usage.maxBytes) throw new Error("size");
  const buffer = fs.readFileSync(file);
  if (buffer.length > usage.maxBytes) throw new Error("size");
  return usage.parse(new TextDecoder("utf-8",{fatal:true}).decode(buffer));
}

const args = process.argv.slice(2);
if (args.length === 1 && args[0] === "--help") {
  console.log("node scripts/compare.cjs A B [--mcp server/tool]\nnode scripts/compare.cjs --demo");
} else {
  try {
    const demo = args.length === 1 && args[0] === "--demo";
    if (!demo && !(args.length === 2 || (args.length === 4 && args[2] === "--mcp" && args[3]))) {
      throw new Error("arguments");
    }
    const [a,b] = demo ? usage.demo() : [read(args[0]),read(args[1])];
    console.log(JSON.stringify({demo,...usage.compare(a,b,args[3])},null,2));
  } catch (error) {
    // OS and JSON parser errors can contain private paths or excerpts.
    const known = ["size","format","stream","counter","duplicate","target","arguments"];
    console.error(JSON.stringify({error:known.includes(error.message) ? error.message : "read"}));
    process.exitCode = 2;
  }
}
