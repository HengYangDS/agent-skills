# Which skill to use for the new CLI

1. **First: `idea-refine`.** A rough concept gives you something to explore. Compare a few ways the CLI could solve the user's problem, test the assumptions behind them, and choose one workflow for the first release.
2. **Next: `spec-driven-development`.** Turn that choice into a written spec with testable acceptance criteria. For example, what should the command print on success, and what exit status should a script see on invalid input?

If the workflow is already settled, skip refinement and start with `spec-driven-development`, the `using-agent-skills` map's default for a new project without a spec.

In either case, follow the spec with `constraint-driven-development` before implementation. Agree on the quality bar for every change and record the thresholds and checks in `CONSTRAINTS.md`. A coverage target, for example, serves a different purpose from a command's expected exit status.
