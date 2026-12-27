#!/usr/bin/env node
/*
 * paperdesk expressions 2.0 — sandboxed one-liners.
 * The expression is compiled in a fresh context; nothing from the host side is
 * supposed to be reachable.
 */
'use strict';
const vm = require('vm');
const readline = require('readline');

const BANNER = 'paperdesk expressions 2.0 (sandboxed)\nOne expression per line.\n> ';
const BAN = ['process', 'constructor', 'require', 'globalThis', 'eval',
             'Function', 'child_process', 'flag', 'module', 'import'];

function finish(text) {
  // write with a callback: exiting straight after console.log can lose the
  // line when stdout is a pipe, which is exactly how socat runs us
  process.stdout.write(BANNER + text + '\n', () => process.exit(0));
}

const rl = readline.createInterface({ input: process.stdin });
rl.on('line', (line) => {
  const src = line.trim();
  for (const word of BAN) {
    if (src.includes(word)) {
      finish(`blocked: ${word} is not allowed`);
      return;
    }
  }
  if (src.length > 700) {
    finish('blocked: too long');
    return;
  }
  try {
    const out = vm.runInNewContext(src, {}, { timeout: 1000 });
    finish(out === undefined ? '(no result)' : String(out));
  } catch (e) {
    finish('error: ' + e.message);
  }
});
