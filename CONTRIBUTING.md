# Contributing to OSIS

**Where to send findings:** [GitHub Issues](https://github.com/arvind-subramanian/OSIS-RFC/issues). TODO(editor): contact email.

OSIS is a draft. The most useful contribution is evidence that it is wrong, unclear or unnecessary. Agreement is welcome, but a reproducible disagreement moves the specification further.

## The most useful kinds of contribution

| Contribution | How to send it |
| --- | --- |
| A wrong verdict: the engine passes something it should not, or blocks something it should allow | A fixture (below) that fails, with one sentence saying which requirement it breaks |
| An ambiguity: two readings of the text that give different verdicts | Both readings, and a fixture on which they disagree |
| A second implementation | A conformance declaration (IMPLEMENTATIONS.md §3) and the list of fixtures you pass and fail |
| A domain gap | The commitment you could not express, in your field's own terms |
| A study design critique | What would make you disbelieve the result of EVALUATION-PROTOCOL.md, and what would fix it |
| Related work we missed | A link, the date you checked it, and what it already solves |

Security-relevant findings, such as a way for content or an agent to gain authority, go through [SECURITY.md](SECURITY.md) first.

## Writing a fixture

A fixture is a YAML file in `conformance/fixtures/` with an `id`, a `title`, the requirements it `covers`, an `input` snapshot (or `base` and `candidate` for impact, or `input` and `task` for projection) and an `expect` block. Only the keys you list in `expect` are checked. See `S01.yaml` for a small example and `conformance/README.md` for the runner.

```sh
# Requires Python 3.12 or newer
pip install -r conformance/requirements.txt
python conformance/osis_check.py conformance/fixtures/YOUR.yaml -v
```

A disagreement with an existing fixture is filed against that fixture (GOVERNANCE.md §3). It usually exposes an ambiguity, which is the most valuable feedback the specification receives.

## Rules for changes

- No normative change without a fixture, or a stated reason why the behaviour cannot yet be expressed as one.
- Identifiers are never reused.
- Claims about other work must cite a published source and the date it was checked.
- Breaking changes are allowed before a part is Candidate and are listed in CHANGELOG.md with their migration consequence.

## Licence and sign-off

Contributions to specification text are made under CC BY 4.0, and contributions of code, schemas and fixtures under the Apache License 2.0 (NOTICE). Each commit carries a Developer Certificate of Origin sign-off (`git commit -s`), which states that you have the right to contribute it under those licences.
