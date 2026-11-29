---
name: release
description: Cut a release of tally — run the suite, bump the version, date the changelog, tag. Use when asked to release or publish a version of tally.
---

# Release tally

1. On a clean tree, `python -m pytest -q` passes.
2. Bump `version` in `pyproject.toml`: a new column read from the export is a minor release, a
   fix is a patch.
3. In `CHANGELOG.md`, rename `## Unreleased` to `## <version> — <YYYY-MM-DD>` and open an empty
   `## Unreleased` above it.
4. Commit `release: <version>` and tag it `v<version>`. Pushing the tag is the owner's step: the
   two invoicing laptops install from tags.
