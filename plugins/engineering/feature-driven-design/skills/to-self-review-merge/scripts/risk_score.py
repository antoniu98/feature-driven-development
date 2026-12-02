#!/usr/bin/env python3
"""Risk score and merge verdict for the pull request of one FDD feature. Stdlib only.

  risk_score.py --base REF [--head REF] [--repo DIR] [--feature DIR] [--pr FILE]
                [--review FILE] [--notes FILE] [--out FILE] [--threshold N] [--final]

Facts come from git, the feature folder and `gh pr view --json`; judgement comes from the
reviewer's findings file. Prints the result as JSON. With --out it also writes Review.md
there and the PR comment to review/comment.md beside it.

The gates and weights are explained in ../references/risk-model.md: change both together.
"""
import argparse, datetime, json, re, subprocess, sys
from pathlib import Path

# --- what a path is -------------------------------------------------------------------

# Narrow on purpose: a file wrongly called docs, generated or test is left out of the size and
# the environment-variable scan. No folder name alone (docs/, build/, fixtures/) makes a file one.
DOCS = r"\.(md|mdx|txt|rst|png|jpe?g|gif|svg|webp|ico|pdf)$|(^|/)\.agent/features/|(^|/)licen[sc]e[^/.]*$"
LOCK = (r"(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|bun\.lockb?|cargo\.lock|poetry\.lock|uv\.lock"
        r"|go\.sum|gemfile\.lock|composer\.lock)$")
GENERATED = LOCK + r"|\.min\.(js|css)$|\.snap$"
TEST = (r"(^|/)(tests?|__tests__|e2e|cypress|playwright|__mocks__)/|\.(test|spec)\.[a-z]+$"
        r"|_test\.(go|py|rb)$|(^|/)test_[^/]+\.py$")

GATE_PATHS = {  # gate id -> (title, patterns, also applies to docs)
    "infrastructure": ("Infrastructure change", [
        r"(^|/)dockerfile[^/]*$", r"(^|/)\.dockerignore$", r"(^|/)(docker-)?compose[^/]*\.ya?ml$",
        r"\.(tf|tfvars|hcl|bicep|nomad)$",
        r"(^|/)(terraform|pulumi|cdk|cloudformation|ansible|helm|charts|k8s|kubernetes|kustomize|infra"
        r"|infrastructure|deploy|deployment|deployments|iac)/",
        r"(^|/)pulumi\.[^/]*ya?ml$", r"(^|/)(cdk|serverless|kustomization|skaffold)\.(json|ya?ml)$",
        r"(^|/)\.github/(workflows|actions)/", r"(^|/)\.gitlab-ci\.yml$", r"(^|/)\.circleci/",
        r"(^|/)jenkinsfile$", r"(^|/)(azure|bitbucket)-pipelines\.ya?ml$", r"(^|/)\.buildkite/",
        r"(^|/)(railway|fly|netlify|wrangler|nixpacks)\.(toml|json)$", r"(^|/)(vercel|firebase|now)\.json$",
        r"(^|/)(render|app|heroku|amplify|cloudbuild)\.ya?ml$", r"(^|/)procfile$",
        r"(^|/)\.env\.(example|sample|template|dist)$", r"(^|/)(nginx[^/]*\.conf|caddyfile)$",
    ], False),
    "data": ("Database schema or data migration", [
        r"(^|/)(migrations?|migrate|alembic|flyway|liquibase|drizzle|prisma)/", r"\.sql$",
        r"(^|/)schema\.(prisma|rb|sql)$",
    ], False),
    "secrets": ("Secret or credential file", [
        r"(^|/)\.env(\.(local|production|prod|staging|development|dev|test))?$",
        r"\.(pem|key|p12|pfx|jks|keystore)$", r"(^|/)id_(rsa|ed25519|ecdsa)",
        r"(^|/)(credentials|secrets?|service[-_]?account)[^/]*\.(json|ya?ml|toml)$",
    ], True),
    "policy": ("Agent rules or merge policy changed", [
        r"(^|/)\.agent/config(\.local)?\.yml$", r"(^|/)\.agent/(skills|commands)/", r"(^|/)\.agent/spec\.md$", r"(^|/)\.agent/fddd\.yml$",
        r"(^|/)\.claude/", r"(^|/)\.claude-plugin/", r"(^|/)skill\.md$", r"(^|/)codeowners$",
    ], True),
}

# Read from a new environment variable = someone has to set it where the app runs.
ENV_READ = re.compile(
    r"(?:process\.env\.|import\.meta\.env\.|process\.env\[\s*['\"]|os\.environ(?:\.get)?[\[(]\s*['\"]"
    r"|(?:getenv|Getenv|env::var|ENV\.fetch|Deno\.env\.get)\(\s*['\"]|ENV\[\s*['\"])([A-Z][A-Z0-9_]{2,})")

# Path words that hint at a sensitive area. A hint only: the reviewer, who read the code, says
# whether the area is touched, and a dismissed hint is printed with its reason.
SECURITY = set("auth authn authz authentication authorization login logout signin signup session sessions "
               "permission permissions rbac acl role roles oauth oidc saml sso jwt password passwords passwd "
               "credential credentials crypto encrypt encryption decrypt mfa totp otp keycloak csrf "
               "cors secret secrets".split())
MONEY = set("payment payments billing invoice invoices checkout ledger wallet wallets payout payouts refund "
            "refunds stripe paypal price prices pricing subscription subscriptions charge charges transaction "
            "transactions currency money tax vat balance balances transfer transfers fee fees".split())
CONTRACT = r"(openapi|swagger)[^/]*$|\.(proto|graphql|gql)$"
ENDPOINT = r"(^|/)(api|controllers?|handlers?|endpoints?|resolvers?|rpc)/"
MANIFEST = (r"(^|/)(package\.json|requirements[^/]*\.txt|pyproject\.toml|go\.mod|cargo\.toml|gemfile|pom\.xml"
            r"|build\.gradle(\.kts)?|composer\.json|[^/]+\.csproj)$")
DEP_KEYS = ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")
REVIEWER_GATES = ("infrastructure", "data", "secrets", "policy", "other")
THRESHOLDS = (20, 30, 40, 50, 60)

CAPS = {"size": 15, "surface": 25, "evidence": 20, "product": 10, "review": 20, "application": 10}
SURFACES = {"security": ("Security boundary (login, sessions, permissions, crypto)", SECURITY),
            "money": ("Money (payments, prices, balances)", MONEY)}
TITLES = {"size": "Change size", "surface": "Sensitive surface", "evidence": "Evidence gaps",
          "product": "Product uncertainty", "review": "Review outcome", "application": "Application risk"}
TOO_LARGE = 2500  # production lines one review cannot be trusted to cover
SEVERITIES, OUTCOMES = ("high", "medium", "low"), ("fix", "fixed", "withdrawn", "deferred", "disputed")
FINDING_POINTS = {  # outcome -> severity -> points; None = gate
    "fix": {"high": None, "medium": None, "low": 2},  # scored only with --final: an agreed defect left in
    "deferred": {"high": None, "medium": 8, "low": 1},
    "disputed": {"high": None, "medium": None, "low": None},
    "withdrawn": {"high": 8, "medium": 1, "low": 0},
    "fixed": {"high": 4, "medium": 2, "low": 0},
}
VERDICT_TEXT = {"merge": "safe to merge automatically", "human_review": "needs human review",
                "changes_requested": "changes requested", "wait": "waiting for CI",
                "preliminary": "facts only, not reviewed yet"}


def m(pattern, path):
    return re.search(pattern, path, re.I) is not None


def kind(path):
    return "docs" if m(DOCS, path) else "generated" if m(GENERATED, path) else "test" if m(TEST, path) else "prod"


def tokens(path):
    """Lowercase words of a path: split on separators and camelCase."""
    return {t.lower() for t in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+[a-z]+", path)}


def band(value, steps):
    """steps: [(upper bound, points)], last bound None."""
    return next(p for bound, p in steps if bound is None or value <= bound)


def names(paths, limit=4):
    paths = sorted(set(paths))
    return ", ".join(f"`{p}`" for p in paths[:limit]) + (f" and {len(paths) - limit} more" if len(paths) > limit else "")


# --- facts ----------------------------------------------------------------------------

def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout if check else r


def diff_files(repo, a, b):
    """[{path, old, added, deleted, kind}] between two commits. `old` is set for a rename."""
    out, records = [], iter(git(repo, "diff", "--numstat", "-M", "-z", a, b).split("\0"))
    n = lambda v: 0 if v == "-" else int(v)  # "-" = binary
    for rec in records:
        parts = rec.split("\t")
        if len(parts) != 3:
            continue
        add, dele, path = parts
        old = None
        if not path:  # a rename: the old and the new name follow as their own records
            old, path = next(records), next(records)
        out.append({"path": path, "old": old, "added": n(add), "deleted": n(dele), "kind": kind(path)})
    return out


def new_env_vars(repo, base, head, prod_paths):
    """{NAME: file} for env vars read on added lines whose name is nowhere in the base tree."""
    found, path = {}, None
    if not prod_paths:
        return found
    for line in git(repo, "diff", "-U0", base, head, "--", *prod_paths).splitlines():
        if line.startswith("+++ b/"):
            path = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            for name in ENV_READ.findall(line):
                found.setdefault(name, path)
    return {n: p for n, p in found.items() if git(repo, "grep", "-q", "-w", "-F", n, base, check=False).returncode}


def package_deps(repo, rev, path):
    """The dependency blocks of a package.json at a commit; None when absent or unreadable."""
    r = git(repo, "show", f"{rev}:{path}", check=False)
    try:
        data = json.loads(r.stdout) if r.returncode == 0 else None
        return {k: data.get(k) for k in DEP_KEYS} if isinstance(data, dict) else None
    except ValueError:
        return None


def frontmatter(text):
    block = re.match(r"---\n(.*?)\n---", text or "", re.S)
    return dict(re.findall(r"^(\w+):[ \t]*([^#\n]*?)[ \t]*(?:#.*)?$", block.group(1), re.M)) if block else {}


def bullets(text, heading):
    """Real bullets under a `## heading` or `### heading`: not `None`, not a template placeholder."""
    sec = re.search(rf"^#{{2,3}} {re.escape(heading)}[ \t]*\n(.*?)(?=^#{{1,3}} |\Z)", text or "", re.S | re.M)
    items = re.findall(r"^- (.+)$", sec.group(1), re.M) if sec else []
    return [i for i in items if not re.match(r"(none\b|<|\{\{)", i.strip(), re.I)]


def read(path):
    return path.read_text() if path and path.is_file() else None


def feature_facts(folder):
    if not folder or not folder.is_dir():
        return None
    prd, val, dec = read(folder / "PRD.md"), read(folder / "Validation.md"), read(folder / "Decisions.md")
    tasks = []
    for f in sorted((folder / "tasks").glob("*.json")):
        try:
            t = json.loads(f.read_text())
            tasks.append({"name": f.stem, "status": t.get("status"), "failed": len(t.get("failed_attempts") or [])})
        except ValueError:
            tasks.append({"name": f.stem, "status": "unreadable", "failed": 0})
    verdicts = {}
    if val:
        rows = [[c.strip().lower() for c in r.strip("|").split("|")] for r in re.findall(r"^\|.*\|$", val, re.M)]
        col = next((r.index("verdict") for r in rows if "verdict" in r), None)
        for r in rows:
            if col is not None and len(r) > col and r[col] in ("pass", "fail", "inconclusive", "expected change"):
                verdicts[r[col]] = verdicts.get(r[col], 0) + 1
    prd_fm, val_fm = frontmatter(prd), frontmatter(val)
    return {
        "folder": folder.name,
        "prd_status": prd_fm.get("status"), "stakes": prd_fm.get("stakes"), "design": prd_fm.get("design"),
        "assumed": len(re.findall(r"\[ASSUMED\]", re.sub(r"<!--.*?-->", "", prd or "", flags=re.S))),
        "product_by_agent": bool(dec and re.search(r"^### P\d+", dec, re.M)),
        "validation_status": val_fm.get("status"), "validation_round": int(val_fm.get("round") or 1) if val else None,
        "verdicts": verdicts, "coverage_gaps": bullets(val, "Coverage gaps"),
        "evidence_folders": sum(d.is_dir() for d in (folder / "validation").glob("*")),
        "human_checkpoints": bullets(val, "Human checkpoints") + bullets(dec, "Human checkpoints"),
        "tasks": tasks,
    }


def pr_facts(pr):
    states = []
    for c in pr.get("statusCheckRollup") or []:
        if c.get("__typename") == "StatusContext":
            s = c.get("state", "")
            states.append("pass" if s == "SUCCESS" else "pending" if s in ("PENDING", "EXPECTED") else "fail")
        elif c.get("status") != "COMPLETED":
            states.append("pending")
        else:
            states.append("pass" if c.get("conclusion") in ("SUCCESS", "NEUTRAL", "SKIPPED") else "fail")
    ci = "none" if not states else "fail" if "fail" in states else "pending" if "pending" in states else "pass"
    return {"number": pr.get("number"), "head": pr.get("headRefOid"), "draft": bool(pr.get("isDraft")),
            "mergeable": pr.get("mergeable"), "review_decision": pr.get("reviewDecision") or "",
            "ci": ci, "checks": len(states)}


def unsettled(pr):
    """GitHub has not finished: checks still running, or it is still working out if the PR can merge."""
    return pr["ci"] == "pending" or pr["mergeable"] == "UNKNOWN"


ISSUE_FILE = r"(^|/)\.agent/issues/[^/]+\.md$"


def only_issues_since(repo, sha, head):
    """True when `sha` is an ancestor of head and every commit since only adds or changes parked
    issue files. Such a commit changes nothing the review looked at, so the review still stands."""
    if git(repo, "merge-base", "--is-ancestor", sha, head, check=False).returncode:
        return False
    changed = git(repo, "diff", "--name-only", "--no-renames", "-z", sha, head).split("\0")
    return all(m(ISSUE_FILE, p) for p in changed if p)


def load_review(path, head, repo):
    """The reviewer's findings file, checked. Exits 2 with every fault so the reviewer can fix it."""
    try:
        r = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        r = e
    if not isinstance(r, dict):
        print(f"review file {path}: {r if isinstance(r, Exception) else 'must be a JSON object'}", file=sys.stderr)
        sys.exit(2)
    errs = []
    if not isinstance(r.get("findings"), list):
        errs.append("findings: must be a list")
    for i, f in enumerate(r.get("findings") or []):
        tag = f.get("id", f"#{i + 1}") if isinstance(f, dict) else f"#{i + 1}"
        if not isinstance(f, dict) or not all(f.get(k) for k in ("id", "title", "where")):
            errs.append(f"finding {tag}: needs id, title and where")
            continue
        if f.get("severity") not in SEVERITIES:
            errs.append(f"finding {tag}: severity must be one of {', '.join(SEVERITIES)}")
        if f.get("outcome") not in OUTCOMES:
            errs.append(f"finding {tag}: outcome must be one of {', '.join(OUTCOMES)}")
        if f.get("severity") in ("high", "medium") and f.get("owner") not in ("architect", "product"):
            errs.append(f"finding {tag}: a high or medium finding needs owner architect or product")
    app = r.get("application_risk")
    if (not isinstance(app, dict) or not isinstance(app.get("points"), int) or isinstance(app.get("points"), bool)
            or not 0 <= app["points"] <= CAPS["application"] or not app.get("reason")):
        errs.append(f"application_risk: needs points (integer 0-{CAPS['application']}) and a reason")
    for g in r.get("extra_gates") or []:
        if not isinstance(g, dict) or g.get("gate") not in REVIEWER_GATES or not g.get("evidence"):
            errs.append(f"extra_gates: each needs evidence and a gate from {', '.join(REVIEWER_GATES)}")
    for area in SURFACES:
        s = (r.get("surface") or {}).get(area)
        if not isinstance(s, dict) or not isinstance(s.get("touched"), bool) or not s.get("evidence"):
            errs.append(f"surface.{area}: needs touched (true or false) and evidence")
    sha = str(r.get("reviewed_sha") or "").lower()
    if len(sha) < 7 or not (head.startswith(sha) or only_issues_since(repo, sha, head)):
        errs.append(f"reviewed_sha: must be the commit under review ({head[:12]}), or one that only "
                    "parked issue files were committed after")
    if not isinstance(r.get("complete"), bool):
        errs.append("complete: must be true or false")
    if errs:
        print("\n".join(errs), file=sys.stderr)
        sys.exit(2)
    return r


# --- score ----------------------------------------------------------------------------

def assess(a):
    repo = Path(a.repo).resolve()
    head = git(repo, "rev-parse", a.head).strip()
    base = git(repo, "merge-base", a.base, head).strip()
    files = diff_files(repo, base, head)
    prod = [f for f in files if f["kind"] == "prod"]
    feature = feature_facts(Path(a.feature).resolve() if a.feature else None)
    pr = pr_facts(json.loads(Path(a.pr).read_text())) if a.pr else None
    review = load_review(a.review, head, repo) if a.review else None
    out = Path(a.out).resolve() if a.out else None
    prev = frontmatter(read(out)) if out else {}
    first_head = prev.get("first_head") or head
    if git(repo, "cat-file", "-e", first_head + "^{commit}", check=False).returncode:
        first_head = head

    gates, factors = [], []
    gate = lambda gid, title, evidence: gates.append({"id": gid, "title": title, "evidence": evidence})
    add = lambda group, name, points, evidence="": points and factors.append(
        {"group": group, "name": name, "points": points, "evidence": evidence})

    # Gates: what a revert does not undo, and what a review cannot vouch for.
    for gid, (title, patterns, with_docs) in GATE_PATHS.items():
        # A file moved out of a gated place is still a change to it: both names are checked.
        hits = [p for f in files for p in (f["path"], f["old"])
                if p and (with_docs or kind(p) != "docs") and any(m(pat, p) for pat in patterns)]
        if hits:
            gate(gid, title, names(hits))
    env = new_env_vars(repo, base, head, [f["path"] for f in prod])
    if env:
        gate("infrastructure", "New environment variable",
             ", ".join(f"`{n}` (`{p}`)" for n, p in sorted(env.items())))
    lines = sum(f["added"] + f["deleted"] for f in prod)
    if lines > TOO_LARGE:
        gate("size", "Too large to review reliably", f"{lines} production lines (limit {TOO_LARGE})")
    if not files:
        gate("evidence", "Nothing to review", "the branch has no changes against its base")

    if feature is None:
        gate("evidence", "No feature folder", "no PRD, tasks or validation to judge the change against")
    else:
        if feature["prd_status"] != "approved":
            gate("evidence", "PRD not approved", f"status: {feature['prd_status'] or 'missing'}")
        if feature["validation_status"] != "pass":
            gate("evidence", "No passing black-box validation",
                 f"Validation.md status: {feature['validation_status'] or 'missing'}")
        scenarios = sum(feature["verdicts"].values())
        if feature["validation_status"] == "pass" and feature["evidence_folders"] < scenarios:
            gate("evidence", "Validation evidence missing",
                 f"{scenarios} scenarios judged, {feature['evidence_folders']} evidence folders in validation/")
        open_tasks = [f"{t['name']} ({t['status']})" for t in feature["tasks"] if t["status"] not in ("done", "abandoned")]
        if open_tasks or not feature["tasks"]:
            gate("evidence", "Tasks not finished", ", ".join(open_tasks) or "the feature has no tasks")
        if feature["human_checkpoints"]:
            gate("evidence", "Human checkpoints open", "; ".join(feature["human_checkpoints"])[:400])
    if pr:
        if pr["head"] and pr["head"] != head:
            gate("evidence", "Local branch is not the PR head", f"local {head[:12]}, PR {pr['head'][:12]}")
        if pr["ci"] == "fail":
            gate("evidence", "CI is failing", f"{pr['checks']} checks")
        if pr["mergeable"] == "CONFLICTING":
            gate("evidence", "Merge conflicts", "the branch conflicts with its base")
        if a.ci_timed_out and unsettled(pr):
            gate("evidence", "CI did not finish", "checks or the merge check were still running when the wait ended")
        if pr["review_decision"] in ("CHANGES_REQUESTED", "REVIEW_REQUIRED"):
            gate("evidence", "A person's review is required", pr["review_decision"].replace("_", " ").lower())

    # Size
    add("size", "Production lines changed", band(lines, [(50, 0), (150, 2), (400, 5), (800, 8), (1500, 11), (None, 13)]),
        f"{lines} lines")
    add("size", "Production files changed", band(len(prod), [(8, 0), (20, 1), (None, 2)]), f"{len(prod)} files")

    # Sensitive surface
    hints, dismissed = {}, []
    for area, (title, words) in SURFACES.items():
        hints[area] = [f["path"] for f in prod if tokens(f["path"]) & words]
        said = review["surface"][area] if review else None
        if said and said["touched"]:
            add("surface", title, 25, said["evidence"])
        elif said and hints[area]:
            dismissed.append(f"{title}: path hint {names(hints[area], 2)} dismissed by the reviewer: {said['evidence']}")
    contract = [f["path"] for f in files if f["kind"] != "docs" and m(CONTRACT, f["path"])]
    add("surface", "Published API contract", 8 if contract else 0, names(contract))
    endpoints = [f["path"] for f in prod if m(ENDPOINT, f["path"])]
    add("surface", "Server endpoint code", 5 if endpoints else 0, names(endpoints))
    manifests = [f["path"] for f in files if m(MANIFEST, f["path"])]
    if manifests:
        # Only package.json can be read well enough to say "no dependency changed".
        deps = any(not p.endswith("package.json") or package_deps(repo, base, p) != package_deps(repo, head, p)
                   for p in manifests)
        add("surface", "Dependencies changed" if deps else "Package manifest changed (no dependency)",
            8 if deps else 2, names(manifests))
    elif any(m(LOCK, f["path"]) for f in files):
        add("surface", "Lockfile changed alone", 3)

    # Evidence gaps
    if pr is None or pr["ci"] == "none":
        add("evidence", "No CI checks on the PR", 6, "nothing but the agents' own runs tested this commit")
    if feature:
        v = feature["verdicts"]
        add("evidence", "Inconclusive validation scenarios", min(9, 3 * v.get("inconclusive", 0)), str(v.get("inconclusive", 0)))
        add("evidence", "Validation coverage gaps", min(6, 2 * len(feature["coverage_gaps"])), str(len(feature["coverage_gaps"])))
        add("evidence", "Validation needed fix rounds", min(6, 3 * ((feature["validation_round"] or 1) - 1)),
            f"round {feature['validation_round']}")
        abandoned = [t["name"] for t in feature["tasks"] if t["status"] == "abandoned"]
        add("evidence", "Abandoned tasks", min(8, 4 * len(abandoned)), ", ".join(abandoned))
        failed = sum(t["failed"] for t in feature["tasks"])
        add("evidence", "Failed attempts during the build", 3 if failed >= 3 else 0, str(failed))
    since = sum(f["added"] + f["deleted"] for f in diff_files(repo, first_head, head) if f["kind"] == "prod") \
        if first_head != head else 0
    add("evidence", "Code changed after validation (review fixes)",
        band(since, [(0, 0), (20, 2), (100, 5), (None, 10)]), f"{since} lines since {first_head[:7]}")

    # Product uncertainty
    if feature:
        add("product", "Assumptions in the PRD", min(5, feature["assumed"]), f"{feature['assumed']} marked [ASSUMED]")
        add("product", "Product decided by the agent", 2 if feature["product_by_agent"] else 0, "Decisions.md ## Product")
        add("product", "Changes what users see", 1 if feature["design"] == "required" else 0, "design: required")
        add("product", "Stakes", {"hobby": 0, "internal": 2, "launch": 5}.get(feature["stakes"], 2),
            f"stakes: {feature['stakes'] or 'not set'}")

    # Review outcome and application risk: the reviewer's judgement, which can only add.
    pending = []
    if review:
        for f in review["findings"]:
            if f["outcome"] == "fix" and not a.final:
                pending.append(f"**{f['id']}** ({f['severity']}) {f['title']} — `{f['where']}`")
                continue
            points = FINDING_POINTS[f["outcome"]][f["severity"]]
            label = f"{f['id']} {f['severity']}, {'not fixed' if f['outcome'] == 'fix' else f['outcome']}: {f['title']}"
            if points is None:
                gate("review", "Unsettled review finding", f"{label} (`{f['where']}`)")
            else:
                add("review", label.split(":")[0], points)  # the notes' findings table has the title
        add("application", "Reviewer's judgement of what breaks if this is wrong",
            review["application_risk"]["points"], review["application_risk"]["reason"])
        for g in review.get("extra_gates") or []:
            title = GATE_PATHS[g["gate"]][0] if g["gate"] in GATE_PATHS else "Not undone by a revert"
            gate(g["gate"], f"{title}, found by the reviewer", g["evidence"])
        if not review["complete"]:
            gate("review", "Review incomplete", "the reviewer could not cover the whole change")

    groups = {g: min(cap, sum(f["points"] for f in factors if f["group"] == g)) for g, cap in CAPS.items()}
    score = min(100, sum(groups.values()))
    if not review:
        verdict = "preliminary"
    elif pending:
        verdict = "changes_requested"
    elif gates or score >= a.threshold:
        verdict = "human_review"
    elif pr and unsettled(pr):
        verdict = "wait"
    else:
        verdict = "merge"
    by_kind = {k: sum(f["added"] + f["deleted"] for f in files if f["kind"] == k) for k in ("prod", "test", "docs", "generated")}
    return {
        "verdict": verdict, "score": score, "threshold": a.threshold, "gates": gates, "groups": groups,
        "factors": factors, "pending_fixes": pending, "head": head, "base": base, "first_head": first_head,
        # A round is a commit reviewed, not a run: scoring the same commit again keeps the round.
        "round": max(1, int(prev.get("round") or 0) + (prev.get("head") != head)), "feature": feature, "pr": pr,
        "change": {"lines": by_kind, "files": len(files), "prod_files": [f["path"] for f in prod]},
        "surface_hints": hints, "dismissed_hints": dismissed,
    }


# --- Review.md ------------------------------------------------------------------------

def render(r, notes):
    today = datetime.date.today().isoformat()
    why = (f"{len(r['pending_fixes'])} agreed findings to fix before this can be judged" if r["verdict"] == "changes_requested"
           else "; ".join(sorted({g["title"] for g in r["gates"]})) if r["gates"]
           else f"score {r['score']} is at or above the threshold {r['threshold']}" if r["verdict"] == "human_review"
           else "CI is still running" if r["verdict"] == "wait"
           else "no review yet" if r["verdict"] == "preliminary"
           else f"no gate, and score {r['score']} is under the threshold {r['threshold']}")
    body = [f"## Self-review: risk {r['score']}/100 · {VERDICT_TEXT[r['verdict']]}", "",
            f"Round {r['round']} · commit `{r['head'][:7]}` · human review at {r['threshold']} or above · {today}", "",
            f"> **Why:** {why}", ""]
    if r["pending_fixes"]:
        body += ["### To fix", ""] + [f"- {f}" for f in r["pending_fixes"]] + [""]
    if notes:
        body += [notes.strip(), ""]
    body += ["### Gates", ""]
    body += [f"- **{g['title']}** — {g['evidence']}" for g in r["gates"]] or ["None."]
    body += ["", "### Risk score", "", "| Group | Points | Max | From |", "|---|---|---|---|"]
    for g, cap in CAPS.items():
        parts = [f"{f['name']} (+{f['points']})" + (f": {f['evidence']}" if f["evidence"] else "")
                 for f in r["factors"] if f["group"] == g]
        parts += r["dismissed_hints"] if g == "surface" else []
        body.append(f"| {TITLES[g]} | {r['groups'][g]} | {cap} | {'<br>'.join(parts) or '—'} |")
    body += [f"| **Total** | **{r['score']}** | 100 | |", "", "### Evidence", ""]
    ft, pr, ch = r["feature"], r["pr"], r["change"]["lines"]
    if ft:
        v = ft["verdicts"]
        counts = ", ".join(f"{n} {k}" for k, n in v.items()) or "no scenario table"
        done = sum(t["status"] == "done" for t in ft["tasks"])
        body += [f"- Validation: {ft['validation_status'] or 'missing'}"
                 + (f", round {ft['validation_round']} ({counts}); {len(ft['coverage_gaps'])} coverage gaps" if ft["validation_status"] else ""),
                 f"- Tasks: {done} of {len(ft['tasks'])} done"]
    body += [f"- CI: {pr['ci']} ({pr['checks']} checks)" if pr else "- CI: not checked (no pull request)",
             f"- Change: {ch['prod']} production lines in {len(r['change']['prod_files'])} files, "
             f"{ch['test']} test, {ch['docs']} docs, {ch['generated']} generated", "",
             "<sub>Written by `/to-self-review-merge`. Gates and weights: `references/risk-model.md` in the fddd plugin.</sub>"]
    front = ["---", f"status: {r['verdict']}", f"score: {r['score']}", f"threshold: {r['threshold']}",
             f"feature_id: {ft['folder'][:4] if ft else ''}", f"pr: {pr['number'] if pr else ''}", f"head: {r['head']}",
             f"first_head: {r['first_head']}", f"round: {r['round']}", f"reviewed_at: {today}", "---", ""]
    return "\n".join(front), "\n".join(body) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", required=True, help="the branch the PR merges into, e.g. origin/main")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--feature", help="the feature folder, .agent/features/0NNN-slug")
    ap.add_argument("--pr", help="file holding `gh pr view N --json number,headRefOid,isDraft,mergeable,reviewDecision,statusCheckRollup`")
    ap.add_argument("--review", help="the reviewer's findings.json; without it the result is preliminary")
    ap.add_argument("--notes", help="the reviewer's notes.md, placed in the comment as written")
    ap.add_argument("--out", help="write Review.md here, and review/comment.md beside it")
    ap.add_argument("--threshold", type=int, choices=THRESHOLDS, help="self_review.threshold; required with --review")
    ap.add_argument("--ci-timed-out", action="store_true", help="the wait for CI ended: unfinished checks send the PR to a person")
    ap.add_argument("--final", action="store_true", help="no fix round is left: an unfixed finding counts as open")
    a = ap.parse_args()
    if a.review and a.threshold is None:
        ap.error("--threshold is required with --review: pass self_review.threshold from the config")
    a.threshold = a.threshold or 40
    result = assess(a)
    if a.out:
        front, body = render(result, read(Path(a.notes)) if a.notes else None)
        out = Path(a.out).resolve()
        (out.parent / "review").mkdir(parents=True, exist_ok=True)
        out.write_text(front + body)
        (out.parent / "review" / "comment.md").write_text(body)
        result["comment"] = str(out.parent / "review" / "comment.md")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
