"""Shared helpers for the acceptance tests of issue #6 (spec #2): `/harness:start` holds the routes;
the review base is the merge-base with the main branch.

The interfaces under test are the ones the ticket names: the text of the two commands the model
reads when they are typed (`plugins/harness/skills/start/SKILL.md`, its frontmatter included, and
`plugins/harness/skills/check/SKILL.md`), and `./evals/run.sh mech` for M10 and the green suite.

Expected values come from #6 and from the map and on-ramps in #2 ("Implementation Decisions →
Commands → start", user stories 15 and 19–22), and from #6's comment: the old kit block is
recognised the way the hook recognises it — a heading line `## How we work` or `## Project
knowledge` in the `CLAUDE.md` that carries the marker.

The command's own layout is the builder's: a route may be a list item, a paragraph, a nested list or
a fenced diagram. `blocks()` reads each top-level list item with everything nested under it, each
paragraph and each fenced block as one unit, so a route is found whichever of these it is.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PLUGIN = REPO / "plugins" / "harness"
START = PLUGIN / "skills" / "start" / "SKILL.md"
CHECK = PLUGIN / "skills" / "check" / "SKILL.md"


def flat(text: str) -> str:
    """Prose wraps across lines; match it as one line."""
    return " ".join(text.split())


def split_frontmatter(text: str) -> tuple[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def body(path: Path) -> str:
    return split_frontmatter(path.read_text())[1]


def allowed_tools(path: Path) -> list[str]:
    """The `allowed-tools` entries of a skill's frontmatter, as a comma list or a YAML list."""
    front = split_frontmatter(path.read_text())[0].splitlines()
    for i, line in enumerate(front):
        m = re.match(r"^allowed-tools:\s*(.*)$", line)
        if not m:
            continue
        value = m.group(1).strip()
        if value.startswith("["):
            value = value.strip("[]")
        if value:
            out, depth, cur = [], 0, ""
            for ch in value:
                depth += ch == "("
                depth -= ch == ")"
                if ch == "," and depth == 0:
                    out.append(cur)
                    cur = ""
                else:
                    cur += ch
            out.append(cur)
            return [e.strip().strip("'\"") for e in out if e.strip()]
        items = []
        for nxt in front[i + 1:]:
            mm = re.match(r"^\s+-\s+(.+)$", nxt)
            if not mm:
                break
            items.append(mm.group(1).strip().strip("'\""))
        return items
    return []


def blocks(text: str) -> list[str]:
    """Top-level list items (with what is nested under them), paragraphs and fenced blocks, each
    flattened to one line."""
    out: list[list[str]] = []
    cur: list[str] | None = None
    fenced = False
    blank_before = True
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            if not fenced:
                cur = [line]
                out.append(cur)
            else:
                assert cur is not None
                cur.append(line)
                cur = None
            fenced = not fenced
            blank_before = False
            continue
        if fenced:
            assert cur is not None
            cur.append(line)
            continue
        if not line.strip():
            blank_before = True
            continue
        indented = line[:1] in (" ", "\t")
        top_item = re.match(r"^(?:[-*+]|\d+\.)\s+", line)
        if cur is None or top_item or (blank_before and not indented):
            cur = [line]
            out.append(cur)
        else:
            cur.append(line)
        blank_before = False
    return [flat(" ".join(b)) for b in out]


def with_all(chunks: list[str], *patterns: str) -> list[str]:
    """The chunks matching every pattern (case-insensitive)."""
    return [c for c in chunks if all(re.search(p, c, re.I) for p in patterns)]


def in_order(chunk: str, *patterns: str) -> bool:
    """Each pattern matches after the previous one's match."""
    pos = 0
    for p in patterns:
        m = re.compile(p, re.I).search(chunk, pos)
        if not m:
            return False
        pos = m.end()
    return True


def cmd(name: str) -> str:
    """A slash command as a whole name: `/to-spec` but not `/to-specs`, `/x/to-spec` or `a/to-spec`."""
    return rf"(?<![\w/:.-]){re.escape(name)}(?![\w-])"


# --- the mechanical suite on a copy of the working tree ------------------------------------------

def git(path: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "user.name=acceptance", "-c", "user.email=acceptance@example.invalid", *args],
        cwd=path, check=check, capture_output=True, text=True,
    )


def copy_kit(dest: Path) -> Path:
    """The working tree as it stands (tracked and new files), without tests/ and eval results."""
    listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=REPO,
                            capture_output=True, check=True).stdout.decode().split("\0")
    for rel in filter(None, listed):
        if rel.startswith(("tests/", "evals/results/")) or not (REPO / rel).is_file():
            continue
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, dest / rel)
    (dest / "evals" / "results").mkdir(parents=True, exist_ok=True)
    git(dest, "init", "-q")
    git(dest, "add", "-A")
    git(dest, "commit", "-qm", "copy")
    return dest


def mech(kit: Path, home: Path | None = None) -> tuple[int, str]:
    """(exit code, full output) of `./evals/run.sh mech` in `kit`; with `home`, as a user whose
    Claude config directory is `home/.claude`."""
    env = dict(os.environ)
    if home is not None:
        env = {k: v for k, v in env.items() if not k.startswith("CLAUDE_")}
        env.update(HOME=str(home), CLAUDE_CONFIG_DIR=str(home / ".claude"))
    proc = subprocess.run(["bash", "evals/run.sh", "mech"], cwd=kit, env=env, capture_output=True,
                          text=True, timeout=600)
    return proc.returncode, proc.stdout + proc.stderr


def fails(out: str) -> str:
    """The FAIL lines and what is indented under them; the tail if there are none."""
    lines = out.splitlines()
    keep = [ln for ln in lines if "FAIL" in ln or ln.startswith("    ")]
    return "\n".join(keep) if keep else "\n".join(lines[-40:])


# --- the installed mattpocock-skills plugin, mirrored under a stand-in home ----------------------

CONFIG = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
PLUGIN_KEY = "mattpocock-skills@mattpocock"


def installed_mattpocock() -> Path | None:
    """The install path `installed_plugins.json` records for mattpocock-skills, or None."""
    f = CONFIG / "plugins" / "installed_plugins.json"
    if not f.is_file():
        return None
    entries = json.loads(f.read_text()).get("plugins", {}).get(PLUGIN_KEY) or []
    for e in entries:
        p = Path(e.get("installPath", ""))
        if (p / ".claude-plugin" / "plugin.json").is_file():
            return p
    return None


def _mirror_plugin(src: Path, dest: Path) -> None:
    """The plugin's manifests and skill files, without node_modules or git metadata."""
    for f in src.rglob("*"):
        rel = f.relative_to(src)
        if not f.is_file() or rel.parts[0] in ("node_modules", ".git") or "node_modules" in rel.parts:
            continue
        if rel.parts[0] not in (".claude-plugin", "skills"):
            continue
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dest / rel)


def stand_in_home(root: Path) -> Path:
    """A home directory whose `.claude/plugins` holds the installed mattpocock-skills (install cache
    and marketplace clone) at the same relative paths, with the registry files pointing at them."""
    home = root / "home"
    plugins = home / ".claude" / "plugins"
    real = CONFIG / "plugins"
    install = installed_mattpocock()
    assert install is not None, f"mattpocock-skills is not installed under {real}: nothing to mirror"

    registry = json.loads((real / "installed_plugins.json").read_text())
    entries = registry["plugins"][PLUGIN_KEY]
    for e in entries:
        src = Path(e["installPath"])
        rel = src.relative_to(real) if src.is_relative_to(real) else Path("cache/mattpocock/mattpocock-skills") / src.name
        _mirror_plugin(src, plugins / rel)
        e["installPath"] = str(plugins / rel)
    plugins.mkdir(parents=True, exist_ok=True)
    (plugins / "installed_plugins.json").write_text(
        json.dumps({"version": registry.get("version", 2), "plugins": {PLUGIN_KEY: entries}}, indent=2))

    known_file = real / "known_marketplaces.json"
    if known_file.is_file():
        known = json.loads(known_file.read_text())
        mp = known.get("mattpocock")
        if mp and Path(mp.get("installLocation", "")).is_dir():
            src = Path(mp["installLocation"])
            rel = src.relative_to(real) if src.is_relative_to(real) else Path("marketplaces/mattpocock")
            _mirror_plugin(src, plugins / rel)
            mp["installLocation"] = str(plugins / rel)
            (plugins / "known_marketplaces.json").write_text(json.dumps({"mattpocock": mp}, indent=2))
    return home


def rename_upstream(home: Path, old: str, new: str) -> int:
    """Rename skill `old` to `new` in every mirrored copy of mattpocock-skills, the way an upstream
    release would: the manifest's `skills` entry, the skill's directory and its frontmatter `name`.
    Returns how many copies carried the skill."""
    done = 0
    for manifest in (home / ".claude" / "plugins").rglob(".claude-plugin/plugin.json"):
        data = json.loads(manifest.read_text())
        if data.get("name") != "mattpocock-skills":
            continue
        root = manifest.parent.parent
        skills = data.get("skills") or []
        for i, entry in enumerate(skills):
            path = Path(entry)
            if path.name != old:
                continue
            src, dst = root / path, root / path.with_name(new)
            if src.is_dir():
                src.rename(dst)
                sk = dst / "SKILL.md"
                if sk.is_file():
                    sk.write_text(re.sub(rf"(?m)^name:\s*{re.escape(old)}\s*$", f"name: {new}", sk.read_text()))
            skills[i] = entry[: len(entry) - len(old)] + new
            done += 1
        manifest.write_text(json.dumps(data, indent=2) + "\n")
    return done
