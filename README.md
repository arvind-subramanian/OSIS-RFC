# Open System Intent Specification (OSIS)

**Git records what changed. OSIS records what must stay true.**

Release `1.0.0-draft.1` · Request for Comments · not yet Candidate or Stable

[![CI](https://github.com/arvind-subramanian/OSIS-RFC/actions/workflows/osis.yml/badge.svg)](https://github.com/arvind-subramanian/OSIS-RFC/actions/workflows/osis.yml)
![spec: CC BY 4.0](https://img.shields.io/badge/spec-CC%20BY%204.0-lightgrey)
![code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue)

[Website](https://open-system-intent-specification.fragrant-night-b3e2.workers.dev/) · [Specification](specification/) · [Try it in the browser](https://open-system-intent-specification.fragrant-night-b3e2.workers.dev/docs/examples/first-steps/) · [Review guide](review/REVIEW-GUIDE.md) · [Changelog](CHANGELOG.md)

## What OSIS is

OSIS is an open draft specification for **System Intent**: the persistent engineering representation of what a system is intended to achieve, how its parts are expected to cooperate, what commitments govern its design, and how those commitments may evolve. It is designed so that people, agents and independently built tools can share that understanding without losing its meaning, scope or authority. With it, people and AI agents can see what a change would break, and who must approve it, before any code is written.

The package in this repository is the draft text, a JSON Schema binding, a reference engine with 104 conformance fixtures, and runnable examples. No part is yet Candidate or Stable ([GOVERNANCE.md](GOVERNANCE.md) §2). Case studies cover cloud security, geospatial modelling, manufacturing, a cross-domain line and a held-out payments assessment. Start with [guides/OVERVIEW.md](guides/OVERVIEW.md) for the ideas, or [guides/ONBOARDING.md](guides/ONBOARDING.md) for a short reading order. For how OSIS relates to contracts, ADRs and agent context files, see [guides/ARCHITECTURAL-POSITIONING.md](guides/ARCHITECTURAL-POSITIONING.md) and [guides/FAQ.md](guides/FAQ.md).

## See a conflict before code

From `example/first-steps/snapshot.yaml` (assumption, guarantee, binding):

```yaml
# Model offers latency only if gateway tokens ≥ 90,000
assumes:
- id: token-quota
  predicate:
  - {property: gateway.tokens_per_minute, op: gte, value: 90000}
guarantees:
- id: latency
  when: [token-quota]
  predicate:
  - {property: reply.latency.p95, op: lte, value: 6, unit: s}
# Platform commits exactly 60,000
- id: token-quota
  predicate:
  - {property: gateway.tokens_per_minute, op: eq, value: 60000}
```

```text
$ python3 tools/osis.py compose example/first-steps/snapshot.yaml
OSIS compose   snapshot sha256:ab0deece4f4a07cf5392a17d741110f068e67b99c9361252cc68da788ca91a58   mode baseline   at 2026-11-02T09:00:00+00:00

Does it fit?    contract route    scoped INCOMPATIBLE   system INCOMPATIBLE
  CONFLICT         model-y-runtime@1.0.0#reasoning/token-quota          inconsistent_with_required_environment
  NOT_ESTABLISHED  support-agent@2.0.0#response-time                    assumption_contradicted

May we ship?    governance

Engineering status: CONFLICT
  open: model-y-runtime@1.0.0#reasoning/token-quota
  open: support-agent@2.0.0#response-time
```

Exit code `2` is expected: the snapshot reports a conflict on purpose. The same example runs in the browser on the [website](https://open-system-intent-specification.fragrant-night-b3e2.workers.dev/docs/examples/first-steps/).

## Run it in two minutes

Requirements: **Python 3.12+** (3.11 and older fail to parse the tools; nested same-quote f-strings need PEP 701). Node.js 18+ is needed only for `example/collaborative-engineering/demo.py`.

```bash
make setup    # pip install -r conformance/requirements.txt
make check    # fixtures, demos, link and index checks
```

The same steps without Make:

```bash
pip install -r conformance/requirements.txt
python3 conformance/osis_check.py
python3 conformance/test_integrity.py
python3 conformance/robustness.py
bash example/support-refunds/demo.sh
bash example/cross-domain/demo.sh
python3 example/collaborative-engineering/demo.py   # needs Node.js
python3 tools/osis.py compose example/first-steps/snapshot.yaml   # expect exit 2
python3 scripts/check_links.py
python3 scripts/requirements_index.py --check
```

`make check` also runs the link checker and fails if `specification/REQUIREMENTS-INDEX.md` is stale relative to the RFC tables and fixtures. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to propose a fixture or a finding.

### With Docker

Docker is optional. The plain Python commands above stay the primary path.

```bash
docker build -t osis:1.0.0-draft.1 .
docker run --rm osis:1.0.0-draft.1
docker run --rm osis:1.0.0-draft.1 python tools/osis.py compose example/first-steps/snapshot.yaml
# Edit and re-run with your working tree mounted (Unix):
docker run --rm -v "$PWD":/osis -u "$(id -u):$(id -g)" osis:1.0.0-draft.1 \
  python tools/osis.py compose example/first-steps/snapshot.yaml
```

PowerShell (no `-u`):

```powershell
docker run --rm -v "${PWD}:/osis" osis:1.0.0-draft.1 python tools/osis.py compose example/first-steps/snapshot.yaml
```

Or `make docker-build` and `make docker-check`.

## Repository map

| Path | Contents |
| --- | --- |
| [`specification/`](specification/) | Normative RFCs, case studies, [requirements index](specification/REQUIREMENTS-INDEX.md) |
| [`guides/`](guides/) | Overview, onboarding, FAQ, adoption and framing |
| [`review/`](review/) | Review guide, evaluation protocol, interoperability and implementations |
| [`schema/`](schema/) | JSON Schema for interchange (`osis-core-v0`, `osis-exchange-v0`) |
| [`extensions/`](extensions/) | Extension manifests and vocabularies |
| [`conformance/`](conformance/) | 104 fixtures, reference engine, evaluators, integrity and robustness checks |
| [`tools/`](tools/) | CLI (`osis.py`, `osis_exchange.py`) |
| [`example/`](example/) | First-steps, support-refunds, cross-domain and collaborative demos |
| [`scripts/`](scripts/) | Link check and requirements index generators |

Indexes: [specification/README.md](specification/README.md), [guides/README.md](guides/README.md), [review/README.md](review/README.md).

## Documents worth opening first

| If you want… | Open |
| --- | --- |
| The idea in a few pages | [guides/OVERVIEW.md](guides/OVERVIEW.md) |
| A reading order | [guides/ONBOARDING.md](guides/ONBOARDING.md) |
| Requirement identifiers | [specification/README.md](specification/README.md) and [REQUIREMENTS-INDEX.md](specification/REQUIREMENTS-INDEX.md) |
| A thirty-minute review path | [review/REVIEW-GUIDE.md](review/REVIEW-GUIDE.md) |
| How to propose a fixture | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Status and limits

What this release does **not** claim (see [INTEROPERABILITY-REPORT](review/INTEROPERABILITY-REPORT.md)):

- An implementation independent of the editor
- Measured product benefit or production deployment evidence
- Safety, security or financial certification
- Completeness of every domain profile
- That natural-language obligations are machine-enforced without review
- That every tool ecosystem already speaks OSIS

A pre-publication review found nineteen inputs on which a pre-release engine reported success, or silence, that the specification did not allow. Those cases are fixed and pinned by fixtures; see `conformance/README.md`.

## How to give feedback

- [GitHub Issues](https://github.com/arvind-subramanian/OSIS-RFC/issues) for findings. The best finding is a failing fixture.
- TODO(editor): enable Discussions if desired, then link them here.
- Security findings: report privately through GitHub (Security tab → Report a vulnerability). See [SECURITY.md](SECURITY.md). Do not open a public issue for security-relevant findings.

Reviewer paths by role (about thirty minutes each) are in [REVIEW-GUIDE](review/REVIEW-GUIDE.md).

## Licence and name

Specification text is [CC BY 4.0](LICENSE-SPEC.txt); code, schemas and fixtures are [Apache License 2.0](LICENSE). [NOTICE](NOTICE) says which applies where. Contributions follow [CONTRIBUTING.md](CONTRIBUTING.md) and carry a Developer Certificate of Origin sign-off. OSIS here means the Open System Intent Specification; it is unrelated to the Open Scripture Information Standard.
