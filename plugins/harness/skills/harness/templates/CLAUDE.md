# <project>
<!-- harness -->

<2–4 lines: what this is, who uses it, what "done" usually means here. No marketing.>

## Commands

```bash
<install>
<test>                 # the whole repo; a single test: e.g. pytest tests/test_x.py::test_y
<lint / format / typecheck>
<run, if there is one>
```

The whole-repo check: these exit 0; it runs in CI, and locally when the owner asks.
<Multi-component: each component's own commands are in its CLAUDE.md, loaded when work touches it.>
<CI-only checks, or ones that need a service or credentials: name them here with what they need.>

## Boundaries

- **Always:** <update the test or schema a change touches>
- **Ask first:** a new CI job · a new class of slow tests (Docker, network, browser end-to-end) ·
  <migrations · new dependencies · anything under infra/>
- **Never:** <commit secrets · edit vendor/ · force-push> — those a permission rule can express
  are mirrored in .claude/settings.json
