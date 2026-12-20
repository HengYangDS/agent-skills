# Code Review Framework: Correctness, Security, Tests, Naming

A four-pass review method for any code change, usable by a human reviewer or an agent. Each pass assumes the
one before it holds, so the order is the method, not a preference.

## Layer 1: Principles Foundation

1. **A review judges the change against its stated intent.** Correctness means "does what it claims for every
   input it will meet". Without the claim (description, linked issue, spec) there is nothing to be correct
   against, so intent is read before any code.
2. **Correctness comes first because every later finding depends on it.** Security, test and naming comments on
   code that does the wrong thing are written against code the author must rewrite; they are wasted for both
   sides and often go stale silently.
3. **Security comes second because it is the costliest defect to ship and the hardest to see later.** A wrong
   result is usually noticed by users; a hole is noticed by an attacker. It needs the intended behavior settled
   first, because a security finding is a statement about what the code does under hostile input.
4. **Tests come third because they are the evidence for the first two passes.** Once you know what the code must
   do and must refuse, you can ask whether the tests prove it. A test that would still pass if the change were
   reverted proves nothing, however much coverage it adds.
5. **Naming comes last because it is cheapest to change, not because it is optional.** Names are the interface
   for every future reader. Settling them after the code stops moving avoids renaming twice.

## Layer 2: Systematic Approach

**Step 0: Establish intent.** Read the description and linked issue. Write one sentence: "This change makes X do
Y when Z." If you cannot, ask the author before reviewing; do not guess the intent and review against the guess.

**Pass 1: Correctness.** Trace the changed paths, including the callers and callees outside the diff.

- Check boundaries: empty, null, zero, maximum, duplicate, out-of-order, and the error path of every call.
- Check state: what is written, in what order, and what happens if the change fails halfway.
- Check concurrency where shared state or retries exist.
- Decision: if a blocker here means the design must change, report it now and skip Pass 4. Still do Pass 2,
  because a security constraint may shape the redesign.

**Pass 2: Security.** Find every point where data crosses a trust boundary (user input, network, files, other
services, environment).

- At each point: is input validated, is authorization checked for this caller and this object, can it reach a
  query, shell, template or path unescaped?
- Check what leaves: secrets in logs, errors or responses; personal data exposed beyond need.
- A finding names the entry point and the input that exploits it. "Validate input" is not a finding.

**Pass 3: Tests.** Use the edge cases from Pass 1 and the boundaries from Pass 2 as the checklist.

- For each: is there a test, and would it fail if the code were wrong? Read the assertion, not the test name.
- Security refusals need a test with the hostile input, asserting the refusal.
- Missing tests are findings tied to the specific case they would cover.

**Pass 4: Naming.** Read the change as a newcomer would.

- Names say what a thing is or does, not how; they match the codebase's existing vocabulary.
- A name that would mislead a caller into misuse is a correctness finding; move it to Pass 1 severity.

**Report.** One verdict (approve / approve with fixes / request changes), then findings grouped by pass, each
tagged blocker, should-fix or nit, each with location and a concrete fix or question. End with what you did not
check.

## Layer 3: Force Multipliers

- **Pass 1 output feeds Pass 3.** Every edge case checked by reading becomes a required test. Review effort turns
  into regression protection that outlives the review.
- **The early stop.** A correctness blocker stops naming review on code about to be rewritten. The author gets
  the one comment that matters instead of forty that will be obsolete.
- **Tagging by pass.** The author fixes in pass order and knows what blocks merge. Over time the team can count
  which pass catches what and see where its tooling is weak.
- **Second occurrence becomes a check.** When the same finding appears in two reviews, move it into a linter, type
  rule or CI check. Human attention shifts to what tools cannot see, mostly Passes 1 and 2.

## Layer 4: Success Metrics

**Signs it is working:**

- Every blocker names a concrete input, path or caller that triggers it.
- The author can act on every finding without asking a follow-up question.
- Tests requested in Pass 3 map one-to-one to cases from Passes 1 and 2.
- The report states what was not checked.

**Signs it has failed:**

- The review is mostly naming nits and says nothing about whether the code is correct.
- "LGTM" with no statement of what was checked.
- Tests judged by count or coverage rather than "would this fail if the code were wrong".
- Generic security advice with no named entry point.
- Comments on code the review itself shows must be rewritten.
- An agent says tests pass when it only read them; "read" and "ran" must be stated separately.

## Layer 5: Implementation Guidance

**Agents** read the code connected to the diff, not only the diff; state intent in Step 0 and stop to ask if it
is unclear; label each claim as read, ran or inferred. **Humans new to the method** commonly merge the passes
into one reading and miss Pass 2; do them as separate reads until the order is habit.

**Edge cases:**

1. **Pure refactor or rename.** Pass 1 becomes "behavior unchanged": same inputs, same outputs, same errors. Pass 3
   checks that existing assertions were not weakened. Pass 4 is the substance.
2. **Security fix.** Correctness still comes first, since a fix that breaks legitimate use will be reverted. Pass 3
   must include the attack input as a failing-then-passing test.
3. **Hotfix during an incident.** Do Passes 1 and 2 only. Record Passes 3 and 4 as a follow-up with an owner and a
   date; do not drop them silently.
4. **Config, docs or generated code.** Do not demand unit tests for a README. Ask what would catch a regression (a
   schema check, a build step). For generated code, review the generator's input, not the output's names.
5. **Change too large to hold in one reading.** Ask to split it. If it cannot be split, run Pass 1 on the core path
   first and report before reviewing the periphery.
