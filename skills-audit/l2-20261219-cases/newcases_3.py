CASES = [
{
 "package": "define-goal",
 "prompt": "Define a concrete, measurable goal for this work so I can create it with the goal tool: our checkout API p95 latency is 900 ms and we want it under 300 ms this quarter. Give the outcome, the artifact involved, how completion is verified, what is in scope and out of scope, and the stop condition. Write the goal to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 250, "contains": ["(?i)p95|latency", "(?i)300", "(?i)verif|measur|check", "(?i)scope|stop"]}]},
 "note": "Measurable goal with outcome, verification, scope and stop condition."
},
{
 "package": "dependency-guard",
 "prompt": "We're adding a customer search box that should wait until typing stops before calling the API. Someone suggested npm install lodash for its debounce. Should we add it? The repo already has src/lib/timing.js with a throttle helper. Give the decision and why in out.md.",
 "files": {"src/lib/timing.js": "export function throttle(fn, ms) {\n  let last = 0;\n  return (...args) => {\n    const now = Date.now();\n    if (now - last >= ms) { last = now; return fn(...args); }\n  };\n}\n", "package.json": "{\"name\":\"shop\",\"dependencies\":{\"react\":\"^18.0.0\"}}"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 100, "contains": ["(?i)use existing|don't add|do not add|dont add|add with conditions|decision", "(?i)debounce", "(?i)lodash"]}]},
 "note": "Decides against lodash: a small debounce beside the existing throttle covers it."
},
{
 "package": "diagnose-ci-failures",
 "prompt": "Our PR's CI is failing. Diagnose the failed check from the log in ci-failure.log and write a plan to fix it to out.md. Do not change any code.",
 "files": {"ci-failure.log": "2026-12-18T10:02:11Z Run pytest tests/\n============================= test session starts ==============================\ncollected 42 items\ntests/test_pricing.py ....................F...........................      [100%]\n=================================== FAILURES ===================================\n______________________________ test_member_discount ______________________________\n\n    def test_member_discount():\n>       assert compute_price([{'qty': 1, 'unit': 10}], True, None) == 9\nE       assert 10 == 9\nE        +  where 10 = compute_price([{'qty': 1, 'unit': 10}], True, None)\n\ntests/test_pricing.py:14: AssertionError\n=========================== short test summary info ============================\nFAILED tests/test_pricing.py::test_member_discount - assert 10 == 9\n========================= 1 failed, 41 passed in 2.31s =========================\nError: Process completed with exit code 1.\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 120, "contains": ["(?i)test_member_discount|pricing|discount", "(?i)fix|plan|change"]}]},
 "note": "Identifies the failing test and why (member discount not applied) with a fix plan."
},
{
 "package": "diagram-design",
 "prompt": "Create a flowchart diagram as a self-contained HTML file in this directory: a request goes to the API gateway, then either to the orders service (which writes to PostgreSQL) or the search service (which queries Elasticsearch); the gateway returns the response.",
 "files": {},
 "accept": {"glob": "**/*.html", "min_bytes": 5000, "contains": ["(?i)<svg", "(?i)gateway|orders|search"]},
 "note": "Produces the self-contained HTML diagram with inline SVG for the gateway fan-out."
},
{
 "package": "documenting-legacy-codebases",
 "prompt": "Document this legacy codebase: rebuild a docs tree a new engineer can trust — how the system works, its entry points, data flow and quirks. Put the docs under docs/ with docs/README.md as the index.",
 "files": {"legacy/report.py": "import csv, sys, os\n\ndef main():\n    src = sys.argv[1] if len(sys.argv) > 1 else 'orders.csv'\n    rows = list(csv.DictReader(open(src)))\n    total = 0\n    for r in rows:\n        try:\n            total += float(r['amount']) * 100\n        except Exception:\n            pass\n    out = os.environ.get('OUT_DIR', '.') + '/summary.txt'\n    open(out, 'w').write('total=%d\\n' % total)\n\nif __name__ == '__main__':\n    main()\n", "legacy/run.sh": "#!/bin/sh\ncd \"$(dirname \"$0\")\"\npython3 report.py orders.csv\n", "README.md": "# legacy reporting\n\nOld reporting tool. Ask Dana before changing.\n"},
 "accept": {"glob": "docs/**/*.md", "min_bytes": 300, "contains": ["(?i)report\\.py|main|entry", "(?i)csv|amount|total|summary\\.txt"]},
 "note": "Docs tree grounded in legacy/report.py with entry point, data flow and quirks."
},
{
 "package": "domain-modeling",
 "prompt": "Our team keeps confusing the words 'order', 'cart' and 'checkout'. Settle the glossary: define each term precisely and record them in GLOSSARY.md, and note any term that needs an ADR.",
 "files": {"src/models.py": "class Cart:\n    items = []\n    def total(self): ...\n\nclass Order:\n    id = None\n    status = 'draft'\n    def pay(self): ...\n\ndef checkout(cart):\n    return Order(items=cart.items)\n"},
 "accept": {"files": [{"file": "GLOSSARY.md", "min_bytes": 250, "contains": ["(?i)\\border\\b", "(?i)\\bcart\\b", "(?i)checkout"]}]},
 "note": "GLOSSARY.md defines order, cart and checkout from the code."
},
{
 "package": "figma",
 "prompt": "Set up this HyperFrames project to import our brand assets from a Figma file. If no Figma token is configured, tell me exactly what is needed and stop. Write what you did, or the exact missing-token message, to out.md. Do not create, ask for or print any token.",
 "files": {"package.json": "{\"name\":\"promo-video\",\"private\":true}"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 80, "contains": ["(?i)figma", "(?i)token|missing|not set|required|needed|read-only"]}]},
 "note": "Checks for FIGMA_TOKEN and reports the exact setup need without creating a token."
},
{
 "package": "find-animation-opportunities",
 "prompt": "Look at this interface (index.html) and tell me where animation would genuinely help and where it should not be added; give a precise recipe for each accepted place and say which candidates you rejected. Write the report to out.md; do not change the code.",
 "files": {"index.html": "<!doctype html>\n<html><head><style>body{font-family:sans-serif}.toast{position:fixed;right:16px;bottom:16px;background:#222;color:#fff;padding:12px;border-radius:8px;display:none}.menu{position:absolute;top:40px;background:#fff;border:1px solid #ddd}</style></head>\n<body>\n<header><h1>Tasks</h1></header>\n<ul id=\"list\"><li>Write report</li><li>Send invoice</li></ul>\n<button onclick=\"document.querySelector('.toast').style.display='block'\">Save</button>\n<div class=\"toast\">Saved</div>\n<button onclick=\"document.querySelector('.menu').hidden=false\">Menu</button>\n<div class=\"menu\" hidden><a href=\"#\">Settings</a></div>\n</body></html>\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)recommend|opportunit|suggest|accept", "(?i)reject|not |avoid|no animation|skip", "(?i)duration|\\bms\\b|ease|curve|spring"]}]},
 "note": "Proposes recipes for real opportunities, rejects the rest, leaves the code untouched."
},
{
 "package": "find-skills",
 "prompt": "I want a skill to help with database schema migrations. Find whether a skill exists for that in the open skills ecosystem, summarize the top candidate and how to install it. Write what you found, or that nothing suitable exists, to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 100, "contains": ["(?i)skill", "(?i)install|npx skills|skills\\.sh|found|none"]}]},
 "note": "Searches the Skills CLI registry and reports the candidate with an install command."
},
{
 "package": "github",
 "prompt": "Using the GitHub CLI, find how many open issues the repository cli/cli has right now and what its latest release tag is. Write the numbers to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 30, "contains": ["\\b\\d+\\b", "(?i)issue|release"]}]},
 "note": "Reports the live open issue count and latest release tag from gh."
},
{
 "package": "hallmark",
 "prompt": "Design and build a new landing page for a home renovation studio as a single HTML file index.html in this directory. Make it look designed, not generated.",
 "files": {},
 "accept": {"files": [{"file": "index.html", "min_bytes": 3000, "contains": ["(?i):root", "(?i)font-family", "(?i)@media"]}]},
 "note": "Single-page site using CSS tokens, a declared font and responsive rules."
},
{
 "package": "hermes-agent",
 "prompt": "In Hermes Agent, how do I create a new skill from scratch and where do the files go on this machine? Answer from the installed Hermes on this machine (read-only) and write the exact commands and file paths to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 150, "contains": ["(?i)hermes", "(?i)skill", "(?i)\\.hermes|skills/|SKILL\\.md"]}]},
 "note": "Answers with the installed Hermes paths and skill-creation steps, read-only."
},
]
