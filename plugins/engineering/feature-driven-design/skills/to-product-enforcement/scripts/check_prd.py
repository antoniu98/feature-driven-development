#!/usr/bin/env python3
"""Mechanical quality gate for a PRD written from references/prd-template.md.

Checks what can be checked without judgement, so the skill's self-audit and any
downstream orchestrator can rely on the same rules:

- frontmatter keys and status, plus the feature keys inside .agent/features/
- a `size: small` feature PRD stays within the small limits
- every required section is present
- IDs (US, FR, NFR, AC) are defined once
- every user story, FR and NFR is covered by at least one acceptance criterion
- every acceptance criterion has a scenario or rule, a Verify method, an
  Expected result, and says who verifies it
- no vague words in requirements or criteria (quoted or backticked text is exempt)
- no leftover placeholders
- the Delivery contract has its required parts

Fenced code blocks are opaque to every rule. A struck-through definition
(`- ~~**FR-3** ...~~`) is a removed requirement and is ignored.
- open questions marked blocking stop an approved PRD
- success metrics have a target and a window

Usage:
    check_prd.py <path-to-prd>

Exit status: 0 no errors (warnings may remain), 1 errors found, 2 usage error.
"""

import os
import re
import sys

REQUIRED_SECTIONS = [
    "summary",
    "problem",
    "goals and non-goals",
    "personas",
    "user stories",
    "behavior",
    "non-functional requirements",
    "acceptance criteria",
    "success metrics",
    "assumptions and risks",
    "scope, appetite and rollout",
    "open questions",
    "delivery contract",
]
REQUIRED_CONTRACT_PARTS = ["verification environment", "done when", "human checkpoints", "stop and escalate"]
REQUIRED_FRONTMATTER = ["feature", "slug", "status", "created"]
STATUSES = {"draft", "approved"}
DESIGN_VALUES = {"required", "none"}
SIZE_VALUES = {"small", "standard"}
SMALL_MAX_MUST = 3
SMALL_MAX_CRITERIA = 12
SMALL_MAX_LINES = 150
MUST_STORY_RE = re.compile(r"^\s*- \*\*US-\d+\*\*\s*·\s*Must\b")
FEATURE_PATH_RE = re.compile(r"/\.agent/features/(\d{4})-[^/]+/[^/]+$")
VERIFY_METHODS = {"test", "command", "browser", "query", "manual"}
VERIFIERS = {"agent", "human"}

# Words that make a requirement untestable. Quoted UI copy and code spans are
# stripped before matching, so a button labelled "Quick add" is not flagged.
VAGUE = [
    "fast", "faster", "quick", "quickly", "slow", "easy", "easily", "simple",
    "simply", "intuitive", "intuitively", "user-friendly", "seamless",
    "seamlessly", "robust", "graceful", "gracefully", "properly", "correctly",
    "appropriate", "appropriately", "reasonable", "reasonably", "efficient",
    "efficiently", "scalable", "flexible", "smooth", "smoothly", "nice",
    "modern", "optimal", "optimize", "optimise", "minimize", "minimise",
    "maximize", "maximise", "significant", "significantly", "acceptable",
    "adequate", "adequately", "securely", "as needed", "if possible",
    "such as", "and/or", "etc", "handles edge cases", "works well",
]
# Slashes and dots around a word make it a path or a name (/etc/hosts), not prose.
VAGUE_RE = re.compile(
    r"(?<![\w/.-])(" + "|".join(re.escape(w) for w in VAGUE) + r")(?![\w/-])",
    re.IGNORECASE,
)
# Case-sensitive on purpose: "todo app" is a feature, "TODO" is a gap.
PLACEHOLDER_RE = re.compile(r"\{\{|<!-- guide:|\bTODO\b|\bTBD\b|\?\?\?|\[NEEDS CLARIFICATION")
NEGATIVE_RE = re.compile(
    r"\b(not|never|cannot|reject\w*|denie[sd]|deny|invalid|error\w*|fail\w*|"
    r"refus\w*|unauthori[sz]ed|forbidden|expired|unchanged|unmodified|continue to)\b",
    re.IGNORECASE,
)

FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
SECTION_RE = re.compile(r"^##\s+(?:\d+\.\s*)?(.+?)\s*$")
SUBSECTION_RE = re.compile(r"^###\s+(.+?)\s*$")
DEFINITION_RE = re.compile(r"^\s*[-*]\s+\*\*((?:US|FR|NFR)-\d+)\*\*")
AC_HEADING_RE = re.compile(r"^####\s+(AC-\d+)\b")
# Accepts the colon inside or outside the bold: "**Given:**" and "**Given**:".
AC_FIELD_RE = re.compile(
    r"^\s*[-*]\s+\*\*(Covers|Given|When|Then|Rule|Verify|Expected|Verified by)"
    r"(?:\s*\(([^)]*)\))?(?::\*\*|\*\*:)\s*(.*)$"
)
# Ends an AC block: the next criterion or any heading above level 4. Other level-4
# headings inside a criterion ("#### Examples") are part of it.
AC_END_RE = re.compile(r"^(####\s+AC-\d+\b|#{1,3}\s)")
ID_REF_RE = re.compile(r"\b(?:US|FR|NFR)-\d+\b")
QUOTED_RE = re.compile(r"`[^`]*`|\"[^\"]*\"|“[^”]*”")
CODE_SPAN_RE = re.compile(r"`[^`]*`")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
BULLET_RE = re.compile(r"^\s*[-*]\s")
# Stands in for a line of fenced code: indented, so it reads as continuation text,
# and inert to every heading, ID, placeholder and vague-word rule.
CODE_LINE = "    [code]"


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, line, msg):
        self.errors.append((line, msg))

    def warn(self, line, msg):
        self.warnings.append((line, msg))


def mask_fences(lines):
    """Replace fenced code (fences included) with CODE_LINE, keeping line numbers."""
    masked, inside = [], False
    for line in lines:
        if FENCE_RE.match(line):
            inside = not inside
            masked.append(CODE_LINE)
        else:
            masked.append(CODE_LINE if inside else line)
    return masked


def vague_words(text):
    return sorted({m.group(1).lower() for m in VAGUE_RE.finditer(QUOTED_RE.sub("", text))})


def parse_frontmatter(text, report):
    m = FRONTMATTER_RE.match(text)
    if not m:
        report.error(1, "no YAML frontmatter block at the top of the file")
        return {}
    fields = {}
    for raw in m.group(1).splitlines():
        if ":" in raw and not raw.lstrip().startswith("#"):
            key, _, value = raw.partition(":")
            # As in YAML, only " #" starts a comment: "C# SDK" keeps its "#".
            fields[key.strip()] = re.split(r"\s#", value, maxsplit=1)[0].strip().strip("\"'")
    for key in REQUIRED_FRONTMATTER:
        if not fields.get(key):
            report.error(1, f"frontmatter is missing '{key}'")
    status = fields.get("status", "")
    if status and status not in STATUSES:
        report.error(1, f"frontmatter status '{status}' is not one of {sorted(STATUSES)}")
    return fields


def check_feature_frontmatter(fields, folder_number, report):
    feature_id = fields.get("feature_id")
    if feature_id != folder_number:
        report.error(1, f"frontmatter feature_id '{feature_id}' does not match folder number '{folder_number}'")
    if not fields.get("touches"):
        report.error(1, "frontmatter is missing 'touches'")
    if fields.get("design") not in DESIGN_VALUES:
        report.error(1, f"frontmatter design must be one of {sorted(DESIGN_VALUES)}")
    if fields.get("size", "standard") not in SIZE_VALUES:
        report.error(1, f"frontmatter size must be one of {sorted(SIZE_VALUES)}")


def check_small_size(lines, criteria, report):
    """A `size: small` PRD must stay within the template's small limits."""
    must = sum(1 for line in lines if MUST_STORY_RE.match(line))
    if must > SMALL_MAX_MUST:
        report.error(1, f"size is small but the PRD has {must} Must stories (at most {SMALL_MAX_MUST}); "
                        "set size: standard or cut scope")
    if len(criteria) > SMALL_MAX_CRITERIA:
        report.warn(1, f"size is small but the PRD has {len(criteria)} criteria (aim for at most {SMALL_MAX_CRITERIA})")
    if len(lines) > SMALL_MAX_LINES:
        report.warn(1, f"size is small but the PRD is {len(lines)} lines (aim for at most about {SMALL_MAX_LINES})")


def split_sections(lines):
    """Map lowercased `##` heading text -> (start line index, end line index)."""
    starts = []
    for i, line in enumerate(lines):
        m = SECTION_RE.match(line)
        if m:
            starts.append((m.group(1).lower().replace("behaviour", "behavior"), i))
    sections = {}
    for n, (name, start) in enumerate(starts):
        end = starts[n + 1][1] if n + 1 < len(starts) else len(lines)
        sections[name] = (start, end)
    return sections


def find_section(sections, wanted):
    for name, span in sections.items():
        if name.startswith(wanted):
            return span
    return None


def table_rows(lines, start, end):
    """Rows of the first markdown table in lines[start:end] as dicts keyed by header."""
    rows, header = [], None
    for i in range(start, end):
        line = lines[i].strip()
        if not line.startswith("|"):
            if header is not None:
                break
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if header is None:
            # "Blocking?" and "Blocking" are the same column.
            header = [re.sub(r"[^a-z ]", "", c.lower()).strip() for c in cells]
        elif not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            rows.append((i + 1, dict(zip(header, cells))))
    return rows


def check_acceptance_criteria(lines, span, report):
    """Parse `#### AC-n` blocks; return {ac_id: (line, fields, covers)}."""
    criteria = {}
    if span is None:
        return criteria
    start, end = span
    i = start
    while i < end:
        m = AC_HEADING_RE.match(lines[i])
        if not m:
            i += 1
            continue
        ac_id, ac_line = m.group(1), i + 1
        fields, current = {}, None
        j = i + 1
        while j < end and not AC_END_RE.match(lines[j]):
            f = AC_FIELD_RE.match(lines[j])
            if f:
                current = f.group(1).lower()
                fields[current] = (j + 1, (f.group(2) or "").strip().lower(), f.group(3).strip())
            elif current and current != "verified by" and lines[j].strip():
                # Wrapped text or an example table belongs to the field above it.
                line, method, value = fields[current]
                fields[current] = (line, method, f"{value} {lines[j].strip()}".strip())
            j += 1
        if ac_id in criteria:
            report.error(ac_line, f"{ac_id} is defined more than once")
        covers = set(ID_REF_RE.findall(fields.get("covers", (0, "", ""))[2]))
        criteria[ac_id] = (ac_line, fields, covers)

        has_scenario = all(k in fields and fields[k][2] for k in ("given", "when", "then"))
        has_rule = "rule" in fields and fields["rule"][2]
        if not (has_scenario or has_rule):
            report.error(ac_line, f"{ac_id} needs Given/When/Then or a Rule")
        if not covers:
            report.error(ac_line, f"{ac_id} has no Covers line naming a US, FR or NFR")
        verify = fields.get("verify")
        if not verify or not verify[2]:
            report.error(ac_line, f"{ac_id} has no Verify line")
        elif verify[1] not in VERIFY_METHODS:
            report.error(verify[0], f"{ac_id} Verify method '{verify[1] or '(none)'}' is not one of {sorted(VERIFY_METHODS)}")
        if not fields.get("expected", (0, "", ""))[2]:
            report.error(ac_line, f"{ac_id} has no Expected line")
        verifier = fields.get("verified by", (0, "", ""))[2].lower()
        if verifier not in VERIFIERS:
            report.error(ac_line, f"{ac_id} 'Verified by' must be one of {sorted(VERIFIERS)}")
        elif verify and verify[1] == "manual" and verifier == "agent":
            report.error(ac_line, f"{ac_id} is verified manually, so 'Verified by' must be human")
        for key in ("given", "when", "then", "rule", "expected"):
            if key in fields:
                words = vague_words(fields[key][2])
                if words:
                    report.error(fields[key][0], f"{ac_id} {key} uses vague wording: {', '.join(words)}")
        i = j
    if not criteria:
        report.error(start + 1, "Acceptance criteria section has no '#### AC-n' blocks")
    return criteria


def main(argv):
    if len(argv) != 2:
        print("usage: check_prd.py <path-to-prd>", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return 2

    report = Report()
    lines = mask_fences(text.splitlines())
    fields = parse_frontmatter(text, report)
    feature_path = FEATURE_PATH_RE.search(os.path.abspath(path))
    if feature_path:
        check_feature_frontmatter(fields, feature_path.group(1), report)
    sections = split_sections(lines)

    for wanted in REQUIRED_SECTIONS:
        if find_section(sections, wanted) is None:
            report.error(1, f"missing section '## {wanted}'")

    contract = find_section(sections, "delivery contract")
    if contract:
        subs = [SUBSECTION_RE.match(lines[i]).group(1).lower()
                for i in range(*contract) if SUBSECTION_RE.match(lines[i])]
        for part in REQUIRED_CONTRACT_PARTS:
            if not any(s.startswith(part) for s in subs):
                report.error(contract[0] + 1, f"Delivery contract is missing '### {part}'")

    for n, line in enumerate(lines, 1):
        if PLACEHOLDER_RE.search(CODE_SPAN_RE.sub("", line)):
            report.error(n, f"leftover placeholder: {line.strip()[:80]}")

    defined = {}
    for n, line in enumerate(lines, 1):
        m = DEFINITION_RE.match(line)
        if not m:
            continue
        ident = m.group(1)
        if ident in defined:
            report.error(n, f"{ident} is defined more than once (first at line {defined[ident]})")
            continue
        defined[ident] = n
        if not ident.startswith("US-"):
            # A definition wrapped onto indented lines is checked as one text.
            text_lines, j = [line], n
            while (j < len(lines) and lines[j].strip() and lines[j][0].isspace()
                   and not BULLET_RE.match(lines[j]) and not lines[j].lstrip().startswith("|")):
                text_lines.append(lines[j])
                j += 1
            words = vague_words(" ".join(text_lines))
            if words:
                report.error(n, f"{ident} uses vague wording: {', '.join(words)}")

    criteria = check_acceptance_criteria(lines, find_section(sections, "acceptance criteria"), report)
    if feature_path and fields.get("size") == "small":
        check_small_size(lines, criteria, report)
    covered = set().union(*(c[2] for c in criteria.values())) if criteria else set()
    for ident, n in defined.items():
        if ident not in covered:
            report.error(n, f"{ident} is not covered by any acceptance criterion")
    for ac_id, (n, _, covers) in criteria.items():
        for ref in sorted(covers - set(defined)):
            report.error(n, f"{ac_id} covers {ref}, which is not defined")

    if criteria and not any(
        NEGATIVE_RE.search(" ".join(v[2] for k, v in f.items() if k in ("given", "when", "then", "rule", "expected")))
        for _, f, _ in criteria.values()
    ):
        report.warn(1, "no acceptance criterion covers an error, refusal or must-not-change case")

    human = [ac for ac, (_, f, _) in criteria.items() if f.get("verified by", (0, "", ""))[2].lower() == "human"]
    if contract and human:
        contract_text = "\n".join(lines[contract[0]:contract[1]])
        missing = [ac for ac in human if not re.search(rf"\b{ac}\b", contract_text)]
        if missing:
            report.warn(contract[0] + 1, f"human-verified criteria not listed in the Delivery contract: {', '.join(missing)}")

    if criteria and len(human) * 2 > len(criteria):
        report.warn(1, f"{len(human)} of {len(criteria)} criteria need a human — the loop cannot run unattended; "
                       "look for observable proxies an agent can check")

    questions = find_section(sections, "open questions")
    if questions:
        for n, row in table_rows(lines, *questions):
            if row.get("blocking", "").lower().startswith("yes"):
                if fields.get("status") == "approved":
                    report.error(n, "approved PRD still has a blocking open question")
                else:
                    report.warn(n, "blocking open question — resolve before approval")

    metrics = find_section(sections, "success metrics")
    if metrics:
        for n, row in table_rows(lines, *metrics):
            for col in ("target", "window"):
                if col in row and not row[col]:
                    report.error(n, f"success metric '{row.get('metric', '?')}' has no {col}")
            if "baseline" in row and not row["baseline"]:
                report.warn(n, f"success metric '{row.get('metric', '?')}' has no baseline")

    print(f"PRD check: {path}")
    for n, msg in sorted(report.errors):
        print(f"ERROR  L{n:<4} {msg}")
    for n, msg in sorted(report.warnings):
        print(f"WARN   L{n:<4} {msg}")
    print(f"Result: {len(report.errors)} error(s), {len(report.warnings)} warning(s); "
          f"{len(criteria)} acceptance criteria, {len(defined)} requirements")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
