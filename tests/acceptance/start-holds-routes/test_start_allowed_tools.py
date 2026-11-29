"""#6, criterion 2: `gh` is in `allowed-tools` of `/harness:start`.

`/harness:start` reads the tracker (open `harness` issues and their comments, criterion 3) without
a permission prompt only if its frontmatter allows `gh` through Bash."""
import re

from routes import START, allowed_tools


def test_gh_is_in_allowed_tools():
    tools = allowed_tools(START)
    gh = [t for t in tools if re.fullmatch(r"Bash\(\s*gh(?:[\s:][^)]*)?\)", t)]
    assert gh, f"allowed-tools of /harness:start has no Bash(gh ...) entry: {tools}"
