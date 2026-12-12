// Independently written consumer of the documented subset; not an independent evaluator.
import fs from 'node:fs';
import assert from 'node:assert/strict';
const doc=JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
assert.equal(doc.binding,'osis.exchange.v0'); assert.equal(doc.kind,'projection');
const p=doc.payload;
assert.match(p.snapshot,/^sha256:[0-9a-f]{64}$/);
assert.equal(p.status,'PROJECTED'); assert.equal(p.coverage.task_relevance,'not_assessed');
assert.ok(p.permissions.startsWith('none:'));
assert.ok(p.findings.length>0);
for(const f of p.findings) { assert.equal(f.divergence,'D1'); console.log('JavaScript consumer received finding:',f.summary); }
console.log('JS consumer: no transcript or Python imports required; data only.');
