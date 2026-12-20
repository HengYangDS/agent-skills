# Q4 Review

Created a 6-second HyperFrames title card in this directory at 1920 × 1080 and 30 fps. The [main composition](index.html) shows **Q4 Review** on a dark teal background. The [title animation](compositions/components/titlecard-lockup.html) draws four lines beneath the title, highlighting the fourth in gold.

## CLI check

**Passed** with exit code 0, no errors and no warnings. I ran `hyperframes check --json --snapshots` with HyperFrames 0.10.49. The browser checked 10 layout samples, and all 5 contrast samples passed. The only informational finding was `audio_none`. The card is intentionally silent.

I verified the 0–6 second timeline and reviewed [frames at 0, 1 and 5.967 seconds](.hyperframes/artifacts/snapshots/181bdb41-90c1-476c-9733-bcf4085323ad/contact-sheet.jpg). The title stays visible throughout the sampled frames. No MP4 was exported.

[Full CLI report](.hyperframes/artifacts/checks/03961fcf-3fa6-47d2-aafb-6f755539f327.json)
