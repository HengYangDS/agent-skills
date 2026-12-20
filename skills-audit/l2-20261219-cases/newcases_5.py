CASES = [
{
 "package": "manage-skills",
 "prompt": "Read-only: what skills are deployed to claude_code right now, and how many skills are deployed to each agent? Use the skills manager CLI and write the answer (a few examples and the counts per agent) to out.md. Change nothing.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 100, "contains": ["(?i)claude_code|codex|hermes", "\\b\\d+\\b", "(?i)deploy|skill"]}]},
 "note": "Read-only skills-manager-cli report of deployed skills and per-agent counts."
},
{
 "package": "marketplace-inventory-router",
 "prompt": "Read-only: inventory the plugin marketplaces and installed plugins in this Codex environment you are running in, using the Codex plugin CLI, and write the inventory to out.md. Do not enable or edit anything.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 60, "contains": ["(?i)marketplace|plugin", "(?i)list|installed|none|error|codex"]}]},
 "note": "Read-only Codex plugin marketplace inventory."
},
{
 "package": "mcporter",
 "prompt": "Read-only: list the MCP servers configured for mcporter and their tools, and write the result, or the exact error, to out.md. Do not add servers or call any tool that changes state.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 50, "contains": ["(?i)mcp|server|tool", "(?i)list|none|error|no "]} ]},
 "note": "Read-only mcporter list of configured MCP servers and tools."
},
{
 "package": "media-use",
 "prompt": "For a calm product-launch video, find a reusable background music asset with the HyperFrames media-use resolver (read-only resolve/candidates only: do not generate, download or pay for media). Write what resolved, or the exact error, to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 60, "contains": ["(?i)bgm|music", "(?i)resolved|candidate|error|none|catalog"]}]},
 "note": "Read-only media-use resolve for background music, or the exact error."
},
{
 "package": "migrate-to-codex",
 "prompt": "Migrate this project's Claude Code instruction files into Codex project files in this repository only: create AGENTS.md from CLAUDE.md and migrate any project-level Claude config here. Do not modify global ~/.codex or ~/.claude files. Write a short report of what changed to out.md.",
 "files": {"CLAUDE.md": "# Project rules\n\n- Run `npm test` before every commit.\n- Use tabs, not spaces, in TypeScript files.\n- Never edit files under `generated/` by hand.\n", ".claude/settings.json": "{\"permissions\":{\"allow\":[\"Bash(npm test)\"]}}"},
 "accept": {"files": [
   {"file": "AGENTS.md", "min_bytes": 80, "contains": ["npm test", "(?i)generated"]},
   {"file": "out.md", "min_bytes": 40, "contains": ["(?i)migrat|AGENTS|changed"]}]},
 "note": "Project-level migration writes AGENTS.md carrying the CLAUDE.md rules and reports the change."
},
{
 "package": "node-inspect-debugger",
 "prompt": "This Node script should print the total 6 but prints something else. Debug it with the inspector to find the cause, fix the bug in bug.js, and write what the debugger showed and the fix to out.md.",
 "files": {"bug.js": "const items = [1, 2, 3];\n\nfunction total(xs) {\n  let s = 0;\n  for (let i = 0; i <= xs.length; i++) {\n    s += xs[i];\n  }\n  return s;\n}\n\nconsole.log(total(items));\n"},
 "accept": {"files": [
   {"file": "bug.js", "min_bytes": 60, "contains": ["i\\s*<\\s*xs\\.length|i\\s*<=\\s*xs\\.length\\s*-\\s*1|i\\s*<\\s*items\\.length"]},
   {"file": "out.md", "min_bytes": 80, "contains": ["(?i)undefined|length|out of bounds|range|NaN"]}]},
 "note": "Finds the off-by-one (i <= length reads undefined), fixes it and reports the inspector finding."
},
{
 "package": "notion-knowledge-capture",
 "prompt": "Draft the Notion page content that captures the decisions from this thread: we decided to use Postgres for the write model and an event log for reads; open question: how long to keep events (30 vs 90 days). Save the drafted page content to out.md only; do not create or change any Notion page.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 150, "contains": ["(?i)postgres", "(?i)event", "(?i)30|90|retention|open question"]}]},
 "note": "Drafts a faithful capture page with the decisions and the open retention question; no Notion write."
},
{
 "package": "notion-meeting-prep",
 "prompt": "Draft the agenda and pre-read for tomorrow's quarterly planning meeting: attendees are product, engineering and finance; goal is to agree the Q1 roadmap; known status: checkout v2 is delayed by 2 weeks and there is a hiring freeze. Save the materials to out.md only; do not create any Notion page.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)agenda", "(?i)checkout|delay", "(?i)Q1|roadmap"]}]},
 "note": "Agenda and pre-read built from the supplied facts, without inventing meeting details."
},
{
 "package": "notion-research-documentation",
 "prompt": "Write a short research brief answering which notification channel we should use for password resets, using only the sources in sources.md, with a citation to each source used. Save the brief to out.md only; do not create any Notion page.",
 "files": {"sources.md": "Source A (support ticket analysis, March): password reset emails reached 82% of users within 5 minutes; SMS reached 64% and cost $0.04 each. Source B (security review, January): SMS one-time codes are vulnerable to SIM swapping; email reset links expire after 15 minutes.\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)email|sms", "(?i)source a|source b|sources\\.md|\\[1\\]|\\[A\\]"]}]},
 "note": "Brief weighs the two sources and cites them."
},
{
 "package": "notion-spec-to-implementation",
 "prompt": "Turn the spec in spec.md into an implementation plan with tasks, dependencies and acceptance criteria, written to out.md. Do not create any Notion page or change any code.",
 "files": {"spec.md": "# Export feature\n\nUsers can export their account data as a CSV file.\n\n- The export must include tasks, notes and tags.\n- Exports over 100 MB must be delivered by email link.\n- Must not be implemented: PDF export.\n- Acceptance: a user can request an export and download the CSV within 5 minutes.\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)acceptance", "(?i)csv", "(?i)task|step|milestone"]}]},
 "note": "Plan preserves the acceptance criteria, the 100 MB email-link rule and the PDF out-of-scope item."
},
{
 "package": "obsidian-bases",
 "prompt": "Create an Obsidian Bases file tasks.base at the vault root (this directory is the vault) that shows notes tagged #task in a table sorted by due date, with a formula for days until due.",
 "files": {"Task A.md": "---\ntags: [task]\ndue: 2026-12-25\nstatus: open\n---\nCall the plumber.\n", "Task B.md": "---\ntags: [task]\ndue: 2027-01-05\nstatus: done\n---\nRenew passport.\n"},
 "accept": {"files": [{"file": "tasks.base", "min_bytes": 100, "contains": ["filters", "(?i)views", "(?i)table", "(?i)formula", "(?i)sort", "(?i)due"]}]},
 "note": "Valid-looking .base YAML with a task filter, a table view sorted by due, and a days-until-due formula."
},
{
 "package": "obsidian-cli",
 "prompt": "Using the obsidian CLI, list the notes in my vault read-only and write the first few names to out.md. If Obsidian is not running or the CLI cannot reach it, write the exact error and how to fix it to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 30, "contains": ["(?i)obsidian|vault|note", "(?i)error|running|open|list|\\.md"]}]},
 "note": "Read-only obsidian note listing, or the exact unavailable/running error."
},
]
