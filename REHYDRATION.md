# Python 3.14 rehydration receipt

This change rebuilds the archived Python 3.7 application on Python 3.14. It is
an application rehydration candidate, not a deployment record.

## Baseline

- Source commit: `4b95fb2227dfeb5dd1a45d89b2bf48630b93fd28`
- Declared runtime: Python 3.7
- ORM stack: SQLAlchemy 1.1.9 and Flask-SQLAlchemy 2.2
- Python 3.14 baseline install: failed while building the legacy `psycopg2`
  dependency because `pg_config` was unavailable
- OSV-Scanner 2.5.0: 109 advisory matches, representing 101 distinct advisory
  identifiers across 16 packages

## Candidate

- Runtime: Python 3.14.7
- Base image: `python:3.14-slim` pinned to digest
  `sha256:ce40764625a4ff50df3548277632e7f96c4e77fe75fa848aae9885476e7df5a4`
- Production dependencies: fully pinned in `requirements/prod.lock.txt`
- Compatibility changes: Flask JWT callbacks/decorators, Flask-SQLAlchemy model
  base, SQLAlchemy types and PostgreSQL driver URL, Marshmallow envelope fields,
  CORS registration, and pytest fixtures
- Original and new tests: 33 passed on Python 3.14.7
- OSV-Scanner 2.5.0: zero vulnerability matches in the candidate dependency
  graph
- Container: built successfully as a non-root runtime; Gunicorn configuration
  and `/health` smoke check passed

## Second proof run

The stacked proof change adds a named client-visible API journey:

1. register a user
2. read the authenticated user
3. publish an article
4. list and read the article through the public API
5. delete it and verify it is no longer reachable

CI publishes the JUnit report, complete OSV JSON, CycloneDX SBOM, baseline
installation-failure receipt, and a machine-readable receipt binding those
files to the exact candidate commit. The reports are downloadable from the
GitHub Actions run; Thanos links to the same run instead of replacing it with
static green cards.

## Proof boundary and remaining work

The original API/model tests plus the named API journey are bounded preservation
evidence: they prove the behaviors covered by those tests, not full observational
equivalence. The run still reports deprecation, short test-key, and SQLAlchemy
relationship warnings.
Those warnings are retained as follow-up work rather than hidden or treated as
failures of this bounded runtime rehydration.

No image was pushed, no environment was changed, and no cutover was performed.
