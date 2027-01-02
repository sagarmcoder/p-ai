# What we notice about the model

A running log of how P_AI behaves and why we think so. Add to it after every test. Nothing here is thrown away, even when a guess turns out wrong.

**How sure we are:**
- **Seen:** it's in the real answers.
- **Guess:** our explanation, not tested.
- **Tested:** we changed one thing and the behaviour changed.

**What this can and can't tell us.** Reading answers and looking for patterns is called **error analysis**. It shows what the model does and what sets it off. It doesn't show what happens inside the model. That's a separate field called **interpretability**.

Source: 57 practice questions with baseline, A and B, gemma3:4b, January 1, 2027. All notes are made up.

## The behaviours

### 1. It grabs the nearest fact, even when it's about someone else
- **Seen:** 18, 19, 38, 40, 44, 49, 51
- **Example, 19:** the note says "Mom... Birthday April 27" and "Leo - headlamp". All three versions said "Leo's birthday is April 27 [0]."
- **Guess:** the right kind of fact (a date, a breed, a mileage) pulls harder than who it belongs to.
- **What helped:** B fixed 18, 44 and 51. 19, 38, 40 and 49 remain.
- **Names:** attribution error, entity linking.

### 2. It mixes topics that sit in the same chunk
- **Seen:** 17, 51
- **Example, 17:** baseline said that Beatriz mentioned Mom's dentist. In the note, those are two separate thoughts with blank lines between them. B didn't make this mistake.
- **Tested:** splitting at blank lines came with the legend in B, so we know B helped, but not which half did it.

### 3. It can commit to a conclusion before looking at its numbers
- **Seen:** 34, 57
- **Example, 57:** "You have more in your emergency fund. The emergency fund is at 3,200, while your car savings are at 4,500."
- **Guess:** it writes one word after another, so an early wrong claim is already on the page when the numbers arrive.
- **Test:** version C makes it write the evidence first.

### 4. It doesn't calculate reliably
- **Seen:** 54 wrong, 33 right
- **Example, 54:** baseline said 18 for 3 pairs "is 9 per pair". It's 6. It still picked the right pack, by luck. A and B compared the totals and never divided.
- **But, 33:** 45 + 70 = 115 was right every time.
- **Guess:** common, easy sums look like things it has seen often. Dividing first and then comparing is two steps.

### 5. It can be firm and wrong, or careful and unfinished
- **Seen:** 57
- **Example:** baseline and A were firm and wrong. B listed both amounts and gave no conclusion.
- **Guess:** our own rule, "only state a fact if a note says it", held B back. A had just as much text as B and stayed firm, so extra context alone doesn't explain it.
- **Names:** calibration, hedging.

### 6. It connects separate notes by itself
- **Seen:** 15, 42 and retired question 58, in B
- **Example, 42:** asked about sleep and coffee, B joined "bad sleep → coffee" from one note with the sleep talk from another.
- **Example, 15:** asked when to order herb seeds, B added that Priya is the one to call, from a different note about seeds.
- **Good and bad:** this is the point of an assistant, but it should say "these seem related" instead of mixing them in.

### 7. It shares more than you asked for
- **Seen:** 14 in A and B; 15, 30, 42 and 43 in B
- **Example, 43:** "Priya is away till Wednesday. The next garden club meeting is March 8 at Priya's house."
- **Guess:** smaller pieces from more notes, plus "they may connect" in the legend, invite it.

### 8. It adds a cause that the note doesn't give
- **Seen:** A, on retired question 58
- **Example:** it said coffee "can cause you to lie awake". The note only says that half of it is still in your body after six hours.

### 9. It reads a title as a fact
- **Seen:** 49 in B
- **Example:** "Rita is off on Friday." The title is "work stuff friday".
- **Guess:** B puts the title on every piece. `evals/explain.py 49` tests this.

### 10. It contradicts itself
- **Seen:** 27 in B
- **Example:** "Your internet goes up to 95 a month. I don't know based on the provided documents."
- **Also:** the baseline did this on the earlier test, then answered correctly on the newer one. Small changes around the question can flip an answer. That's called **brittleness**.

### 11. Its source labels can't be trusted
- **Seen:** nearly everywhere
- **Example, 2:** it cites `[6]`, which is the number of the task in the list, not a source.
- **Example, 33:** it cites `[0], [0]`. Both are right, but nobody can tell which note each one means.
- **Example, 49:** A wrote `[index=2]`, copying our instruction's word.
- **Cause:** our labels restart at 0 in each note, so many pieces share one.

### 12. It copies instead of answering
- **Seen:** 10, 13, 23, 25, 26, 53
- **Example, 52:** asked "what did Omar say I should sell?", B wrote "Omar said I should sell...", as if it were Sagar.
- **Good side:** copied text is usually faithful to the note.

### 13. A checking step can make it too careful
- **Seen:** 55 and 57 in C
- **Example, 55:** it said "I don't know" about rent, although both amounts were in the notes and B compared them correctly.
- **Cause of 57, confirmed from its steps:** it wrote "Enough: no", then worked out "$3,200 and $4,500, therefore more in my car savings". Our own code throws away any answer after a "no", so the right answer was lost. That's a flaw in C's design, not only the model.
- **Cause of 55:** it copied only the new rent, 1,350, and never the old one, so it had nothing to compare.
- **Related, 54:** it copied the right prices, then wrote "Work: None" and never divided.

### 14. Checking itself doesn't catch a wrong person
- **Seen:** 19 and 38 in C
- **Example, 38:** "Sam's dog, Biscuit, is a beagle." It invented that Sam owns Biscuit.
- **Lesson:** the same model that made the mistake also approved it. That's why version DE uses code to check.
- **Its steps for 19:** it copied Mom's line and Leo's line together as one quote, then said that was enough.

### 15. It speaks as if it were you
- **Seen:** C, in 3, 4, 5, 6, 39 and 41
- **Example, 5:** "I am staying at the Harbour Inn."
- **Guess:** the steps talk about the notes, which are written as "I".

### 16. More text makes it wander
- **Seen:** real notes, 5, 6, 9 and 36 in DE2
- **Example:** asked one simple question, it brought in facts from an unrelated note and tried to connect them.
- **Guess:** with 10 pieces instead of 4, most of what it reads has nothing to do with the question.

### 17. A nudge can talk it out of a right answer
- **Seen:** real notes, 18 and 24 in DE2
- **What happened:** the first answer was right. Our check raised a false alarm, and the model switched to "I don't know". In MC2 it kept its answer on 24.
- **Lesson:** feedback that is often wrong is worse than none.

### 18. Small changes around a line flip its answer

With the same question and the right line in front of it each time, it answers in one set and says "I don't know" in the next. In the six-set test on real notes, 20 of 33 failures had the right line. So a one-question change in the score says little about the change we made.

### 19. With more text, it makes up facts and credits your notes

Asked for a price that isn't in the notes, it gave one and said "based on the provided notes". This happened with 10 pieces of notes and not with 4, on the same question.

## The real issue, and what research says

P_AI matches words, but it's weak at checking that a fact belongs to who was asked. Search finds the right note, then a small model grabs the nearest fact that fits.

- **Distracting passages:** text on a related topic without the answer. In one study, adding a hard one cost 6 to 11 points of accuracy. Llama 3B fell from 82.6 to 71.5, and Llama 70B from 81.1 to 75.2. Smaller models suffered more, but big ones weren't immune. [The Distracting Effect](https://arxiv.org/html/2505.06914v1)
- **Sufficient context:** does the text really hold the answer? Google's study found that smaller models, Gemma 2 among them, often make things up or refuse even when it does. [Sufficient Context](https://arxiv.org/abs/2411.06037)
- **Scoring:** OpenAI suggests punishing confident mistakes more than uncertainty, with partial credit for being unsure. This is close to Sagar's idea. [Why language models hallucinate](https://openai.com/index/why-language-models-hallucinate/)

- **Self-correction:** asking a model to fix its own answer without outside feedback often doesn't help, and can make it worse. [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798)
- **Small models and self-correction:** models up to 13B improved clearly when a strong checker told them when to correct, and less when they judged that themselves. [Small Language Models Need Strong Verifiers](https://arxiv.org/abs/2404.17140)

These studies used other models and questions, so they support our reading but don't prove it for P_AI.

## The concepts, in plain words

| Concept | Meaning | Our example |
| --- | --- | --- |
| Error analysis | Reading wrong answers and sorting them by cause | This file |
| Interpretability | Studying what happens inside a model | We don't do this |
| Attribution error | A true fact given to the wrong owner | Leo's birthday |
| Early commitment | Writing the conclusion before the evidence | 900 is bigger than 1,400 |
| Calibration | Sounding as sure as you are right | Firm and wrong on 57 |
| Hedging | Giving the facts but no conclusion | B on 57 |
| Over-refusal | Saying "I don't know" when the answer is there | C on 55 |
| Brittleness | A small change flips the answer | 27, right, then wrong, then right |
| Faithfulness | Saying only what the source says | B on the sleep talk |
| Extractive answer | Copying the note's words | "Too sour = grind finer" |
| Token | A small piece of text, which is how the model sees everything, numbers too | 18 ÷ 3 became 9 |
| Tool use, function calling | The model asks code to do a job | Math, later |
| Routing, intent classification | Deciding what kind of question it is | Sagar's skills table |
| Self-check | The model judges its own answer | Step 3 of C, which missed Leo |
| Self-correction, self-refine | The model gets its draft back and writes a better one. Nothing is learned | The second look in DE2 and MC2 |
| Backpropagation | In training: work out how much each weight caused the mistake, then nudge it | We don't do this |
| Fine-tuning | Training an existing model a bit more on your examples. Changes its weights | Not now |
| Trade-off | Gaining one thing and paying with another | C is more careful, but slower |
| Noise | A difference too small to trust | A one-question lead |
| Seed | A number that makes randomness repeatable: same seed, same order | `--seed 7` rearranges the notes the same way each time |
| Synthetic data | Made-up data | Our 66 test notes |
| Training and testing | Training changes the model. Testing only measures it | We only test |
| Distracting passage | Related text that doesn't hold the answer | Mom's birthday, when asked about Leo |
| In-context learning | Teaching with examples in the prompt, without training | Version EX |
| Guardrail | A safety check around the model | Version DE |
| Hardcoding, heuristics | Hand-written rules that fit only the cases you thought of | "The line starts with Mom" |

## Every answer, checked

| Result | Questions |
| --- | --- |
| Baseline, A and B: right in all three | 1 to 14, 16, 17, 20 to 26, 28, 29, 32, 33, 35, 36, 39, 41 to 43, 45 to 48, 50, 52, 53, 55, 56, and 37 |
| Fixed by A, still right in B | 15, 30, 31 |
| Fixed by B | 18, 34, 44, 51 |
| Right in the baseline, then broken | 27 (B), 49 (A and B), 54 (A and B) |
| Wrong in all three | 19, 38, 40, 57 |

**Version C:** it printed 51. 4 was right but marked wrong, 54 listed prices without answering, and 17 gave Mom's Tuesday as Sagar's appointment before saying "I don't know". That makes 50. 27 passed, but the sentence is muddled.

Right doesn't mean perfect. In 28, the baseline also gave Sagar a job that was Jonas's. In 2, every version cites a source that doesn't exist. In 54, the baseline's sum was wrong.

## Questions we want to answer

| Idea | How we'd test it | Status |
| --- | --- | --- |
| Do five steps fix 19, 34, 38, 40, 49 and 57? | Version C | Tested: fixed 40 and 49, kept 34, not 19, 38 or 57 |
| Can code catch a fact about the wrong person? | Version DE: the source line must be about who was asked about | Tested on 20 hard questions: 8 of 8 unanswerable ones right, B had 4 |
| Did "friday" in the title cause 49? | `explain.py 49` | Ready |
| Which half of B helped: splitting, or the written rules? | Two versions, one with each half | Idea |
| Does a rule that allows working with numbers fix 57? | Add one line to the legend | C didn't fix it, so still open |
| Should code do the math instead of the model? | Version DE: the model copies the numbers, code compares or adds | Tested: 54 and 57 fixed. 33 broke because one bill was counted twice |
| Does "say when two things only seem related" stop oversharing? | Add one line, then count extra facts | Idea |
| Do unique labels fix the sources? | Number the pieces 1 to 4 | Planned |
| Does a stronger model do all this without our rules? | Version Q, qwen3.5:4b | Built, needs disk space |
| Do strict rules make it doubt right answers, as in 27? | Version M: three loose rules | Tested: 27 and 49 fixed, 15 of 20 against 13 |
| Do solved examples teach it, without rules? | Version EX | Built, waiting for the Mac run |

### Sagar's idea: sort questions by the skill they need

| Skill | Example | Who should do it |
| --- | --- | --- |
| Look up | When is my lease up? | Model |
| Whose is it? | When is Leo's birthday? | Model, then code checks the name |
| Arithmetic: add, subtract, multiply, divide | Price per pair | Code |
| Compare and sort | Which trip costs more? | Code |
| Dates | What's due this week? | Code |
| Count | How many trips have I planned? | Code |
| Negation | What should I *not* buy Maya? | Model |
| Connect | What links my sleep and coffee? | Model, saying "seems related" |
| Not in the notes | What's my wifi password? | Model, then code checks |

Handing work to code is called **tool use** or **function calling**. The model picks the numbers and the operation, and code works out the result. Deciding which skill a question needs is called **routing** or **intent classification**.
