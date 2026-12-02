#!/usr/bin/env python3
"""Show and edit .agent/config.yml with a draft: edits live in .agent/config.draft.yml and
change nothing until `save`. Stdlib only.

  fdd_config.py [--repo DIR] show | set KEY VALUE | defaults | reset | save | serve [--port N]
"""
import argparse, json, re, secrets, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULTS_FILE = HERE.parents[2] / ".agent" / "templates" / "config.yml"
EDITOR = HERE.parent / "assets" / "editor.html"

EFFORT = ["low", "medium", "high", "xhigh", "max"]
SCHEMA = {  # key -> ("enum", options) | ("bool",) | ("str",)
    "mode": ("enum", ["ask", "manual", "auto"]),
    "git.worktree": ("enum", ["never", "ask", "always"]),
    "git.worktree_dir": ("str",),
    "git.branch_prefix": ("str",),
    "git.commit": ("enum", ["never", "per_task", "on_complete"]),
    "git.push": ("enum", ["never", "on_complete"]),
    "git.pr": ("enum", ["never", "ask", "on_complete"]),
    "git.pr_draft": ("bool",),
    "validation.run": ("enum", ["always", "ask", "never"]),
    "self_review.run": ("enum", ["never", "ask", "always"]),
    "self_review.merge": ("enum", ["never", "auto"]),
    "self_review.threshold": ("enum", ["20", "30", "40", "50", "60"]),
    "self_review.merge_method": ("enum", ["squash", "merge", "rebase"]),
    "self_review.discussion_rounds": ("enum", ["1", "2", "3", "4", "5"]),
    "self_review.fix_rounds": ("enum", ["0", "1", "2", "3", "4"]),
    "product.run_validation": ("bool",),
}
for _p in ["product", "design", "engineering", "build", "validate_author", "validate_tester", "review"]:
    SCHEMA[f"agents.{_p}.model"] = ("enum", ["opus", "sonnet", "haiku"])
    SCHEMA[f"agents.{_p}.effort"] = ("enum", EFFORT)

KEY_LINE = re.compile(r"^(\s*)([A-Za-z_]\w*):(?:\s+(.*?))?\s*$")


def strip_comment(line):
    return re.sub(r"(^|\s)#.*$", "", line).rstrip()


def parse(text):
    """Flat {dotted.key: value} from the block-style subset the config uses."""
    out, stack = {}, []
    for raw in text.splitlines():
        line = strip_comment(raw)
        m = KEY_LINE.match(line) if line.strip() else None
        if not m:
            continue
        depth, key, val = len(m.group(1)) // 2, m.group(2), m.group(3)
        stack = stack[:depth] + [key]
        if val:
            out[".".join(stack)] = coerce(val.strip().strip("\"'"))
    return out


def coerce(v):
    return {"true": True, "false": False}.get(v, v)


def fmt(v):
    return "true" if v is True else "false" if v is False else str(v)


def render(values):
    """The defaults template, comments included, with `values` filled in."""
    out, stack = [], []
    for raw in DEFAULTS_FILE.read_text().splitlines():
        m = KEY_LINE.match(strip_comment(raw)) if raw.strip() and not raw.lstrip().startswith("#") else None
        if m:
            depth, key, val = len(m.group(1)) // 2, m.group(2), m.group(3)
            stack = stack[:depth] + [key]
            dotted = ".".join(stack)
            if val and dotted in values:
                raw = f"{m.group(1)}{key}: {fmt(values[dotted])}"
        out.append(raw)
    return "\n".join(out) + "\n"


def check(key, value):
    if key not in SCHEMA:
        return f"unknown key {key}"
    kind = SCHEMA[key]
    if kind[0] == "enum" and str(value) not in kind[1]:
        return f"{key}: {value!r} not one of {', '.join(kind[1])}"
    if kind[0] == "bool" and not isinstance(value, bool):
        return f"{key}: {value!r} must be true or false"
    if kind[0] == "str" and (not str(value).strip() or isinstance(value, bool)):
        return f"{key}: must be a non-empty string"
    return None


def coerce_input(key, raw):
    return coerce(raw) if SCHEMA.get(key, ("",))[0] == "bool" else raw


class Repo:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.saved_file = self.root / ".agent" / "config.yml"
        self.draft_file = self.root / ".agent" / "config.draft.yml"
        if not (self.root / ".agent").is_dir():
            sys.exit(f"{self.root} has no .agent/ folder: run /onboard_repo first")

    def defaults(self):
        return parse(DEFAULTS_FILE.read_text())

    def saved(self):
        vals = self.defaults()
        if self.saved_file.exists():
            vals.update({k: v for k, v in parse(self.saved_file.read_text()).items() if not check(k, v)})
        return vals

    def draft(self):
        if not self.draft_file.exists():
            return None
        vals = self.saved()
        vals.update({k: v for k, v in parse(self.draft_file.read_text()).items() if not check(k, v)})
        return vals

    def write_draft(self, vals):
        self.draft_file.write_text(render(vals))

    def save(self, vals):
        errs = [e for k, v in vals.items() if (e := check(k, v))]
        if errs:
            raise ValueError("; ".join(errs))
        self.saved_file.write_text(render(vals))
        self.draft_file.unlink(missing_ok=True)


def cmd_show(repo):
    saved, draft, defaults = repo.saved(), repo.draft(), repo.defaults()
    print(f"saved file: {repo.saved_file if repo.saved_file.exists() else 'none (defaults apply)'}")
    print("draft: " + ("yes, NOT in effect until `save`" if draft else "none"))
    print(f"{'key':28} {'saved':12} {'draft':12} default")
    for k in SCHEMA:
        d = draft[k] if draft else "-"
        mark = "*" if draft and draft[k] != saved[k] else " "
        print(f"{k:28} {fmt(saved[k]):12} {fmt(d) if draft else '-':12} {fmt(defaults[k])} {mark}")


def cmd_set(repo, key, raw):
    value = coerce_input(key, raw)
    if err := check(key, value):
        sys.exit(err)
    vals = repo.draft() or repo.saved()
    vals[key] = value
    repo.write_draft(vals)
    print(f"draft: {key} = {fmt(value)} (unsaved)")


def serve(repo, port):
    token = secrets.token_urlsafe(16)
    html = EDITOR.read_text().replace("__TOKEN__", token)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, ctype="application/json"):
            data = body.encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def local(self):
            return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

        def do_GET(self):
            if not self.local():
                return self.send(403, "{}")
            if self.path == "/":
                return self.send(200, html, "text/html")
            if self.path == "/api/state":
                schema = [{"key": k, "type": v[0], "options": v[1] if v[0] == "enum" else None} for k, v in SCHEMA.items()]
                return self.send(200, json.dumps({"schema": schema, "defaults": repo.defaults(), "saved": repo.saved(),
                                                  "file": str(repo.saved_file), "exists": repo.saved_file.exists()}))
            self.send(404, "{}")

        def do_POST(self):
            if not self.local() or self.headers.get("X-Token") != token or self.path != "/api/save":
                return self.send(403, "{}")
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                repo.save({**repo.defaults(), **body["values"]})
                self.send(200, json.dumps({"ok": True, "saved": repo.saved()}))
            except (ValueError, KeyError, TypeError) as e:
                self.send(400, json.dumps({"ok": False, "error": str(e)}))

    srv = HTTPServer(("127.0.0.1", port), H)
    print(f"http://127.0.0.1:{srv.server_port}/  (Ctrl-C to stop)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    s = sub.add_parser("set"); s.add_argument("key"); s.add_argument("value")
    sub.add_parser("defaults"); sub.add_parser("reset"); sub.add_parser("save")
    sv = sub.add_parser("serve"); sv.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    repo = Repo(a.repo)
    if a.cmd == "show":
        cmd_show(repo)
    elif a.cmd == "set":
        cmd_set(repo, a.key, a.value)
    elif a.cmd == "defaults":
        repo.write_draft(repo.defaults())
        print("draft: all keys set to shipped defaults (unsaved)")
    elif a.cmd == "reset":
        repo.draft_file.unlink(missing_ok=True)
        print("draft discarded; the saved file is unchanged")
    elif a.cmd == "save":
        d = repo.draft()
        if d is None:
            sys.exit("no draft to save")
        repo.save(d)
        print(f"saved {repo.saved_file}")
    else:
        serve(repo, a.port)


if __name__ == "__main__":
    main()
