# Learning Record Format

Learning records live in `./learning-records/` and use sequential numbering: `0001-slug.md`, `0002-slug.md`, etc. Create the directory lazily: only when the first record is written.

They are the teaching equivalent of ADRs: they capture non-obvious lessons, key insights, and stated prior knowledge that will steer future sessions. They are used to calculate the zone of proximal development (ZPD) and drive spaced/interleaved review.

## Template

```md
# {Short title of what was learned or established}

{1-3 sentences: what was learned (or what prior knowledge was established), and why it matters for future sessions.}
```

## Optional sections

Only include these when they add genuine value:
- **Status** frontmatter (`active | superseded by LR-NNNN`): when an earlier understanding is refined or corrected.
- **Evidence**: how the user demonstrated the understanding (Formative Check answered, Feynman explanation passed, Preporato lab/mock completed).
- **Implications**: what this unlocks or rules out for future sessions (and which Exam Objectives are now cleared).

## When to write a learning record

Write one ONLY when any of these is true:
1. **The user demonstrated genuine understanding of something non-trivial**: not just exposure, but evidence they can use/explain the concept correctly.
2. **The user disclosed prior knowledge**: record what they already know and the _depth_ claimed so future sessions don't re-teach it.
3. **A misconception was corrected**: high-value signal predicting future stumbling blocks on related exam traps.
4. **The mission shifted in response to learning**: cross-link to `MISSION.md` and update it.

### What does _not_ qualify
- Material that was merely covered. **Coverage is not learning. Wait for evidence.**
- Session-by-session activity logs. Learning records are decision-grade insights, not a journal.

## Supersession

When a later record contradicts or deepens an earlier one, mark the old record `Status: superseded by LR-NNNN` rather than deleting it.
