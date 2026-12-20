# Four-Pass Code Review

Use this framework to review one proposed change. Give the author a way to verify each concern, not just a list of opinions.

**Team rule:** Review and report in this order: **correctness → security → tests → naming**. The order governs attention, not severity.

## Layer 1: Principles Foundation

- **Start with the promise to the caller.** Two implementations can look equally plausible. An expected result and an observable side effect give you a way to distinguish them.
- **Check permission separately from behavior.** Producing the right result for an allowed caller says nothing about who else should receive it.
- **Judge tests by what they distinguish.** A test can execute a changed line and still pass when the result is wrong. The assertion is what makes the difference visible.
- **Read names from the caller's side.** A name is useful when it lets a reader predict behavior. Settle what the code does before debating what to call it.

## Layer 2: Systematic Approach

Read the diff against its base, the stated intent, and the affected callers. Write one sentence per changed promise: “Given this caller and starting state, this action should produce this result and these effects.” Cite the source of that expectation.

Finish each pass across the change before starting the next. Record unresolved questions and continue wherever the evidence permits.

1. **Correctness.** Trace a typical case and the boundary most likely to change the outcome. Compare the return value and final state with the promise. If they diverge, show the smallest example and how the diff changes the result. If the promise is unclear, ask which outcome is intended.
2. **Security.** For those same effects, identify the actor, the data involved, and the applicable access or privacy rule. Compare the allowed and denied outcomes with that rule, including what gets recorded in logs. Cite the control that enforces it or state what evidence is missing.
3. **Tests.** Match each important outcome from the first two passes to an assertion. Ask which assertion would fail if the outcome were reversed. If none would, specify the setup, action, and observable result a test should check. Distinguish reading a test from running it.
4. **Naming.** Read the changed names at their use sites. If a name implies the wrong unit, scope, or side effect, explain the likely mistake and suggest a term already used nearby. Leave equivalent preferences out.

## Layer 3: Force Multipliers

- **Reuse one concrete case.** Carry the same input and expected state from the trace into the test request. The author can reproduce the issue and verify the fix without reconstructing your example.
- **Follow a shared rule to its owner.** When several callers rely on the same decision, cite the common implementation once and list the affected callers. One fix there can restore the promise for all of them.
- **Keep regressions as examples.** On the next related change, start with the test that captured the last failure. It preserves a boundary that may no longer be obvious from the code.

## Layer 4: Success Metrics

Before sending, check the review itself. A review can meet these criteria even when the change needs work.

- **Coverage:** All four passes appear in order, each with evidence or an explicit limit. A missing pass or an unexplained “looks good” fails this check.
- **Actionability:** Every finding identifies a location, a condition, an observed or traceable consequence, and a way to verify the correction. “Add tests” without an expected result fails this check.
- **Evidence quality:** Every claimed test result names the check and its outcome for this revision. Treating an unreadable result or an unrun test as a pass fails this check.

## Layer 5: Implementation Guidance

For a small patch, follow one caller end to end. For a large change, group callers by the promise they share and finish the current pass for every group before moving on. Name any group you could not inspect.

**Return a review.** State the revision and scope, then use the four pass names as headings. Under each, report findings, what you checked without finding a problem, or what remains unknown and how to resolve it. Close with the checks run and their results, or say why none ran.

**Example finding (correctness):** `cart.py:42` — With three items in the cart, setting quantity to zero leaves three because the update runs only for positive quantities. The cart contract says zero removes the item. Verify by setting three to zero and asserting that the item is absent and the total drops by its full price.

**When the usual path does not fit:**

- **Intent conflicts with an existing caller.** Show both expected outcomes and ask the contract owner which one applies. Mark dependent conclusions as unresolved rather than assuming the new behavior is a regression.
- **No access boundary changes.** Name the unchanged control and explain why the affected data and actors stay within its scope. If you cannot see the control, report that limit instead.
- **Tests cannot run locally.** Review the assertions, name the missing prerequisite, and identify the check to run in the supported environment. Keep its result open.
- **A rename affects a public interface.** Check existing consumers in the correctness pass. A broken caller is a compatibility issue, not a style suggestion; report it once.
