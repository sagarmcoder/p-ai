# Score history

Every run of `python evals/run.py "what changed"` adds one line at the bottom.

- **Compare only lines with the same Questions value.** More or harder questions change the score.
- **Accuracy:** correct answers out of all questions.
- **Points:** +1 for correct, 0 for a wrong "I don't know", -1 for a wrong answer.
- **Note found:** every needed note was in the top 4 results. **Ranked first:** the top result was a needed note.
- **Answered:** correct, out of the questions the notes can answer. **Said don't know:** correct, out of the ones they can't.
- **Clear source:** every label in the answer points to exactly one result, from a needed note.
- **Search** and **Writing:** average seconds per question.

| Date | Version | Code | Questions | Models | Accuracy | Points | Note found | Ranked first | Answered | Said don't know | Wrong answers | Clear source | Search | Writing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2027-01-01 22:06 | First test, 12 notes | 643c693 | first 20, v1 | bge-m3, gemma3:4b | 17/20 (85%) | 15/20 | 15/15 | not measured | 14/15 | 3/5 | 2 | not measured | not measured | not measured |
