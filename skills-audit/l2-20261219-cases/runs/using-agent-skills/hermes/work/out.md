# Skill sequence for a rough CLI concept

## Recommendation

1. **First: `idea-refine`** — the "Have a rough concept, need variants?" branch of the agent-skills map (`using-agent-skills`).
2. **Right after: `spec-driven-development`** — the next step in the map's lifecycle sequence (`interview-me` → `idea-refine` → `spec-driven-development` → `planning-and-task-breakdown`).

The missing quality bar is a separate gap, covered by `constraint-driven-development` ("No quality bar written down?"). It is a sibling branch in the map, not a step in the lifecycle chain; run it once the direction is fixed, alongside or just after the spec, before any implementation.

## Why `idea-refine` comes first

- The map routes "Have a rough concept, need variants?" straight to `idea-refine`. The situation matches that branch literally: a concept exists, nothing is written down, and no direction has been chosen.
- `idea-refine` is built for exactly this state: it takes a raw idea through divergent then convergent thinking and produces a one-page artifact (problem statement, recommended direction, key assumptions, MVP scope, not-doing list) that a spec can be written from.
- It is not `interview-me`: that skill is for when the user does not know what they want at all. Here there is a concept to sharpen, not a blank slate.
- It is not `spec-driven-development` yet: the map and the skill's own text say spec-driven development assumes a chosen direction; writing requirements before the concept has been shaped and its assumptions tested would lock in a guess.
- It is not `constraint-driven-development` yet: a quality bar (coverage thresholds, performance numbers, lint gates) only makes sense once there is a defined direction and stack to set it for.

## Why `spec-driven-development` comes right after

- Once `idea-refine` has converged on a direction and a one-pager, the map's next node for a new project is `spec-driven-development`: "New project/feature/change?" and lifecycle step 3.
- Its trigger is "no specification exists yet" and "requirements are unclear, ambiguous, or only exist as a vague idea" — both true after idea refinement, which produces direction and scope but not requirements or acceptance criteria.
- It turns the one-pager into the shared source of truth: objectives, scope, and how we will know it is done — the input that `planning-and-task-breakdown` and later implementation skills require.

## The quality-bar gap

- `constraint-driven-development` is the map's answer to "No quality bar written down?". Its own text positions it next to the spec: "Spec-driven development says what to build... Constraint-driven development defines what 'good enough to ship' means."
- Sequence it after the spec's direction is fixed (or in parallel with the spec) and before building: it interviews the user on the dimensions that matter and records thresholds in `CONSTRAINTS.md`, so the bar is chosen once instead of argued per change.

## Sources

- Map and lifecycle: `using-agent-skills` SKILL.md (skill discovery tree, lifecycle sequence, quick reference).
- `idea-refine` (addyosmani/agent-skills): description and "When to Use" — vague idea, stress-test assumptions, expand options; not for a direction already chosen.
- `spec-driven-development`: description and "When to Use" — no specification exists yet, ambiguous or vague requirements.
- `constraint-driven-development`: description, "When to Use", and overview contrasting what to build vs. what "good enough to ship" means.
