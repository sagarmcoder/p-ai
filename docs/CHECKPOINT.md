# Checkpoint: January 2, 2027, after the six-set tests

Everything below is fixed as it was tested. To go back to it, use the commit, not memory.

## What was tested

| Part | Setting |
| --- | --- |
| Code | commit `4367cde` on branch `claude/project-thread-cjj1fi`. Later commits only changed the docs |
| Finds the pieces | `bge-m3` turns text into numbers, Postgres with pgvector finds the closest |
| Writes the answer | `gemma3:4b` through Ollama, same question always gives the same answer |
| Versions | M reads 4 pieces, M2 reads 10. No checks or math by our code |
| Questions | 40 on real notes, 30 on made-up mixed notes |

## The six sets

| Set | Name in the code | M, of 70 | M2, of 70 |
| --- | --- | --- | --- |
| 1. Today's cutting | `M`, `M2` | 62 | 57 |
| 2. Basic Layout | `M.basic`, `M2.basic` | 62 | 60 |
| 3. Line search | `M.line`, `M2.line` | 63 | 60 |
| 4. Full Layout | `M.full`, `M2.full` | 61 | 50 |
| 5. Closest lines | `M.closest`, `M2.closest` | 61 | 56 |
| 6. Fading text | `M.fading`, `M2.fading` | 64 | 59 |

Counted by reading the answers, not by the script.

## What is settled

- M, with 4 pieces, beats M2 with 10 for this model, in all six sets.
- No way of cutting clearly beats today's cutting.
- No more cutting work for now.
- Any choice that affects answers goes to Sagar first. No rule gets added because one question failed.

## What is open

- **Who writes the answer.** Sagar's idea: keep the finding part, and let a different model write. Being discussed, nothing built.
- If a stronger model writes, 4 against 10 pieces is open again, because 10 lost with this small model only.

## Where things are

| What | Where |
| --- | --- |
| Scores and findings | `RESULTS.md`, Findings 10 to 12 |
| How the model behaves | `BEHAVIORS.md` |
| Decisions | `plan.md` and the end of `JOURNEY.md` |
| Answers that quote real notes | only in the private project folder and on Sagar's Mac, never in this repo |
