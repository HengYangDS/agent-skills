# Recover `tests/test_shipping.py::test_free_shipping`

One agent owns the investigation, edits and verification. The other two hand over their last failing output and any running job IDs, then pause. The owner checks each job once and follows any live job to completion with one watcher. A timeout is not a reason to launch a duplicate. Keep one record in the existing task; reuse unchanged evidence.

## Establish the failing state

**Observed here, 2026-12-19:** `shop/shipping.py:2` includes 100 in the free tier. `tests/test_shipping.py:4` expects `shipping_cost(100) == 0`; the only sibling checks `10 → 5`. Neither file shows mutable state. This snapshot has no Git metadata, runner configuration or failure log. The intermittent failure is reported, not reproduced. Do not change the threshold on that evidence.

Recover the first failing traceback, actual value, exact command, working directory, revision and local edits, interpreter, pytest version, plugins, seed and preceding test order from the failing run. Compare them with the proposed replay. Distinguish an import/collection error from a failed assertion. Record missing inputs explicitly; reread only when an input changes.

## Next step: isolate one failure

From the root containing `shop/` and `tests/`, run only the node below once. Prefer the original failing environment. For this snapshot, the following invocation with `--collect-only` added selected exactly one test (Python 3.15.3, pytest 9.2.0). The default `python3` could not find pytest. Use the verified runner in each environment, not a guessed executable.

```sh
/opt/homebrew/Cellar/pytest/9.2.0/libexec/bin/python -B -m pytest -p no:cacheprovider -v -x --tb=long tests/test_shipping.py::test_free_shipping
```

- **Fails:** save the node result, traceback and exit status. In the failing process, compare the bound function's source path and implementation with `shop/shipping.py`. A different import would explain why the visible branch and result disagree; a matching implementation rules out that mismatch. Reduce the observed difference to one repeatable failing check before editing.
- **Passes:** replay only the recorded predecessor and target together, in that order and process, holding the environment fixed. If the pair fails but the target alone passes, isolate the state the predecessor leaves behind. If there is no recorded order or distinguishing input, stop and request the original failure record from the run owner. Mark **not reproduced**, not fixed. No blind retries.

## What ends the work

Keep the smallest reproducer red on the original input. Change only the proven owner (import setup, leaking fixture or shipping logic), preserving both prices. After two unsuccessful repairs, stop and review the hypothesis against the evidence before another edit.

Close only when the same reproducer passes after the change, the target passes alone and in the original failing context, and `tests/test_shipping.py::test_standard` still passes. Require the named tests to execute and pass with exit status 0. Save the before/after commands, input identities and results together. Reuse matching runs. If repository policy requires a full suite, run it once on the frozen candidate after focused checks pass; reduce any failure to its own smallest case.
