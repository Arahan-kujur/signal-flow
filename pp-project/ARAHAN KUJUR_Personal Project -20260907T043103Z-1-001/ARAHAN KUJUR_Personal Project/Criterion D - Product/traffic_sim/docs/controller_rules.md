# Controller rule cards (Success Criteria evidence)

## 1. Fixed-time
- Two phases: North-South green, then East-West green.
- Each phase gets a fixed green duration, then yellow, then all-red, then the other phase.
- Does not look at queues or gaps.

## 2. Queue-responsive
- Shared safeguard: stay green at least MIN_GREEN seconds.
- Cap: never exceed MAX_GREEN seconds.
- After MIN_GREEN, if the other phase has a longer total queue, start yellow and switch.
- On all-red end, choose the phase with the longer queue.

## 3. Vehicle-actuated (gap-based)
- Shared safeguard: MIN_GREEN before any early end.
- Cap: MAX_GREEN (max-out).
- While green, reset a gap timer whenever an arrival happens on the active approaches.
- If no arrival for PASSAGE_GAP seconds after MIN_GREEN → gap-out (end green).
- Then yellow → all-red → other phase.

Minimum green is a shared safeguard inside (2) and (3), not a fourth selectable strategy.
