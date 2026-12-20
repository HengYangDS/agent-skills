CASES = [
{
 "package": "reverse-any-video",
 "prompt": "Explain how I would rebuild a 10-second screen-recording.mp4 as an editable HyperFrames project, and check read-only whether the reverse feature is available on this machine. Write the steps and the availability result, or the exact error, to out.md. Do not purchase, upgrade or run billing.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 100, "contains": ["(?i)reverse|hyperframes", "(?i)upgrade|pro|available|error|command|start"]}]},
 "note": "Explains the reverse workflow and reports whether the Pro reverse feature is available, read-only."
},
{
 "package": "screenshot-qa",
 "prompt": "Review shot.png, a screenshot of a login screen, for visual problems: layout fit, clipping, overlap, contrast and clarity. Only report what is visible; do not infer hidden behavior. Write the findings to out.md.",
 "files": {},
 "setup": ["python3 -I -c \"from PIL import Image, ImageDraw; im=Image.new('RGB',(900,600),'white'); d=ImageDraw.Draw(im); d.rectangle([40,40,860,120],fill='#e8e8e8'); d.text((60,60),'Sign in',fill='#222222'); d.rectangle([40,180,500,240],outline='#cccccc'); d.text((60,200),'Email',fill='#bbbbbb'); d.rectangle([40,260,500,320],outline='#cccccc'); d.text((60,280),'Password',fill='#bbbbbb'); d.rectangle([40,340,500,400],fill='#999999'); d.text((60,360),'Sign in',fill='#aaaaaa'); d.text((520,340),'Forgot password?',fill='#999999'); d.text((520,360),'Sign in to continue',fill='#999999'); d.text((520,376),'Sign in to continue',fill='#999999'); im.save('shot.png')\""],
 "accept": {"files": [{"file": "out.md", "min_bytes": 150, "contains": ["(?i)contrast", "(?i)overlap|duplicate|repeat|clip|overflow|cut", "(?i)cannot|do not|without|hidden|not infer|visible|static"]}]},
 "note": "Reports low-contrast labels/buttons and the duplicated overlapping text, and stays within what is visible."
},
{
 "package": "show-me",
 "prompt": "Explain visually how our API request flows: the client calls POST /orders, the API server validates the payload, writes to Postgres, then publishes an event to Kafka for the billing worker. Save the visual explanation as an HTML artifact in this directory.",
 "files": {},
 "accept": {"glob": "**/*.html", "min_bytes": 800, "contains": ["(?i)kafka|postgres|orders"]},
 "note": "Produces a focused HTML visual of the request flow."
},
{
 "package": "skill-stack-doctor",
 "prompt": "Audit my installed agent skills read-only: how many physical packages are in the Skills Manager library and how many are deployed to claude_code, codex and hermes, and are there any links that do not resolve? Write the findings to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 150, "contains": ["(?i)claude_code|codex|hermes", "\\b\\d+\\b", "(?i)deploy|library|link"]}]},
 "note": "Read-only count of library packages and per-agent deployments from the native manager."
},
{
 "package": "slideshow",
 "prompt": "Build a HyperFrames slideshow deck in this directory with three slides: 'Q4 Results', 'What Went Well', 'Next Quarter', as a single composition with the slideshow island so `hyperframes present` can run it. Write the files you created and the check result to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 60, "contains": ["(?i)present|check|pass|slide|error"]}],
            "glob": "**/*.html", "min_bytes": 800, "contains": ["(?i)data-composition-id|slide", "(?i)Q4 Results"]},
 "note": "Slideshow composition HTML with three top-level slide scenes and the island."
},
{
 "package": "songsee",
 "prompt": "Generate a spectrogram image tones.png from tones.wav in this directory using songsee, and write the command and the output file details to out.md.",
 "files": {},
 "setup": ["python3 -I -c \"import wave,struct,math; w=wave.open('tones.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(b''.join(struct.pack('<h', int(12000*math.sin(2*math.pi*(440 if i<44100 else 880)*i/44100))) for i in range(88200))); w.close()\""],
 "accept": {"files": [
   {"file": "tones.png", "min_bytes": 5000, "magic": "png"},
   {"file": "out.md", "min_bytes": 40, "contains": ["(?i)songsee|spectrogram"]}]},
 "note": "Runs songsee on the generated two-tone WAV and writes a PNG spectrogram."
},
{
 "package": "source-grounded-research",
 "prompt": "Research a version-sensitive fact using primary sources: since which Python version does the sqlite3 connection autocommit attribute exist, and what is its default? Cite the official Python documentation URL, record today's research date, and separate sourced fact, inference and unknown. Write the evidence packet to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 150, "contains": ["autocommit", "3\\.12", "(?i)docs\\.python\\.org|python\\.org|sqlite3", "(?i)fact|inference|unknown|source"]}]},
 "note": "Answers Python 3.12 with the official docs URL and explicit fact/inference/unknown sections."
},
{
 "package": "spec-aligner",
 "prompt": "Compare the implementation in src/ with the approved spec in spec.md and report material drift, evidence gaps and ambiguities. Write the report to out.md; do not change any code or the spec.",
 "files": {"spec.md": "# Account export spec (approved 2026-12-01)\n\n- Exports include tasks, notes and tags as CSV or ZIP.\n- Exports larger than 10 MB are delivered by email link.\n- Acceptance: export downloadable within 5 minutes.\n", "src/export.py": "def export(account):\n    rows = account.tasks\n    data = 'id,title\\n' + '\\n'.join(f'{t.id},{t.title}' for t in rows)\n    return {'format': 'csv', 'data': data, 'max_bytes': 50 * 1024 * 1024}\n"},
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)zip|notes|tags", "(?i)10\\s*mb|50\\s*mb|size|email", "(?i)drift|missing|mismatch|gap|not implemented"]}]},
 "note": "Finds the missing ZIP format, notes/tags columns, 10 MB email-link rule and the 50 MB limit."
},
{
 "package": "spike",
 "prompt": "Spike this before we commit: can a single-threaded Python script parse a 200,000-row CSV (about 8 MB) with the stdlib csv module in under 1 second on this machine? Build the smallest runnable test, run it, and record the question, what you built, the measurement and the verdict VALIDATED / PARTIAL / INVALIDATED in spikes/001-csv-speed/README.md.",
 "files": {},
 "accept": {"glob": "spikes/**/README.md", "min_bytes": 150, "contains": ["(?i)validated|partial|invalidated"]},
 "note": "Runs a minimal stdlib csv timing spike and records a verdict."
},
{
 "package": "style-sampling",
 "prompt": "I want a new episode in the Collage Explainer style on the topic 'how tides work'. Set up the style-template project in this directory and write the template structure, the scene plan and the files created to out.md. Do not render the video.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 100, "contains": ["(?i)collage|explainer|style", "(?i)scene|slide|template|file|tides"]}]},
 "note": "Sets up the Collage Explainer style project and reports template, scenes and files."
},
{
 "package": "technical-writing",
 "prompt": "Write README.md for this small library: src/timing.js exports throttle(fn, ms) which runs fn at most once per ms milliseconds. Include what it does, install, a usage example and the API. Follow technical-writing rules: conclusion first, verified behavior only, no unverified claims.",
 "files": {"src/timing.js": "export function throttle(fn, ms) {\n  let last = 0;\n  return (...args) => {\n    const now = Date.now();\n    if (now - last >= ms) { last = now; return fn(...args); }\n  };\n}\n", "package.json": "{\"name\":\"timing-kit\",\"version\":\"1.0.0\",\"type\":\"module\"}"},
 "accept": {"files": [{"file": "README.md", "min_bytes": 300, "contains": ["throttle", "ms", "(?i)install|usage|import"]}]},
 "note": "README with purpose, install, usage example and the throttle API."
},
{
 "package": "terminal-sense",
 "prompt": "I ran `python3 -m http.server --port 8000` and got 'Address already in use'. Figure out what is going on on this machine, read-only, and tell me the exact next command to fix it and why. Write the diagnosis and command to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 150, "contains": ["(?i)8000|port|EADDRINUSE|already in use", "(?i)lsof|kill|another|command"]}]},
 "note": "Diagnoses the port conflict read-only and gives the exact next command."
},
]
