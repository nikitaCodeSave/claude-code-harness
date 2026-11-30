"""#13, *Who writes `CODING_STANDARDS.md`*: `/harness:wrap` step 1 has a bullet for a judgement call
the owner settled in the session (a correction, a review finding the owner upheld) that
`CODING_STANDARDS.md` lacks. It is written as one citable rule — a name, the rule, why; a mechanical
rule becomes a test, check or linter rule instead; the first such rule creates the file.

What #13 keeps of `/harness:wrap` — its five steps, closures only after confirmation, the commit
before the removals — is asserted first, so a rewrite that drops it fails while the test still fails
now on the missing bullet. Step 1's other catches (ADR, issue, glossary) stay with
`wrap-five-steps-and-skill/test_wrap_steps.py`. The flow text's "a judgement call goes to
`CODING_STANDARDS.md`" is asserted in `test_one_review.py`.

The command is read as the model reads it when `/harness:wrap` is typed: its body, step by step. The
wrap speaks in the owner's voice ("Work I explicitly told you to drop"), so "the owner settled" may
read "I settled"."""
import re

from onereview import CS, JUDGEMENT, WRAP, body, flat, in_order, missing, short


def wrap_steps() -> list[list[str]]:
    """The top-level numbered steps of the command, each as its lines."""
    out: list[list[str]] = []
    cur: list[str] | None = None
    for line in body(WRAP).splitlines():
        if re.match(r"^\d+[.)]\s", line):
            cur = [line]
            out.append(cur)
        elif cur is not None and (line[:1] in (" ", "\t") or not line.strip()):
            cur.append(line)
        elif cur is not None:
            cur = None
    return out


def bullets(step: list[str]) -> list[str]:
    """The list items nested under a step, each with its continuation lines, flattened."""
    out: list[list[str]] = []
    cur: list[str] | None = None
    indent = 0
    for line in step[1:]:
        m = re.match(r"^(\s+)[-*+]\s", line)
        if m:
            cur, indent = [line], len(m.group(1))
            out.append(cur)
        elif cur is not None and line.strip() and len(line) - len(line.lstrip()) > indent:
            cur.append(line)
        else:
            cur = None
    return [flat(" ".join(b)) for b in out]


SETTLED_BY_OWNER = r"\bsettl\w*|\bdecided\b|\bruled\b"
UPHELD = r"\buph[eo]ld\b|\bkept\b|\baccepted\b|\bagreed\b|\bconfirmed\b|\bendorsed\b|\bstood by\b"
LACKS = (r"\blacks?\b|\bnot (?:yet )?(?:in|there)\b|\bmissing\b|\babsent\b|\bisn't in\b"
         r"|\bdoes(?: not|n't) (?:have|hold|contain|record)\b")


def test_wrap_step_1_catches_a_settled_judgement_call_coding_standards_lacks():
    steps = wrap_steps()
    # kept: five steps; closures only after confirmation; the commit before the removals
    assert len(steps) == 5, f"/harness:wrap has {len(steps)} steps, not five"
    closures = flat(" ".join(steps[2]))
    assert re.search(r"\bclos", closures, re.I) and re.search(r"\bconfirm", closures, re.I), \
        f"step 3 of /harness:wrap no longer proposes closures that wait for confirmation:\n  {short(closures)}"
    commit = flat(" ".join(steps[4]))
    assert in_order(commit, r"\bconfirm", r"\bcommit", r"\bremov"), \
        f"step 5 of /harness:wrap no longer commits the work before the removals, after confirmation:\n  {commit}"

    step1 = steps[0]
    candidates = [b for b in bullets(step1) if CS in b]
    assert candidates, ("step 1 of /harness:wrap has no bullet for a judgement call `CODING_STANDARDS.md` "
                        "lacks:\n  " + "\n  ".join(short(b, 120) for b in bullets(step1)))
    problems = {}
    for b in candidates:
        gaps = missing(b, {
            "a judgement call": JUDGEMENT,
            "settled by the owner": SETTLED_BY_OWNER,
            "in the session": r"\bsession\b",
            "a correction": r"\bcorrect",
            "a review finding": r"\breview\b[^.;]{0,20}\bfindings?\b|\bfindings?\b[^.;]{0,30}\breview",
            "the owner upheld": UPHELD,
            "that `CODING_STANDARDS.md` lacks": LACKS,
            "written as one citable rule": lambda t: bool(re.search(r"\bcit(?:able|e|ed)\b", t, re.I)
                                                          and re.search(r"\brules?\b", t, re.I)),
            "a name": r"\bname\b|\bnamed\b|\btitle\b",
            "why": r"\bwhy\b|\breason\b|\bbecause\b|\brationale\b",
            "a mechanical rule becomes a test, check or linter rule instead":
                lambda t: all(re.search(p, t, re.I) for p in (r"\bmechanical\b", r"\btests?\b", r"\bchecks?\b", r"\blint")),
            "the first such rule creates the file": r"\bfirst\b[^.;]*\bcreat|\bcreat\w*\b[^.;]*\bfirst\b",
        })
        if not gaps:
            return
        problems[b] = gaps
    assert False, ("step 1 of /harness:wrap does not catch a judgement call the owner settled that "
                   "`CODING_STANDARDS.md` lacks:\n  " + "\n  ".join(f"{g}: {b}" for b, g in problems.items()))
