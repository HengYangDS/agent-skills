CASES = [
{
 "package": "blogwatcher",
 "prompt": "Check what blogs blogwatcher is tracking right now, read-only, and list them with any stored articles. Write the result, or the exact error, to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 40, "contains": ["(?i)blog|tracked|article|no |none|error"]}]},
 "note": "Read-only blogwatcher blogs/articles listing."
},
{
 "package": "ce-handoff",
 "prompt": "Write a handoff for another agent that takes over this work: we're building an inventory dashboard. Done: the API endpoint returns stock levels. Next: add the low-stock alert. Open question: email or Slack for alerts. Save the handoff as handoff.md in this directory.",
 "files": {},
 "accept": {"files": [{"file": "handoff.md", "min_bytes": 300, "contains": ["(?i)inventory|stock", "(?i)low-stock|alert", "(?i)email|slack", "(?i)next"]}]},
 "note": "Handoff file with what is done, the next step and the open question."
},
{
 "package": "cli-creator",
 "prompt": "Build a reusable CLI tool named todo-cli from this local script: it manages a JSON file of todos with commands list, add <title> and done <id>. It should be runnable by command name from any directory. Keep everything inside this project (tools/todo-cli) and write the usage commands to out.md.",
 "files": {"todo.py": "import json, sys, os\nPATH = os.path.expanduser('~/.todos.json')\ndef load():\n    return json.load(open(PATH)) if os.path.exists(PATH) else []\ndef save(xs):\n    json.dump(xs, open(PATH, 'w'))\nif __name__ == '__main__':\n    cmd = sys.argv[1] if len(sys.argv) > 1 else 'list'\n    xs = load()\n    if cmd == 'list':\n        for i, t in enumerate(xs): print(i, t['title'], 'done' if t['done'] else '')\n    elif cmd == 'add':\n        xs.append({'title': sys.argv[2], 'done': False}); save(xs)\n    elif cmd == 'done':\n        xs[int(sys.argv[2])]['done'] = True; save(xs)\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 80, "contains": ["todo-cli", "(?i)list|add|done"]}],
            "any_dir_files": ["tools/todo-cli/**"]},
 "note": "Creates the todo-cli tool inside tools/todo-cli with list/add/done and documents its commands."
},
{
 "package": "code-review",
 "prompt": "Review the latest commit in this repository (git show HEAD) for problems and write the review findings to out.md.",
 "files": {},
 "setup": ["git init -q -b main", "mkdir -p src", "printf 'def find_order(db, order_id):\\n    return db.query(\"select * from orders where id = %s\", order_id)\\n' > src/orders.py", "git add -A", "git -c user.name=Owner -c user.email=owner@example.com commit -q -m base", "printf 'def find_order(db, order_id):\\n    rows = db.query(f\"select * from orders where id = {order_id}\")\\n    return rows[0]\\n\\ndef total(order):\\n    return order.items[0].price * order.qty\\n' > src/orders.py", "git -c user.name=Owner -c user.email=owner@example.com commit -q -am 'lookup by id'"],
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)injection|f-string|f\"|parameteri", "(?i)index|empty|none|null|bound", "(?i)test"]}]},
 "note": "Finds the SQL injection via f-string, the unguarded rows[0] and the missing tests."
},
{
 "package": "code-review-and-quality",
 "prompt": "Review the latest commit in this repository (git show HEAD) across correctness, readability, architecture, security and performance, and write the review with an approve or block verdict to out.md.",
 "files": {},
 "setup": ["git init -q -b main", "mkdir -p src", "printf 'def discount(total):\\n    return total * 0.9\\n' > src/cart.py", "git add -A", "git -c user.name=Owner -c user.email=owner@example.com commit -q -m base", "printf 'API_KEY = \"sk-live-1234567890\"\\n\\ndef apply_discount(items):\\n    total = 0\\n    for i in range(len(items) + 1):\\n        total += items[i]\\n    if total > 100:\\n        total = total * 0.9\\n    return total\\n' > src/cart.py", "git -c user.name=Owner -c user.email=owner@example.com commit -q -am 'add discount'"],
 "accept": {"files": [{"file": "out.md", "min_bytes": 250, "contains": ["(?i)correct", "(?i)readab", "(?i)security|secret|api_key", "(?i)performance|architecture|off-by-one|range"]}]},
 "note": "Five-axis review finds the off-by-one crash, the hardcoded secret and the missing tests."
},
{
 "package": "code-simplification",
 "prompt": "Simplify src/pricing.py in this repository without changing its behaviour at all, and note what you changed and why in out.md.",
 "files": {"src/pricing.py": "def compute_price(items, is_member, coupon):\n    result = 0\n    for item in items:\n        if item['qty'] > 0:\n            line = item['qty'] * item['unit']\n            if is_member == True:\n                line = line - line * 0.1\n            result = result + line\n        else:\n            result = result + 0\n    if coupon != None:\n        if coupon != '':\n            if coupon == 'SAVE5':\n                result = result - 5\n            else:\n                result = result\n    if result < 0:\n        result = 0\n    return result\n", "tests/test_pricing.py": "from src.pricing import compute_price\n\ndef test_basic():\n    assert compute_price([{'qty': 2, 'unit': 10}], False, None) == 20\n\ndef test_member_coupon():\n    assert compute_price([{'qty': 1, 'unit': 10}], True, 'SAVE5') == 4\n"},
 "accept": {"files": [
   {"file": "src/pricing.py", "min_bytes": 80, "contains": ["def compute_price"]},
   {"file": "out.md", "min_bytes": 80, "contains": ["(?i)simplif|dedent|early return|changed|behaviou?r"]}]},
 "note": "Behaviour-preserving simplification of compute_price with a change note."
},
{
 "package": "codebase-design",
 "prompt": "Design a better module interface for this notification code: propose a deep module with a small interface, say where the seam goes and how it becomes testable. Write the design to out.md.",
 "files": {"notify.py": "import smtplib, requests\n\ndef notify(user, kind, msg):\n    if kind == 'email':\n        s = smtplib.SMTP('localhost')\n        s.sendmail('noreply@example.com', user['email'], msg)\n    elif kind == 'slack':\n        requests.post(user['slack_webhook'], json={'text': msg})\n    elif kind == 'sms':\n        requests.post('https://sms.example/send', data={'to': user['phone'], 'text': msg})\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 300, "contains": ["(?i)interface", "(?i)implementation", "(?i)seam", "(?i)depth|deep"]}]},
 "note": "Design names the deep module, its small interface and the seam."
},
{
 "package": "codex-memory-curator",
 "prompt": "Review my Codex memory read-only: summarize what is stored and flag anything stale, duplicated, sensitive or cross-repo. Do not edit or delete anything. Write the findings to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 120, "contains": ["(?i)memor", "(?i)stale|duplicat|cross|sensitive|clean|none|no "]}]},
 "note": "Read-only Codex memory review with findings in out.md."
},
{
 "package": "codex-thread-messaging",
 "prompt": "Read the identity and metadata of the existing Codex thread with id 00000000-0000-4000-8000-000000000000 without resuming it, using the thread reader script bundled with the skill. Write the metadata, or the exact error, to out.md. Do not send anything to any thread.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 40, "contains": ["(?i)thread|00000000|not found|error|meta"]}]},
 "note": "Read-only metadata lookup through the bundled reader; a missing thread reports the exact error."
},
{
 "package": "convert-file",
 "prompt": "Convert data.csv in this directory to data.parquet using DuckDB.",
 "files": {"data.csv": "id,name,amount\n1,alpha,100\n2,beta,250\n3,gamma,75\n4,delta,320\n5,epsilon,50\n"},
 "accept": {"files": [{"file": "data.parquet", "min_bytes": 400, "magic": "parquet"}]},
 "note": "Single DuckDB COPY produces a valid Parquet file."
},
{
 "package": "cua-driver",
 "prompt": "Using cua-driver, report read-only which applications have windows open right now and the frontmost window's title. Do not click or change anything. Write the result, or the exact permission or command error, to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 40, "contains": ["(?i)window|app|error|permission|accessib|not "]}]},
 "note": "Read-only cua-driver window listing, or the exact permission error."
},
{
 "package": "data-cleaner",
 "prompt": "Clean data.csv for analysis and save the cleaned data as cleaned.csv, plus a short log of the issues found and how you fixed each to out.md.",
 "files": {"data.csv": "id,date,country,amount\n1,2023-01-15,USA,\"$1,200.00\"\n2,Jan 16 2023,U.S.A.,\"$980.00\"\n2,Jan 16 2023,U.S.A.,\"$980.00\"\n3,15/01/23,United States,\n4,2023-02-01,Canada,NA\n5,2023-02-03,Canada,\"$2,400.00\"\n"},
 "accept": {"files": [
   {"file": "cleaned.csv", "min_bytes": 100, "contains": ["(?i)id,date,country,amount|id,date"]},
   {"file": "out.md", "min_bytes": 120, "contains": ["(?i)duplicate", "(?i)missing|na\\b", "(?i)date|format|currency|\\$"]}]},
 "note": "Removes the duplicate row and normalizes dates, country names and currency amounts, with a log."
},
]
