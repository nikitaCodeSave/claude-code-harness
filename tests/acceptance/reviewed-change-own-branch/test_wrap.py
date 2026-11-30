"""#16, *Commands*: `/harness:wrap`.

- After the owner confirms, it commits, pushes the branch and opens a pull request whose body names
  the issues it closes; it does not close a GitHub or GitLab spec or ticket itself.
- With no remote, it proposes merging the branch into the main branch locally and then closes the
  spec or ticket.
- A spec's line-by-line check comes before the pull request.

`/harness:wrap` speaks to the owner in the first person ("After I confirm"), so "after the owner
confirms" is read as a confirmation before the commit. The step that commits may be one block or a
list with what is nested under it; either is one block here. "Before the pull request" is read by
position: the line-by-line check stands before the sentence that opens the pull request, or the
sentence that holds it says it comes before."""
import re

from ownbranch import (MAIN_BRANCH, NEG, PR, WRAP, all_sentences, best, blocks, body, in_order, short, with_all)

OPENS_PR = rf"\b(?:open|opens|opened|opening|create|creates|created|raise|raises|file|files)\b[^.;]{{0,40}}?(?:{PR})"
NAMES_CLOSED = (r"\bCloses #|\bcloses #|\bFixes #|\bResolves #"
                r"|\bissues? (?:it|that it|this) closes\b|\b(?:names|lists|references) the issues?\b[^.;]*?\bclos")


def test_wrap_commits_pushes_and_opens_a_pull_request_after_the_owner_confirms():
    bs = blocks(body(WRAP))
    checks = {
        "after the owner confirms, it commits": lambda t: in_order(t, r"\bconfirm", r"\bcommit"),
        "pushes the branch": lambda t: in_order(t, r"\bcommit", r"\bpush\w*\b[^.;]*?\bbranch\b|\bpush"),
        "opens a pull request": lambda t: in_order(t, r"\bpush", OPENS_PR),
        "whose body names the issues it closes": NAMES_CLOSED,
    }
    near, gaps = best(with_all(bs, r"\bcommit"), checks)
    assert not gaps, f"/harness:wrap's commit lacks: {gaps}\n  {short(near or '', 700)}"


def test_wrap_does_not_close_a_github_or_gitlab_spec_or_ticket_itself():
    denied = [s for s in all_sentences(body(WRAP))
              if re.search(r"\bclos", s, re.I) and re.search(NEG, s, re.I)
              and re.search(r"\bGitHub\b", s) and re.search(r"\bGitLab\b", s)
              and re.search(r"\bspecs?\b|\btickets?\b|\bissues?\b", s, re.I)]
    assert denied, "/harness:wrap does not say it leaves closing a GitHub or GitLab spec or ticket to the merge"


def test_wrap_with_no_remote_proposes_a_local_merge_then_closes():
    checks = {
        "with no remote": r"\bno remote\b|\bwithout a remote\b|\.scratch/",
        "proposes": r"\bpropos",
        "merging the branch into the main branch": rf"\bmerg\w*\b[^.;]*?\bbranch\b[^.;]*?(?:{MAIN_BRANCH})",
        "locally": r"\blocal(?:ly)?\b",
        "then closes the spec or ticket": lambda t: in_order(t, r"\bmerg", r"\bclos\w*\b[^.;]*?\b(?:spec|ticket)s?\b"),
    }
    near, gaps = best(blocks(body(WRAP)), checks)
    assert not gaps, f"/harness:wrap, with no remote, lacks: {gaps}\n  {short(near or '', 700)}"


def test_the_line_by_line_check_comes_before_the_pull_request():
    sents = all_sentences(body(WRAP))
    # kept: a spec's line-by-line check
    lbl = [i for i, s in enumerate(sents) if re.search(r"\bline by line\b", s, re.I)]
    assert lbl, "/harness:wrap no longer goes through a spec line by line"
    opens = [i for i, s in enumerate(sents) if re.search(OPENS_PR, s, re.I) and i not in lbl]
    assert opens, "/harness:wrap opens no pull request"
    both = [sents[i] for i in lbl if re.search(PR, sents[i])]
    said = [s for s in both if in_order(s, r"\bline by line\b", r"\bbefore\b", PR)]
    assert said or min(lbl) < min(opens), (
        "/harness:wrap's line-by-line check of a spec does not come before the pull request:\n  "
        + "\n  ".join(sents[i] for i in lbl) + "\n  opens: " + sents[min(opens)])
