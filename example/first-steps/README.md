# First steps: three teams, one conflict

The smallest useful OSIS snapshot, in one file. Support product needs replies within 8 s; model Y promises 6 s, but only with at least 90,000 tokens per minute; the gateway grants the support tenant exactly 60,000. Each statement is reasonable; together they cannot all hold.

```bash
pip install -r conformance/requirements.txt     # from the repository root
python tools/osis.py compose example/first-steps/snapshot.yaml
```

Expected: `token-quota` CONFLICT (`inconsistent_with_required_environment`), `response-time` NOT_ESTABLISHED (`assumption_contradicted`), engineering status CONFLICT, exit code 2.

Try:

1. Change the gateway's `value: 60000` to `120000`. Everything holds: SATISFIED.
2. Instead, change the model's assumption from `90000` to `50000`. Also SATISFIED: a fix owned by a different team. OSIS does not choose between them.
3. With the quota at 120,000, change the reply-time requirement from `8` to `5` s. The model guarantees only 6 s: CONFLICT, `failed_entailment`.
4. Delete the first binding. The reply-time requirement is UNRESOLVED (`missing_binding`).
5. Delete the gateway's acceptance record. Both results become UNRESOLVED and the status is OPEN: an unaccepted guarantee can neither be relied on nor contradicted.

The teams and numbers are hypothetical. The project website runs this file in the browser, with each line explained.
