# MISSION.md Format

`MISSION.md` lives at the workspace root. It captures the _reason_ the user is learning this topic. Every teaching decision (what to teach next, which resources to surface, which exercises to design) should trace back to this document.

## Template

```md
# Mission: {Topic}

## Why
{1-3 sentences. The concrete real-world goal the user is chasing. What changes in their life or work when they have this skill? Avoid abstract framings like "to understand X"; push for the underlying outcome.}

## Success looks like
- {A specific, observable thing the user will be able to do}
- {Another specific thing}

## Constraints
- {Time, budget, prior commitments, learning preferences, anything that bounds the approach}

## Out of scope
- {Adjacent topics the user explicitly does not want to chase right now, protecting the zone of proximal development}
```

## Rules

- **One mission per workspace.**
- **Concrete over abstract.** "Pass NVIDIA NCP-GENL on first attempt with 80%+ on Preporato mocks" beats "learn LLMs."
- **Push back on vagueness.** If the user cannot articulate why, interview them before writing anything.
- **Revise when reality shifts.** Update `MISSION.md` when goals or timelines change.
- **Keep it short.** If `MISSION.md` runs past a screen, it has stopped being a compass and started being a plan.
