# Code Review Framework

Reusable agent-readable system for reviewing a code change. Review in one fixed order: correctness, security, tests, naming. Do not jump ahead; a later gate never rescues an earlier failure.

## Layer 1: Principles Foundation

1. **Order follows the cost of escape.** A defect caught late costs one fix; caught after merge, it costs an incident, a migration, or a breach. Correctness escapes most often and is cheapest to catch early, so it goes first.
2. **A finding is only worth reporting if it changes behavior.** Style, preference, and speculation do not block a change. Every gate asks: what breaks, for whom, under which input?
3. **Security is correctness at the trust boundary.** It ranks second because the same class of bug (unvalidated input, leaked secret, missing check) is cheap to spot while the code is in hand and expensive to fix once data or access has already crossed.
4. **Tests are the evidence, not the decoration.** A change without a test that fails before and passes after leaves the first two gates unguarded; treat the missing test as a finding, not a suggestion.
5. **Naming is a symptom detector.** Bad names rarely break a program, but they usually reveal a blurry concept that will cause a correctness bug later. It is checked last because it depends on having understood the change, and it is cheap to fix.

## Layer 2: Systematic Approach

Read the diff and the surrounding code before commenting. For each gate, finish it before the next.

**Gate 1 — Correctness.** State in one sentence what the change is supposed to do, then test the code against that statement. Look for: wrong condition or off-by-one, unhandled null/empty/error path, broken caller or contract, a change that works only for the happy path, a side effect outside the stated scope. Ask "what input makes this wrong?" If you can name one, stop and report it; later gates do not matter until this is fixed.

**Gate 2 — Security.** Ask who supplies each input and what it can reach. Look for: unvalidated or unescaped input crossing into a query, shell, path or page; authorization checked on the client or skipped on a new route; secrets in logs, code or error output; dependency added without a reason. Decide whether the risk is reachable from untrusted input — that decides whether it blocks.

**Gate 3 — Tests.** Check that a test exists for the changed behavior, that it would fail on the old code, and that it covers the edge found in Gate 1. Look for tests that assert only the happy path, mock away the thing under test, or pass for the wrong reason.

**Gate 4 — Naming.** Check that names say what the thing is or does, match the domain vocabulary, and are consistent with the surrounding code. A name that hides a concept is a hint to re-read Gate 1, not a separate debate.

End the review with: blocking findings (with the gate and the concrete failing case), non-blocking notes, and what you verified as fine. If a gate found nothing, say so; silence is not a verdict.

## Layer 3: Force Multipliers

- **One gate at a time.** Checking all four at once makes reviewers miss what they are not looking for. A pass per gate takes minutes and catches more.
- **Write the failing input.** A finding stated as a reproducer (input, expected, actual) is accepted or fixed in one round; a finding stated as a concern stalls.
- **Stop at the first correctness failure.** Continuing to review a change that is already wrong wastes attention and buries the blocking issue among nits.
- **Small diffs multiply review quality.** A change that touches one concern lets all four gates finish; a mixed diff gets only a superficial pass on each.
- **Findings become a rubric.** Each defect that escaped becomes a line in the gate that should have caught it, so the next review starts from the last one's lesson.

## Layer 4: Success Metrics

**Working (positive)**
- Every blocking finding names the gate, the input that fails, and why it matters.
- The review states which gates were checked and found clean.
- Reviewers converge: two reviewers on the same diff flag the same blocking class.
- Defects caught at review rise while post-merge defects of the same class fall.

**Failing (signals)**
- Findings are style opinions with no behavior behind them, or "LGTM" with no gate evidence.
- A gate is skipped because "it looks fine" or the review ran out of time.
- Security or test problems are raised as "consider" instead of blocking when they are reachable.
- The same defect class recurs after being flagged before — the rubric was not updated.
- Reviewer rewrites the change instead of describing the failure.

## Layer 5: Implementation Guidance

**First week:** review with the four gates written down as headings; comment per gate even if the comment is "clean." Do not add team-specific rules until one real escaped defect justifies each.

**At scale:** let automation own what is mechanical (formatting, lint, type checks, secret scanning) so human or agent attention spends on correctness and security judgment. Keep the gate order in the prompt or checklist, not in a reviewer's memory.

**Edge cases**
- **Diff too large to review.** Do not skim it. Ask for it to be split by concern or review it by walking the call path; a gate you cannot finish is reported as not reviewed, never as clean.
- **No tests exist in the project.** Do not require a full test suite in one change. Require one test for the changed behavior, or a stated reason the behavior cannot be tested without restructuring, recorded as a non-blocking note.
- **Change is security-related (auth, crypto, secrets, input parsing).** Gate 2 expands: require the threat (who can call it, with what) to be stated before accepting, and do not let a passing test substitute for that reasoning.
- **Reviewer disagrees with the author's design, not the code.** The gates check the change against its stated intent. A design objection goes in non-blocking notes with the trade-off; it does not masquerade as a correctness finding.
- **Generated code or a dependency bump.** Review the generator, the lockfile diff and the surface actually used; do not apply naming and style gates line by line to generated output.
- **Author is also the reviewer.** Run the gates against the diff only, not against memory of writing it; if the change touches security or correctness-critical paths, ask for a second reviewer.
