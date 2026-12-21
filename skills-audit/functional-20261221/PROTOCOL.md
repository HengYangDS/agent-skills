# Functional test protocol (2026-12-21)

Goal: for each assigned skill, exercise its core function once and record a verdict.

Inputs: /tmp/functest-1221/batches.json (find your batch by id), /tmp/functest-1221/library.json (name, description, tags, deployed_to).

Per skill:
1. Read <dir>/SKILL.md fully (and referenced files only as needed).
2. Pick the smallest representative task that exercises the skill's main function, on synthetic input you create in /tmp/functest-1221/work/<skill>/ (fresh dir; inputs and outputs inside it; run with cwd = that dir).
   - Script/CLI skills: run the skill's own script or the documented CLI command on the fixture; check the output (file exists, valid format/magic, expected keys/lines).
   - Guidance skills: apply the skill's procedure to a tiny synthetic input (a 20-line sample, a one-line request) and write the deliverable it prescribes; check the deliverable against the skill's own stated requirements (sections, fields, file type, limits).
   - Service/account skills: use only read-only local checks (e.g. `<cli> --help`, `auth status` without printing secrets). If the function needs an account, paid plan, credential, GUI app, GPU, live network write, or host service you must not touch, mark `blocked` and name the exact missing prerequisite.
3. Verdicts: `pass` (function demonstrated, output checked), `fail` (prerequisite present, but the documented procedure errored or the output is missing/wrong — quote the error), `blocked` (missing external prerequisite; say which).
4. Write /tmp/functest-1221/results/<skill>.json:
   {"skill":..., "batch":..., "tag":..., "verdict":"pass|fail|blocked", "method":"script|cli|agent|read-only", "what_tested":"...", "evidence":"...", "reason":"...", "duration_s":N}
   evidence names the output path(s) and the check result.
5. Return a compact list: `skill — verdict — one-line reason`. Nothing else.

Hard rules:
- Write only under /tmp/functest-1221/work/<skill>/ and /tmp/functest-1221/results/<skill>.json. Never modify the skill library (~/Library/Application Support/skills-manager), ~/.claude, ~/.codex, ~/.hermes, ~/.skills-manager, any config, DB or scheduled task.
- Never run commands that write to the real HOME: for tools that write to HOME, set HOME=/tmp/functest-1221/work/<skill>/home (and any tool-specific home variable) for that command.
- No network writes, no posting/sending/uploading/email/DM, no purchases, no installs/upgrades into the real system, no login flows, no reading credential files or printing secrets. Public read-only HTTP GET is allowed only when the skill's function is fetching public data.
- No GUI control of the real desktop; no daemon start/stop; no killing processes.
- Do not use the Workflow tool. Do not spawn subagents.
- Timebox: aim at <= 3 minutes per skill; skip heavy renders/builds (use the skill's own check/help path or a tiny render <= 10 s).
- If a skill would act on real user data (Notes, Reminders, mail, GitHub issues, X, Obsidian vault, Hindsight memory, model server), only read-only status/list checks, or mark blocked.
- Do not invoke the Skill tool; read SKILL.md from the library path to load the procedure.
