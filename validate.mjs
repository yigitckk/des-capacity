// Run the browser demo's simulation engine under Node and print JSON results.
// Usage: node validate.mjs <path-to-demo-index.html> <configs.json> <reps>
// The engine is the code between ===ENGINE-START=== and ===ENGINE-END=== in the
// shipped HTML file, so this checks exactly what runs in the browser.
import fs from 'node:fs';
import vm from 'node:vm';

const [html, cfgPath, repsArg] = process.argv.slice(2);
const src = fs.readFileSync(html, 'utf8');
const m = src.match(/\/\/ ===ENGINE-START===[^\n]*\n([\s\S]*?)\/\/ ===ENGINE-END===/);
if (!m) throw new Error('engine markers not found in ' + html);
const ctx = {};
vm.createContext(ctx);
vm.runInContext(m[1] + '\nthis.replicate = replicate; this.DEFAULTS = DEFAULTS;', ctx);
const configs = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
const reps = +repsArg;
const out = configs.map((c, i) => {
  const t = Date.now();
  // independent seed block per config (no common random numbers across configs), unrelated to SimPy's seeds
  const r = ctx.replicate(Object.assign({}, ctx.DEFAULTS, c), reps, 900000 + 1000 * i);
  return { cfg: c, res: r, ms: Date.now() - t };
});
console.log(JSON.stringify(out));
