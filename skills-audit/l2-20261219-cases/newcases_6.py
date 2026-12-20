CASES = [
{
 "package": "obsidian-markdown",
 "prompt": "Create an Obsidian note meeting-notes.md for a design review in this vault: it should use Obsidian syntax — frontmatter with tags, a callout for the decision, a wikilink to [[Project Alpha]] and an embed of [[diagram.png]].",
 "files": {"Project Alpha.md": "---\ntags: [project]\n---\n# Project Alpha\n"},
 "accept": {"files": [{"file": "meeting-notes.md", "min_bytes": 150, "contains": ["^---", ">\\s*\\[!", "\\[\\[Project Alpha\\]\\]", "!\\[\\[diagram\\.png\\]\\]"]}]},
 "note": "Note uses frontmatter, a callout, a wikilink and an embed."
},
{
 "package": "openhue",
 "prompt": "Using openhue, list my Hue lights read-only and write the result, or the exact error (for example bridge not configured), to out.md. Do not change any light.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 30, "contains": ["(?i)light|hue|bridge|error|config|no "]} ]},
 "note": "Read-only openhue light listing, or the exact bridge/config error."
},
{
 "package": "openmontage",
 "prompt": "Check the installed OpenMontage toolkit: which video pipelines and providers are available? Use the toolkit's upstream capability query, read-only. Write the result, or the exact error, to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 100, "contains": ["(?i)pipeline|provider", "(?i)openmontage|available|error|none"]}]},
 "note": "Runs the OpenMontage registry capability query read-only."
},
{
 "package": "pdf",
 "prompt": "Create a one-page PDF invoice report.pdf in this directory titled 'Invoice 1042' for Acme Ltd with two line items (Design 1200, Hosting 300) and the total 1500. Then extract the text of report.pdf to extracted.txt and write what you did to out.md.",
 "files": {},
 "accept": {"files": [
   {"file": "report.pdf", "min_bytes": 800, "magic": "pdf"},
   {"file": "extracted.txt", "min_bytes": 40, "contains": ["Invoice 1042|Acme", "1500"]},
   {"file": "out.md", "min_bytes": 60, "contains": ["(?i)pdf|invoice"]}]},
 "note": "Generates a PDF with reportlab, then extracts its text."
},
{
 "package": "performance-optimization",
 "prompt": "Profile and optimize src/report.py in this directory: it is slow on large inputs. Measure first, fix the bottleneck, and write the before and after timings and what you changed to out.md.",
 "files": {"src/report.py": "def summarize(rows):\n    out = []\n    for r in rows:\n        if r['customer'] in [c['name'] for c in CUSTOMERS]:\n            out.append(r)\n    return out\n\nCUSTOMERS = [{'name': f'cust{i}'} for i in range(20000)]\n\nif __name__ == '__main__':\n    import time\n    rows = [{'customer': f'cust{i % 25000}', 'amount': i} for i in range(20000)]\n    t = time.time(); res = summarize(rows); print(len(res), round(time.time() - t, 2))\n"},
 "accept": {"files": [
   {"file": "out.md", "min_bytes": 150, "contains": ["(?i)ms|seconds|\\d+\\.\\d+|before|after", "(?i)optimi|faster|set|dict|changed|bottleneck"]}]},
 "note": "Measures the O(n*m) membership test, replaces it with a set/dict and reports timings."
},
{
 "package": "planning-and-task-breakdown",
 "prompt": "Break this feature into small, verifiable tasks with acceptance criteria: add team invitations to our SaaS app (email invite, accept link, roles). Save the plan to tasks/plan.md.",
 "files": {},
 "accept": {"files": [{"file": "tasks/plan.md", "min_bytes": 300, "contains": ["(?i)acceptance", "(?i)invit", "(?i)task|step|\\d[.)]"]}]},
 "note": "Plan file with small tasks and acceptance criteria for invitations."
},
{
 "package": "pptx-generator",
 "prompt": "Create a PowerPoint deck review.pptx with three slides: a title slide 'Q4 Review', a slide with three bullet points about the quarter, and a closing slide. Save it in this directory.",
 "files": {},
 "accept": {"zip": "review.pptx", "entries": ["ppt/slides/slide1.xml", "ppt/slides/slide2.xml", "ppt/slides/slide3.xml"], "xml_contains": ["ppt/slides/slide1.xml:Q4 Review"], "min_bytes": 5000},
 "note": "A valid .pptx with three slides and the Q4 Review title."
},
{
 "package": "python-debugpy",
 "prompt": "Why does the second call in script.py print [2, 4] instead of [4]? Debug it with the Python debugger to find the cause, fix script.py, and write what the debugger showed and the fix to out.md.",
 "files": {"script.py": "def add_item(items, item, target=[]):\n    target.append(item)\n    return target\n\nprint(add_item([1], 2))\nprint(add_item([3], 4))\n"},
 "accept": {"files": [
   {"file": "script.py", "min_bytes": 80, "contains": ["target\\s*=\\s*None|target\\s*=\\s*\\(\\)"], "not_contains": ["target=\\[\\]"]},
   {"file": "out.md", "min_bytes": 100, "contains": ["(?i)default|mutable|shared|same list"]}]},
 "note": "Finds the mutable default argument, fixes it and reports the debugger finding."
},
{
 "package": "quant-experiment-admission",
 "prompt": "A colleague reports a backtest: a momentum strategy on US large caps returned 18% annualized over 2015-2024 with Sharpe 1.9; 40 parameter combinations were tested and the best was picked; there is no untouched holdout; transaction costs were 0.02% per trade. They want to run it live with real money. What is this experiment allowed to establish, and which gaps remain? Use the admission framework and write the verdict label and the gaps to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 300, "contains": ["(?i)retrospective|backtest", "(?i)multiple test|trials|40|overfit|selection", "(?i)holdout|untouched|out-of-sample", "(?i)not |cannot|insufficient|gap"]}]},
 "note": "Labels it retrospective at most and names multiple testing, missing holdout and cost gaps."
},
{
 "package": "remotion-best-practices",
 "prompt": "I want to make a new 5-second title-card video with Remotion. Which core concepts and commands do I need (Composition, registerRoot, durations, the render command), and what are the best practices for markup, assets and animations? Write the answer with a minimal snippet to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 250, "contains": ["Composition", "(?i)useCurrentFrame|interpolate", "(?i)render|remotion"]}]},
 "note": "Explains Remotion Composition, frame-driven animation and the render command with a snippet."
},
{
 "package": "remotion-to-hyperframes",
 "prompt": "Bring the Remotion composition in src/Title.tsx into HyperFrames in this directory, keeping it editable, and write which import level you used and the files created to out.md.",
 "files": {"package.json": "{\"name\":\"promo\",\"dependencies\":{\"remotion\":\"4.0.0\",\"react\":\"18.3.1\"}}", "src/Title.tsx": "import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';\n\nexport const Title = () => {\n  const frame = useCurrentFrame();\n  const opacity = interpolate(frame, [0, 30], [0, 1]);\n  return <AbsoluteFill style={{ opacity, background: '#111', color: '#fff', justifyContent: 'center', alignItems: 'center', fontSize: 80 }}>Q4 Review</AbsoluteFill>;\n};\n", "src/Root.tsx": "import { Composition } from 'remotion';\nimport { Title } from './Title';\nexport const Root = () => <Composition id=\"Title\" component={Title} durationInFrames={150} fps={30} width={1920} height={1080} />;\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 80, "contains": ["(?i)hyperframes|native|hosted|level"]},
            {"file": "out.md", "min_bytes": 80, "contains": ["(?i)index\\.html|composition|file"]}]},
 "note": "Reports the HyperFrames import level and the created files."
},
{
 "package": "repo-cartographer",
 "prompt": "Map the checkout flow in this repository from the HTTP route to the database and back. Write a handoff with the entry point, flow, dependencies and explicit uncertainties to out.md, and save the code map cache under .code-map/.",
 "files": {"app/routes.py": "from app.services import checkout\n\ndef post_checkout(request):\n    return checkout(request.json['cart_id'], request.json['user_id'])\n", "app/services.py": "from app.db import save_order, get_cart\n\ndef checkout(cart_id, user_id):\n    cart = get_cart(cart_id)\n    order = {'user_id': user_id, 'items': cart['items'], 'total': cart['total']}\n    return save_order(order)\n", "app/db.py": "ORDERS = {}\n\ndef get_cart(cart_id):\n    return {'items': [cart_id], 'total': 100}\n\ndef save_order(order):\n    ORDERS[1] = order\n    return {'id': 1, **order}\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)post_checkout|entry", "(?i)checkout|save_order|route", "(?i)confirm|infer|unknown|uncertain"]}],
            "any_dir_files": [".code-map/**"]},
 "note": "Handoff traces route -> service -> db with uncertainties and writes the .code-map cache."
},
]
