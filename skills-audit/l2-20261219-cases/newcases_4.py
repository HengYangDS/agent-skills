CASES = [
{
 "package": "himalaya",
 "prompt": "Using himalaya, list the configured email accounts and folders read-only and write the result, or the exact error, to out.md. Do not send, move or change any mail.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 30, "contains": ["(?i)himalaya|account|folder|config|error|no "]} ]},
 "note": "Read-only himalaya account/folder listing, or the exact missing-config error."
},
{
 "package": "hf-cli",
 "prompt": "Using the hf CLI, show the files and sizes in the public dataset stanfordnlp/imdb without downloading it, and write the command you used and the result, or the exact error, to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 100, "contains": ["(?i)stanfordnlp/imdb|imdb", "(?i)dataset|files|size|error"]}]},
 "note": "Read-only hf datasets info listing for stanfordnlp/imdb."
},
{
 "package": "humanizer",
 "prompt": "Rewrite the text in draft.md so it sounds like a person wrote it, keeping every fact and figure. Save the rewritten text to out.md.",
 "files": {"draft.md": "In today's fast-paced world of software delivery, it's not just about shipping code—it's about embracing a holistic, transformative approach to reliability. Our team delved into the intricate tapestry of incident response, and what we discovered was nothing short of groundbreaking: a staggering 47% of rollbacks happened on days when the on-call engineer had fewer than 4 hours of uninterrupted sleep. This pivotal insight underscores the paramount importance of rest. In conclusion, prioritizing sleep isn't merely a perk—it's a game-changer.\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 120, "contains": ["\\b47\\s*%", "(?i)rollback|revert", "(?i)on-call|on call", "(?i)sleep"],
             "not_contains": ["(?i)fast-paced world", "(?i)intricate tapestry", "(?i)delved", "(?i)game-changer"]}]},
 "note": "Removes the AI tells while keeping 47%, rollbacks and the on-call sleep finding."
},
{
 "package": "humanizer-zh",
 "prompt": "请把 draft.md 里的这段中文改得自然一些，保留全部事实和限定，不要增加也不要删除信息；只改表达，把改写稿写到 out.md。",
 "files": {"draft.md": "在当今数字化转型的浪潮下，我们团队始终致力于打造端到端的客户服务体系，全方位赋能一线客服。值得一提的是，本次流程升级预计将在 12 月底上线，有望将首次响应时间缩短至 3 个工作日以内。可以说，这不仅仅是一次流程优化，更是我们迈向卓越服务的重要里程碑。\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 60, "contains": ["12\\s*月|12\\s*月底", "3\\s*个?工作日|三天|3\\s*天", "(?i)客服|响应"],
             "not_contains": ["(?i)数字化转型的浪潮", "(?i)赋能", "(?i)里程碑", "(?i)不仅仅是"]}]},
 "note": "Keeps the 12月底 launch and 3个工作日 response time, removes the template phrases."
},
{
 "package": "hyperframes",
 "prompt": "Create a new HyperFrames video project in this directory for a 6-second title card reading 'Q4 Review', then run the HyperFrames CLI check on it. Write what you created and the check result to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 80, "contains": ["(?i)hyperframes|composition|scene", "(?i)check|lint|pass|fail|error"]}],
            "glob": "**/index.html", "min_bytes": 500, "contains": ["(?i)q4|review"]},
 "note": "Scaffolds a HyperFrames composition with the Q4 Review title and reports the check."
},
{
 "package": "hyperframes-cli",
 "prompt": "Using the HyperFrames CLI, scaffold a new composition project named q4-card in this directory, then list its compositions and run the check. Write the commands you ran and their results to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 100, "contains": ["(?i)hyperframes|q4-card", "(?i)init|check|lint|composition|error"]}],
            "any_dir_files": ["**/q4-card/**"]},
 "note": "Scaffolds q4-card with the HyperFrames CLI and reports compositions and check output."
},
{
 "package": "hyperframes-registry",
 "prompt": "Find a HyperFrames registry block or component for an animated counter or a glitch title, install one into a new project in this directory, and report the catalog query, the item chosen and the files written to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 120, "contains": ["(?i)catalog|add", "(?i)installed|wrote|written|files|mount"]}]},
 "note": "Searches the registry catalog, installs an item and lists the written files."
},
{
 "package": "i-have-adhd",
 "prompt": "I need to migrate our CI from GitHub Actions to Buildkite but I'm overwhelmed and don't know where to start. Write me a step-by-step plan in out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)next|first|start", "(?i)\\d[.)]|step \\d|^\\s*\\d", "(?i)min|hour|minute"]}]},
 "note": "Plan leads with the next action, numbers the steps and gives time estimates."
},
{
 "package": "improve-animations",
 "prompt": "Audit the animations in this codebase and write a prioritized fix plan with precise values to out.md. Do not change any code.",
 "files": {"src/dropdown.css": ".menu { opacity: 0; transform: translateY(-8px); transition: opacity 200ms ease-in, transform 200ms ease-in; }\n.menu.open { opacity: 1; transform: translateY(0); }\n", "src/toast.css": "@keyframes toast-in { from { transform: scale(0); opacity: 0; } to { transform: scale(1); opacity: 1; } }\n.toast { animation: toast-in 300ms ease-in forwards; }\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 250, "contains": ["(?i)ease-in", "(?i)dropdown|menu|toast", "(?i)ms|duration|transform|scale|cubic-bezier"]}]},
 "note": "Finds the ease-in on entrances and scale(0) keyframes with precise replacement values."
},
{
 "package": "improve-codebase-architecture",
 "prompt": "Look at this codebase for opportunities to make modules deeper and more testable, and present the top opportunities as a visual HTML report in this directory.",
 "files": {"src/http.py": "import requests\n\ndef get_user(uid):\n    r = requests.get(f'https://api.example.com/users/{uid}')\n    return r.json()\n", "src/handlers.py": "from src.http import get_user\n\ndef profile_page(uid):\n    u = get_user(uid)\n    return f\"<h1>{u['name']}</h1><p>{u.get('bio','')}</p>\"\n"},
 "accept": {"glob": "**/*.html", "min_bytes": 2000, "contains": ["(?i)module|interface|depth|seam"]},
 "note": "HTML report naming deepening opportunities with the shared vocabulary."
},
{
 "package": "jupyter-notebook",
 "prompt": "Create a Jupyter notebook analysis.ipynb in this directory that loads sales.csv, computes total revenue by region, and shows a bar chart of the result. Save it as analysis.ipynb.",
 "files": {"sales.csv": "region,amount\nnorth,120\nsouth,80\nnorth,30\neast,50\nsouth,45\n"},
 "accept": {"files": [{"file": "analysis.ipynb", "min_bytes": 800, "contains": ["\"nbformat\"", "\"cell_type\"", "(?i)revenue|amount|groupby|sum"]}]},
 "note": "Valid notebook JSON with code and markdown cells computing revenue by region and a bar chart."
},
{
 "package": "literature-search-arxiv",
 "prompt": "Search arXiv for recent papers on retrieval-augmented generation evaluation from 2024 or later and list the top 3 with title, authors, date and arXiv URL. Write them to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)arxiv", "\\d{4}\\.\\d{4,5}", "(?i)http|arxiv\\.org/abs"]}]},
 "note": "Lists three real arXiv papers with IDs and URLs from the skill's search script."
},
]
