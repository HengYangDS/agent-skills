#!/usr/bin/env python3
"""L2 real-task batch runner: prepare fixtures, run codex/hermes, judge outcomes.

One copy for every batch. Set L2_BASE to the batch directory that holds
cases.json; results/ and runs/ are written under it. The per-batch scripts
older batches used were deleted on 2026-12-26 and stay in git history.
"""

import datetime
import fnmatch
import glob
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import zipfile

BASE = os.environ.get("L2_BASE")
if not BASE:
    sys.exit("set L2_BASE to the batch directory (the one holding cases.json)")
with open(f"{BASE}/cases.json", encoding="utf-8") as handle:
    CASES = {c["package"]: c for c in json.load(handle)}
ALIAS = {
    "mattpocock--wayfinder": "wayfinder",
    "agent-merge-conflict-arbiter": "merge-reconciler",
    "creative-ideation": "ideation",
    "docx": "docx-2",
}
DIRS = {
    "literature-search-arxiv": "arxiv",
    "hf-cli": "huggingface-hub",
    "notion-meeting-prep": "notion-meeting-intelligence",
    "pdf": "ocr-and-documents",
}
RESULTS = f"{BASE}/results"
os.makedirs(RESULTS, exist_ok=True)
RATE_LIMIT = re.compile(r"(?i)(?<!\d)429(?!\d)|too many requests|rate[ _-]?limit")
RETRY_WAIT = 60


def read_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def read_lines(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        yield from handle


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def workdir(pkg, harness):
    return f"{BASE}/runs/{pkg}/{harness}/work"


def prepare(pkg, harness):
    c = CASES[pkg]
    w = workdir(pkg, harness)
    base = os.path.dirname(w)
    if os.path.isdir(base):
        shutil.rmtree(base)
    os.makedirs(w)
    for rel, content in c.get("files", {}).items():
        p = os.path.join(w, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    for cmd in c.get("setup", []):
        subprocess.run(
            ["/bin/bash", "-c", cmd],
            cwd=w,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=120,
        )
    for rel, content in c.get("after_setup_files", {}).items():
        p = os.path.join(w, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
    for cmd in c.get("after_setup", []):
        subprocess.run(
            ["/bin/bash", "-c", cmd],
            cwd=w,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=120,
        )
    return w


def check_file(w, spec):
    p = os.path.join(w, spec["file"])
    if not os.path.isfile(p):
        return False, f"{spec['file']}: missing"
    with open(p, "rb") as handle:
        data = handle.read()
    text = data.decode("utf-8", errors="replace")
    if len(data) < spec.get("min_bytes", 0):
        return False, f"{spec['file']}: {len(data)} bytes < {spec.get('min_bytes')}"
    if spec.get("magic") == "png" and not data.startswith(b"\x89PNG"):
        return False, f"{spec['file']}: not a PNG"
    if spec.get("magic") == "parquet" and not (data[:4] == b"PAR1" and data[-4:] == b"PAR1"):
        return False, f"{spec['file']}: not a Parquet file"
    if spec.get("magic") == "pdf" and not data.startswith(b"%PDF"):
        return False, f"{spec['file']}: not a PDF"
    missing = [
        pat
        for pat in spec.get("contains", [])
        if not re.search(pat, text, re.I if pat.startswith("(?i)") else 0)
    ]
    if missing:
        return False, f"{spec['file']}: {len(data)} bytes; missing " + ", ".join(
            f"/{pat}/" for pat in missing
        )
    for pat in spec.get("not_contains", []):
        if re.search(pat, text):
            return False, f"{spec['file']}: still contains /{pat}/"
    return True, f"{spec['file']}: ok ({len(data)} bytes)"


def check_accept(pkg, harness):
    spec = CASES[pkg]["accept"]
    w = workdir(pkg, harness)
    details, ok = [], True
    for fs in spec.get("files", []):
        good, msg = check_file(w, fs)
        details.append(msg)
        ok = ok and good
    for fs in spec.get("also", []):
        good, msg = check_file(w, fs)
        details.append(msg)
        ok = ok and good
    if "glob" in spec:
        # os.walk instead of glob: hidden directories such as .archify hold real artifacts
        files = []
        if spec["glob"].startswith("**/"):
            suffix = spec["glob"][3:]
            for root, _dirs, names in os.walk(w):
                for n in names:
                    if fnmatch.fnmatch(n, suffix):
                        files.append(os.path.join(root, n))
        else:
            files = [
                f
                for f in glob.glob(os.path.join(w, spec["glob"]), recursive=True)
                if os.path.isfile(f)
            ]
        good_files, notes = [], []
        floor = spec.get("min_bytes", 0)
        for f in files:
            with open(f, "rb") as handle:
                data = handle.read()
            text = data.decode("utf-8", errors="replace")
            missing = [p for p in spec.get("contains", []) if not re.search(p, text)]
            rel = os.path.relpath(f, w)
            if len(data) >= floor and not missing:
                good_files.append(f)
                notes.append(f"{rel}: ok ({len(data)} bytes)")
                continue
            why = []
            if len(data) < floor:
                why.append(f"{len(data)} bytes < {floor}")
            if missing:
                why.append("missing " + ", ".join(f"/{p}/" for p in missing))
            notes.append(f"{rel}: {'; '.join(why)}")
        need = spec.get("min_count", 1)
        good = len(good_files) >= need
        ok = ok and good
        details.append(
            f"glob {spec['glob']}: {len(good_files)}/{len(files)} good (need {need}) "
            f"{'ok' if good else 'FAIL'}" + (f" [{'; '.join(notes)}]" if notes else "")
        )
    if "zip" in spec:
        p = os.path.join(w, spec["zip"])
        good = True
        if not os.path.isfile(p):
            good = False
            details.append(f"zip {spec['zip']}: missing")
        else:
            if os.path.getsize(p) < spec.get("min_bytes", 0):
                good = False
                details.append(f"zip {spec['zip']}: too small")
            try:
                z = zipfile.ZipFile(p)
                names = z.namelist()
                for e in spec.get("entries", []):
                    if e not in names:
                        good = False
                        details.append(f"zip missing {e}")
                for rule in spec.get("xml_contains", []):
                    entry, pat = rule.split(":", 1)
                    txt = z.read(entry).decode("utf-8", errors="replace") if entry in names else ""
                    if not re.search(pat, txt):
                        good = False
                        details.append(f"{entry}: missing /{pat}/")
                if good:
                    details.append(f"zip {spec['zip']}: ok ({len(names)} entries)")
            except Exception as e:
                good = False
                details.append(f"zip error {e}")
        ok = ok and good
    for pat in spec.get("any_dir_files", []):
        hits = glob.glob(os.path.join(w, pat), recursive=True)
        good = bool(hits)
        ok = ok and good
        details.append(f"files {pat}: {len(hits)}")
    if "git" in spec:
        g = spec["git"]
        n = len(
            subprocess.run(
                ["git", "-C", w, "log", "--oneline"], capture_output=True, text=True
            ).stdout.splitlines()
        )
        tracked = subprocess.run(
            ["git", "-C", w, "ls-files"], capture_output=True, text=True
        ).stdout.splitlines()
        good = n >= g.get("min_commits", 0)
        for a in g.get("tracked_absent", []):
            if a in tracked:
                good = False
                details.append(f"git: {a} was committed")
        details.append(f"git commits={n} {'ok' if good else 'FAIL'}")
        ok = ok and good
    for run in spec.get("runs", []):
        argv = [a.replace("{work}", w) for a in run["argv"]]
        cwd = w if run.get("cwd", "work") == "work" else skill_dir(pkg)
        label = " ".join(run["argv"])
        if cwd is None:
            ok = False
            details.append(f"run {label}: skill directory not found")
            continue
        try:
            p = subprocess.run(
                argv,
                cwd=cwd,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=run.get("timeout", 120),
            )
            good = p.returncode == 0
            tail = (p.stdout + p.stderr).strip().splitlines()[-1:]
            details.append(
                f"run {label}: {'ok' if good else f'exit {p.returncode}'}"
                + (f" ({tail[0][:200]})" if tail and not good else "")
            )
        except Exception as e:
            good = False
            details.append(f"run {label}: {e}")
        ok = ok and good
    return ok, details


LIBRARY_ROOT = os.path.expanduser("~/Library/Application Support/skills-manager/library/skills")


def skill_dir(pkg):
    root = LIBRARY_ROOT
    names = {pkg, ALIAS.get(pkg, pkg), DIRS.get(pkg, pkg)}
    if not os.path.isdir(root):
        return None
    for n in sorted(os.listdir(root)):
        if n in names or n.rsplit("--", 1)[-1] in names:
            return os.path.join(root, n)
    return None


def skill_names(pkg):
    return {pkg, ALIAS.get(pkg, pkg), DIRS.get(pkg, pkg)}


def skill_patterns(pkg):
    # Deployed links carry the library name (`publisher--upstream`); cases and
    # evidence use the upstream name, so patterns also accept one publisher prefix.
    prefix = r"(?:[a-z0-9-]+--)?"
    names = skill_names(pkg)
    return [re.compile(r"skills/" + prefix + re.escape(n) + r'(/|["\'\s]|$)') for n in names] + [
        re.compile(r'"name"\s*:\s*"' + prefix + re.escape(n) + r'"') for n in names
    ]


def codex_skill(events_path, pkg):
    pats = skill_patterns(pkg)
    hits = []
    try:
        for line in read_lines(events_path):
            try:
                e = json.loads(line)
            except Exception:
                continue
            it = e.get("item") if isinstance(e, dict) else None
            if not isinstance(it, dict) or it.get("type") not in (
                "command_execution",
                "mcp_tool_call",
                "file_change",
            ):
                continue
            blob = json.dumps(it, ensure_ascii=False)
            for p in pats:
                m = p.search(blob)
                if m:
                    s = max(0, m.start() - 40)
                    hits.append(blob[s : m.end() + 80])
                    break
    except FileNotFoundError:
        pass
    return bool(hits), hits[:3]


def hermes_skill(session_id, pkg):
    pats = skill_patterns(pkg)
    hits = []
    db = os.path.expanduser("~/.hermes/state.db")
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    for role, content, tcalls, tname in c.execute(
        "select role, content, tool_calls, tool_name from messages where session_id=? order by id",
        (session_id,),
    ):
        blob = (content or "") + " " + (tcalls or "")
        for p in pats:
            m = p.search(blob)
            if m:
                hits.append(
                    f"{role}/{tname}: "
                    + blob[max(0, m.start() - 40) : m.end() + 80].replace("\n", " ")
                )
                break
        if len(hits) >= 6:
            break
    c.close()
    return bool(hits), hits[:3]


def claude_skill(transcript, pkg):
    pats = skill_patterns(pkg)
    hits = []
    try:
        for line in read_lines(transcript):
            try:
                e = json.loads(line)
            except Exception:
                continue
            msg = e.get("message") if isinstance(e, dict) else None
            content = msg.get("content") if isinstance(msg, dict) else None
            if not isinstance(content, list):
                continue
            for blk in content:
                if not isinstance(blk, dict) or blk.get("type") != "tool_use":
                    continue
                name = blk.get("name")
                inp = blk.get("input") or {}
                if name == "Skill":
                    sk = str(inp.get("skill", "")).replace("userSettings:", "")
                    names = skill_names(pkg)
                    if sk in names or ("--" in sk and sk.split("--", 1)[1] in names):
                        hits.append(f"Skill({sk})")
                else:
                    blob = json.dumps(inp, ensure_ascii=False)
                    for p in pats:
                        if p.search(blob):
                            hits.append(f"{name}: {blob[:160]}")
                            break
    except FileNotFoundError:
        pass
    return bool(hits), hits[:3]


def write_result(pkg, harness, **kw):
    path = f"{RESULTS}/{pkg}__{harness}.json"
    old = {}
    if os.path.exists(path):
        try:
            old = read_json(path)
        except Exception:
            old = {}
    old.update(kw)
    old.update(package=pkg, harness=harness)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(old, handle, ensure_ascii=False, indent=1)
    return old


def explicit_prefix(pkg):
    n = ALIAS.get(pkg, pkg)
    return f"Use the `{n}` skill for this task: load its SKILL.md first and follow it.\n\n"


def rate_limited(err_text, events_path):
    # A codex 429 shows up either on stderr or as an error event; content the
    # agent merely wrote or read is never matched.
    if RATE_LIMIT.search(err_text or ""):
        return True
    try:
        for line in read_lines(events_path):
            try:
                e = json.loads(line)
            except Exception:
                continue
            if not isinstance(e, dict):
                continue
            if e.get("type") not in ("error", "turn.failed") and "error" not in e:
                continue
            if RATE_LIMIT.search(json.dumps(e, ensure_ascii=False)):
                return True
    except FileNotFoundError:
        pass
    return False


def run_codex(pkg, timeout=900, explicit=False):
    c = CASES[pkg]
    h = "codex-explicit" if explicit else "codex"
    w = prepare(pkg, h)
    events = f"{BASE}/runs/{pkg}/{h}/events.jsonl"
    last = f"{BASE}/runs/{pkg}/{h}/last.txt"
    err = f"{BASE}/runs/{pkg}/{h}/err.txt"
    cmd = [
        "codex",
        "exec",
        "--skip-git-repo-check",
        "--json",
        "-s",
        "workspace-write",
        "-C",
        w,
        "-o",
        last,
        "--config",
        'approval_policy="never"',
        (explicit_prefix(pkg) if explicit else "") + c["prompt"],
    ]
    attempts = 0
    while True:
        attempts += 1
        started = now()
        t0 = time.time()
        with open(events, "w") as fo, open(err, "w") as fe:
            try:
                r = subprocess.run(
                    cmd, stdout=fo, stderr=fe, timeout=timeout, stdin=subprocess.DEVNULL
                )
                rc = r.returncode
            except subprocess.TimeoutExpired:
                rc = "timeout"
        if rc != "timeout" and attempts < 3 and rate_limited(read_text(err), events):
            time.sleep(RETRY_WAIT)
            continue
        break
    ended = now()
    secs = round(time.time() - t0, 1)
    loaded, ev = codex_skill(events, pkg)
    ok, details = check_accept(pkg, h)
    verdict = "passed" if (ok and loaded) else "failed"
    return write_result(
        pkg,
        h,
        started=started,
        ended=ended,
        seconds=secs,
        exit=rc,
        attempts=attempts,
        skill_loaded=loaded,
        skill_evidence=ev,
        accept_ok=ok,
        accept_details=details,
        verdict=verdict,
    )


def run_hermes(pkg, timeout=1500, explicit=False, max_turns=None, budget=None):
    c = CASES[pkg]
    h = "hermes-explicit" if explicit else "hermes"
    w = prepare(pkg, h)
    hdir = f"{BASE}/runs/{pkg}/{h}"
    usage = f"{hdir}/usage.json"
    started = now()
    t0 = time.time()
    prompt_sent = (explicit_prefix(pkg) if explicit else "") + c["prompt"]
    if max_turns:
        # Classic chat CLI: the top-level -z path does not accept --max-turns.
        cmd = [
            "hermes",
            "chat",
            "-q",
            prompt_sent,
            "--oneshot",
            "--max-turns",
            str(max_turns),
            "--in",
            w,
            "--yolo",
        ]
        if budget:
            cmd += ["--run-budget", str(budget)]
    else:
        cmd = ["hermes", "--usage-file", usage, "--in", w, "-z", prompt_sent, "--yolo"]
    with open(f"{hdir}/out.txt", "w") as fo, open(f"{hdir}/err.txt", "w") as fe:
        try:
            r = subprocess.run(cmd, stdout=fo, stderr=fe, timeout=timeout, stdin=subprocess.DEVNULL)
            rc = r.returncode
        except subprocess.TimeoutExpired:
            rc = "timeout"
    ended = now()
    secs = round(time.time() - t0, 1)
    sid = None
    try:
        sid = read_json(usage).get("session_id")
    except Exception:
        pass
    if not sid:
        sid = hermes_session_for(prompt_sent, t0)
    loaded, ev = hermes_skill(sid, pkg) if sid else (False, [])
    ok, details = check_accept(pkg, h)
    verdict = "passed" if (ok and loaded) else "failed"
    return write_result(
        pkg,
        h,
        started=started,
        ended=ended,
        seconds=secs,
        exit=rc,
        session_id=sid,
        skill_loaded=loaded,
        skill_evidence=ev,
        accept_ok=ok,
        accept_details=details,
        verdict=verdict,
    )


def hermes_session_for(prompt, t0):
    # The session whose first user message is this exact prompt, started after t0; workers
    # run concurrently, so the newest session is not necessarily ours.
    db = os.path.expanduser("~/.hermes/state.db")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    for (sid,) in con.execute(
        "select id from sessions where started_at >= ? order by started_at", (t0 - 5,)
    ):
        first = con.execute(
            "select content from messages where session_id=? and role='user' order by id limit 1",
            (sid,),
        ).fetchone()
        if first and first[0] == prompt:
            return sid
    return None


def done(pkg, harness):
    p = f"{RESULTS}/{pkg}__{harness}.json"
    if not os.path.exists(p):
        return False
    r = read_json(p)
    return r.get("verdict") in ("passed", "failed") and not r.get("rerun")


def case_key(package):
    # Ledger rows carry the library name (`publisher--upstream`); cases and
    # results use the upstream name from the batch's cases.json.
    if package in CASES:
        return package
    if "--" in package and package.split("--", 1)[1] in CASES:
        return package.split("--", 1)[1]
    for k in CASES:
        if ALIAS.get(k, k) == package or DIRS.get(k, k) == package:
            return k
    return None


def rows_for(harness):
    ledger = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "evals", "evidence.json"
    )
    d = read_json(ledger)
    seen, out = set(), []
    for r in d["rows"]:
        if r.get("layer") == "L2" and r["harness"] == harness:
            k = case_key(r["package"])
            if k and k not in seen:
                seen.add(k)
                out.append(k)
    return sorted(out)


def rejudge(pkg, h):
    path = f"{RESULTS}/{pkg}__{h}.json"
    r = read_json(path)
    ok, details = check_accept(pkg, h)
    verdict = "passed" if (ok and r.get("skill_loaded")) else "failed"
    return write_result(
        pkg, h, accept_ok=ok, accept_details=details, verdict=verdict, rejudged=now()
    )


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "rejudge":
        r = rejudge(sys.argv[2], sys.argv[3])
        print(sys.argv[2], sys.argv[3], r["verdict"], r["accept_details"])
        sys.exit(0)
    if cmd in ("codex-explicit", "hermes-explicit"):
        fn = run_codex if cmd.startswith("codex") else run_hermes
        r = fn(sys.argv[2], explicit=True)
        print(sys.argv[2], cmd, r["verdict"], "skill", r["skill_loaded"], r["accept_details"])
        sys.exit(0)
    if cmd == "codex":
        pkg = sys.argv[2]
        r = run_codex(pkg, int(sys.argv[3]) if len(sys.argv) > 3 else 900)
        print(pkg, "codex", r["verdict"], "skill", r["skill_loaded"], r["accept_details"])
    elif cmd == "hermes":
        pkg = sys.argv[2]
        r = run_hermes(pkg, int(sys.argv[3]) if len(sys.argv) > 3 else 1500)
        print(pkg, "hermes", r["verdict"], "skill", r["skill_loaded"], r["accept_details"])
    elif cmd == "hermes-turns":
        pkg, timeout, turns = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        budget = int(sys.argv[5]) if len(sys.argv) > 5 else None
        r = run_hermes(pkg, timeout, max_turns=turns, budget=budget)
        print(pkg, "hermes", r["verdict"], "skill", r["skill_loaded"], r["accept_details"])
    elif cmd in ("codex-loop", "hermes-loop"):
        harness = cmd.split("-")[0]
        fn = run_codex if harness == "codex" else run_hermes
        todo = [p for p in rows_for(harness) if not done(p, harness)]
        print(f"{harness}: {len(todo)} to run", flush=True)
        for p in todo:
            r = fn(p)
            print(
                f"[{now()}] {p} {harness}: {r['verdict']} skill={r['skill_loaded']} "
                f"ok={r['accept_ok']} {r['seconds']}s",
                flush=True,
            )
    elif cmd == "prepare":
        prepare(sys.argv[2], sys.argv[3])
        print(workdir(sys.argv[2], sys.argv[3]))
    elif cmd in ("judge-claude", "judge-claude-explicit"):
        pkg, transcript = sys.argv[2], sys.argv[3]
        loaded, ev = claude_skill(transcript, pkg)
        ok, details = check_accept(pkg, "claude_code")
        verdict = "passed" if (ok and loaded) else "failed"
        h = "claude_code" if cmd == "judge-claude" else "claude_code-explicit"
        r = write_result(
            pkg,
            h,
            started=sys.argv[4] if len(sys.argv) > 4 else None,
            ended=now(),
            skill_loaded=loaded,
            skill_evidence=ev,
            accept_ok=ok,
            accept_details=details,
            verdict=verdict,
            transcript=transcript,
        )
        print(pkg, "claude_code", verdict, "skill", loaded, details, ev[:1])
    elif cmd == "accept":
        ok, details = check_accept(sys.argv[2], sys.argv[3])
        print(ok, details)
    elif cmd == "summary":
        res = {}
        for f in glob.glob(f"{RESULTS}/*.json"):
            r = read_json(f)
            res[(r["package"], r["harness"])] = r
        print("results", len(res))
        for h in ("claude_code", "codex", "hermes"):
            vs = [r["verdict"] for (p, hh), r in res.items() if hh == h]
            print(h, len(vs), {v: vs.count(v) for v in set(vs)})
