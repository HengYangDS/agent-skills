CASES = [
{
 "package": "accessibility-audit",
 "prompt": "Audit this page for accessibility problems against WCAG 2.2 AA and write a prioritised remediation plan to out.md.",
 "files": {
  "index.html": "<!doctype html>\n<html lang=\"en\">\n<head><meta charset=\"utf-8\"><title>Account</title>\n<style>body{font-family:Arial,sans-serif;background:#fff} .hint{color:#777777;font-size:12px} .btn{background:#a0a0a0;color:#ffffff;padding:6px 10px;border:0}</style></head>\n<body>\n<h1>Your account</h1>\n<img src=\"avatar.png\" width=\"80\" height=\"80\">\n<p class=\"hint\">Changes are saved automatically.</p>\n<form>\n<input type=\"text\" placeholder=\"Full name\">\n<button class=\"btn\" onclick=\"document.body.innerHTML='<p>Saved</p>'\">Save</button>\n</form>\n<a href=\"#\" onclick=\"return false\">×</a>\n</body>\n</html>\n"
 },
 "accept": {"files": [{"file": "out.md", "min_bytes": 500, "contains": ["(?i)contrast", "(?i)\\balt\\b", "(?i)label|name", "(?i)wcag"]}]},
 "note": "Finds the low-contrast text/button, the image without alt and the unlabeled input/link, with priorities."
},
{
 "package": "agent-reach",
 "prompt": "Read this Bilibili video's title and description and list them: https://www.bilibili.com/video/BV1GJ411x7h7 . If the page cannot be read, write the exact error and the channel's status to out.md instead. Write the result to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 60, "contains": ["(?i)bilibili|BV1GJ411x7h7", "(?i)title|description|error|NEED_|PLATFORM_BLOCKED|RATE_LIMITED|TIMEOUT|ok"]}]},
 "note": "Reads the public Bilibili page through agent-reach, or records the exact channel error."
},
{
 "package": "analysis-memo-writer",
 "prompt": "Write a stakeholder memo from these findings: an A/B test of a new checkout button. 12,400 users per arm over 14 days; conversion 4.2% in the new-button group vs 3.8% in control; the test was randomized; revenue per user rose 1.9%. The growth lead wants a short writeup. Write the memo to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 500, "contains": ["(?i)4\\.2\\s*%", "(?i)caveat|limitation", "(?i)recommend|next step", "(?i)would change|change the conclusion|not prove|does not prove|what this is not"]}]},
 "note": "Memo with headline finding, what the number is not, caveats and next step, using only the supplied figures."
},
{
 "package": "animate",
 "prompt": "Build a self-contained HTML page toast.html: a 'Save' button that shows a toast reading 'Saved' with a slide-and-fade entrance when clicked, and it slides out after 3 seconds. Make the motion feel right and write the curve and duration choices with a one-line reason each to out.md.",
 "files": {},
 "accept": {"files": [
   {"file": "toast.html", "min_bytes": 1200, "contains": ["(?i)@keyframes|transition", "(?i)cubic-bezier|linear\\(|ease-out|spring"]},
   {"file": "out.md", "min_bytes": 80, "contains": ["(?i)ms|second|s\\b", "(?i)cubic-bezier|ease|curve|duration"]}]},
 "note": "Self-contained toast page with an entrance/exit animation and the stated curve reasoning."
},
{
 "package": "animate-expo",
 "prompt": "In this Expo app, add press feedback to the 'Continue' button in app/index.tsx: it scales down while pressed and springs back on release, running on the UI thread with Reanimated. Save the updated app/index.tsx.",
 "files": {
  "package.json": "{\"name\":\"demo\",\"dependencies\":{\"expo\":\"~52.0.0\",\"react\":\"18.3.1\",\"react-native\":\"0.76.0\",\"react-native-reanimated\":\"~3.16.0\"}}",
  "app/index.tsx": "import { View, Text, Pressable } from 'react-native';\n\nexport default function Home() {\n  return (\n    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>\n      <Pressable onPress={() => {}} style={{ backgroundColor: '#111', padding: 16, borderRadius: 12 }}>\n        <Text style={{ color: '#fff', fontSize: 18 }}>Continue</Text>\n      </Pressable>\n    </View>\n  );\n}\n"
 },
 "accept": {"files": [{"file": "app/index.tsx", "min_bytes": 400, "contains": ["react-native-reanimated", "(?i)useSharedValue|useAnimatedStyle", "(?i)withSpring|withTiming|withSequence"]}]},
 "note": "Rewrites the button with Reanimated shared values and a spring on the UI thread."
},
{
 "package": "apple-notes",
 "prompt": "Using the memo CLI, list my Apple Notes titles (first 10) read-only and write them to out.md. If Notes access or permission is unavailable, write the exact command and error to out.md instead.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 40, "contains": ["(?i)memo|note", "(?i)permission|error|authoriz|automation|not authorized|title"]}]},
 "note": "Read-only memo notes listing, or the exact permission/command error."
},
{
 "package": "apple-reminders",
 "prompt": "Using remindctl, show my reminder lists read-only and write the list names to out.md. If Reminders access or permission is unavailable, write the exact command and error to out.md instead.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 30, "contains": ["(?i)remind|list", "(?i)permission|error|authoriz|denied|not authorized"]}]},
 "note": "Read-only remindctl list, or the exact permission/command error."
},
{
 "package": "archify",
 "prompt": "Create an architecture diagram as a standalone HTML file in this directory: a web app talks to an API service, the API reads and writes PostgreSQL and publishes jobs to a payment-queue worker. Make it explorable with a dark/light theme.",
 "files": {},
 "accept": {"glob": "**/*.html", "min_bytes": 5000, "contains": ["(?i)<svg", "(?i)postgres|queue|api"]},
 "note": "Produces the Archify standalone HTML diagram with the three services."
},
{
 "package": "archify-pr",
 "prompt": "Explain what the feature branch changes compared with main in this repository: build a walkthrough as an HTML artifact in this directory and save a short summary of what changed and where it propagates to out.md.",
 "files": {},
 "setup": ["git init -q -b main", "mkdir -p src", "printf 'def charge(order):\\n    return gateway.charge(order.total)\\n' > src/billing.py", "printf 'def handle(request):\\n    return billing.charge(request.order)\\n' > src/api.py", "git add -A", "git -c user.name=Owner -c user.email=owner@example.com commit -q -m 'initial api'", "git checkout -q -b feature/async-billing", "printf 'import queue\\n\\ndef handle(request):\\n    queue.publish(\"charge\", request.order)\\n    return {\"status\": \"accepted\"}\\n' > src/api.py", "printf 'def consume(message):\\n    return gateway.charge(message.order.total)\\n' > src/worker.py", "git add -A", "git -c user.name=Owner -c user.email=owner@example.com commit -q -m 'move charging to a queue worker'", "git checkout -q main"],
 "accept": {"files": [{"file": "out.md", "min_bytes": 80, "contains": ["(?i)queue|worker", "(?i)api|handle|billing"]}],
            "glob": "**/*.html", "min_bytes": 3000, "contains": ["(?i)<svg|architecture|flow"]},
 "note": "Explains the branch change (charging moved to a queue worker) with an HTML walkthrough."
},
{
 "package": "archify-review",
 "prompt": "Review this proposal before we commit to it: an issue asks to add a Redis cache in front of the product catalog to cut latency; the proposed approach adds a cache-invalidation hook to every write path. Judge its value, cost and impact and write the review to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 250, "contains": ["(?i)value", "(?i)cost", "(?i)impact"]}]},
 "note": "Review covers value, cost and impact with reasons and open questions."
},
{
 "package": "architecture-decision-records",
 "prompt": "We decided to move payment status updates from polling to webhooks. Write an architecture decision record for this change in docs/adr/0001-webhooks-for-payment-status.md with context, decision and consequences.",
 "files": {},
 "accept": {"files": [{"file": "docs/adr/0001-webhooks-for-payment-status.md", "min_bytes": 300, "contains": ["(?i)context", "(?i)decision", "(?i)consequences"]}]},
 "note": "ADR file with context, decision and consequences."
},
{
 "package": "automation-governance",
 "prompt": "Decide on three automation requests: (1) auto-approve refunds under $50 in Zendesk, (2) nightly sync of CRM contacts into the marketing database, (3) auto-delete accounts inactive for 90 days. Give each an explicit verdict with reasons, an owner, a fallback path and the risks worth guarding. Write the decisions to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 300, "contains": ["(?i)owner", "(?i)fallback", "(?i)approve|pilot|defer|reject|partial", "(?i)idempot|duplicate|retr|risk"]}]},
 "note": "Explicit verdict, owner and fallback per request."
},
]
