# Reporting security-relevant findings

**Private contact:** Report privately through GitHub: Security tab → Report a vulnerability ([https://github.com/arvind-subramanian/OSIS-RFC/security/advisories/new](https://github.com/arvind-subramanian/OSIS-RFC/security/advisories/new)). Do not open a public issue.

OSIS is a specification with a reference checker, not a deployed service. Its security properties are still claims about what a conforming implementation must do. A finding that breaks one of those claims matters even if no production system uses OSIS yet, because implementers will copy the reference behaviour.

## What counts

Report privately first if you find a way to:

- gain or widen authority through content: a module, statement, finding, mapping or manifest that makes the engine treat someone as an authority the trust registry does not name (FND-15, FND-23);
- accept a change you authored, directly or through another principal or agent in the same chain (FND-18, FND-29);
- make a relaxed or withheld commitment disappear from what a reviewer or agent sees (FND-19, FND-22, PRJ-04, PRJ-17);
- learn a withheld value through diagnostics or repeated queries (COMP-30);
- make changed content count as accepted content (FND-08, FND-30);
- make any input produce SATISFIED or ESTABLISHED for something the declared commitments do not support.

A pre-publication review found several cases of the last three kinds. They are fixed and pinned by fixtures; `conformance/README.md` lists them.

## What to send

A fixture, or a snapshot and the command that reproduces the result, and the requirement you believe it breaks. The editor aims to acknowledge reports within a week, to agree a disclosure date with you, and to credit you in the changelog unless you prefer otherwise.

## Out of scope

OSIS does not enforce anything at run time and does not grant tool permissions (FND-10, FND-16). A report that an agent ignored a projection is a finding about the agent, though we still want to hear it.
