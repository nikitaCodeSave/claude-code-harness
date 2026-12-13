# Coding standards

The judgement calls a review of a diff in this repository checks against: each needs a reader,
because no check enforces it. A rule that `evals/mech/`, `tests/acceptance/` or `release.sh`
enforces is not listed — the check is the rule. Read this with `AGENTS.md`: its *Boundaries*,
*Conventions that are not obvious* and *Reviewing work here* are standards too and are not repeated
here.

A rule enters when the owner settles it on a basis — more than one source, research, a first-party
source, established practice or a measurement — as a named rule, the breach it catches and its
basis; one incident is not a basis by itself (`AGENTS.md`, *Single-incident does not become an
invariant*). A mechanical rule becomes a check instead. A rule
nothing needs any more goes.

## Checks and tests

### A new or changed check is shown to fail

A check the diff adds or changes is seen red on a planted defect, failing on its own assertion and
not on an import error or a broken fixture, next to a green control; the commit says so.
- Breach: only a green run is reported; the red came from a broken fixture; the check's oracle
  cannot see a change under `plugins/`.
- Basis: #2 *Testing Decisions*; `evals/README.md`; 6d74cb6; 946abe7; 0d95ec1; 0a39859.

### A test checks a decision where it is met

A test reads the shipped text, the command or the hook output the way the model or the user meets
it, checks the decision, not its wording, and takes expected values from the ticket, not from the
text as it stands.
- Breach: a test pinned to one phrasing; expected values copied from the current docs.
- Basis: #2 and #10 *Testing Decisions*; 0d95ec1; abd4699.

### A test holds after the next release

A test written for a release reads that release's own `CHANGELOG.md` heading and stays green when
a later release moves the version: it pins neither `plugin.json`'s version nor whichever release
the CHANGELOG names last.
- Breach: `version == "4.1.0"` asserted against `plugin.json`; the newest `## [` section read as the
  release under test.
- Basis: #12, tests pinning 4.0.0 deleted; 40b01c0; bbad713.

### A verification claim names the level it checked

A commit, the CHANGELOG or a document says which level ran — text-level tests, `mech`, headless
sessions, a real terminal — and names any suite it skipped, with why.
- Breach: "checked in the CLI" for text-level tests; a red run read as evidence.
- Basis: 8ff879f; #2 user story 35; 117bce4; 0b6b8e1.

## Claims and evidence

### A measured claim keeps its conditions

A claim resting on a run keeps its n, what was pooled and what was not varied; a rewrite or a
shortening keeps every caveat.
- Breach: a comparison stated as the effect of one variable when the arms differed in another too;
  pooled runs presented as one series.
- Basis: 3c204f1; 7ab37e2; 8ff879f; ADR 0003.

### An attribution is checked against its source

A quote is verbatim, a figure matches its source, and "X says…" is something X says.
- Breach: a claim credited to a study that does not contain it.
- Basis: 6d74cb6; b6cc22d; f07fbd9; `.claude/audits/lifecycle-3-2-0/`.

### A measured command prompt stays as measured

A diff to `/harness:task` or another measured prompt changes only what its ticket names, and the
CHANGELOG says the changed part is not re-measured.
- Breach: rewording the interview while changing where the spec goes.
- Basis: ADR 0002 and ADR 0003, *Consequences*; #2; ee0d7c0.

### An edit from an observation shows its need, then its basis

A change that comes from an observation names the need — a loss, or a defect in the kit's own text —
and then the basis of each line it adds or changes. An independent case is another project or
materially different conditions; comments from one run of one project are one case, and a repeat
raises priority without being a threshold.
- Breach: a line taken because a source exists for it; two comments from one run counted as two
  cases; a case the agent settled and reported taken as a loss.
- Basis: #58, *Problem Statement* and decision 8.1; `AGENTS.md`, *Single-incident does not become
  an invariant*.

## Documents

### Documents describe the present

No "now" set against an old state and no before and after — beyond the dates, versions and phrases
M7 catches, and in files M7 does not scan: `GLOSSARY.md`, `AGENTS.md`, `CODING_STANDARDS.md`,
`docs/agents/`, `evals/README.md`. ADRs,
`CHANGELOG.md`, `docs/research/`, commit messages and frozen files are exempt.
- Breach: "removes only what the kit now supplies".
- Basis: `GLOSSARY.md`, *Transition narrative*; 1daf874; 5589167; the wrap of #11.

### The Russian twins change with their English files

`README.ru.md` and `docs/manual.ru.md` say what `README.md` and `docs/manual.md` say, in the same
change; commands to type stay in English.
- Breach: a fix in one language only.
- Basis: 4680514; 8ff879f; 8ab19a0; #10 user story 23.

### Glossary terms, not their *Avoid* words

Shipped text and documents use the `GLOSSARY.md` term; a term that enters them or changes meaning
updates the glossary in the same change.
- Breach: "flow" for a route; "migration" for a translation.
- Basis: 5589167; 15dddb6; 4413b03; 5108fbb; #10 user story 26.

### A line goes in the flow text only if no command carries it

A line goes in the flow text only if it must hold in a session where no command was typed; a step
of one route goes in that route's command.
- Breach: a step of the ticket route — the break step, the criterion table — written into the flow
  text, where it is paid for on every turn of every session.
- Basis: #29, decision 11; `AGENTS.md`, *Conventions that are not obvious*: every line of the flow
  text is paid for on every turn of every session.

### A line added to shipped text replaces or generalizes

A line added to the flow text, a command or a template replaces or generalizes an existing phrase
where it can; what does not fit goes to the manual. The change reports the word counts of the flow
text and of the commands before and after (`wc -w`). No check enforces a count.
- Breach: a caveat appended after a sentence it could have been folded into; a change to shipped
  text reported without the counts.
- Basis: #58, *Problem Statement* and decision 8.2; `AGENTS.md`, *Conventions that are not obvious*:
  every line of the flow text is paid for on every turn of every session.

## Duplication that is deliberate

Not a smell here; check instead that the copies agree (`AGENTS.md`, *Reviewing work here*: grep the
mechanism's name across the tree):
- the English and Russian twins of the README and the manual;
- one fact in several shipped files, since each command is read on its own when typed: the review
  choice is in the flow text and in `/harness:start`, where specs live is in the flow text, the
  setup skill and the commands that read or write them.
