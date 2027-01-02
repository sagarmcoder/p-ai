# P_AI results and evidence

The findings worth showing, each with the real answer behind it. This is the source for the final README. All notes and people quoted here are made up. Finding 8 is from Sagar's real notes, so it has scores only. Every answer is from gemma3:4b on Sagar's Mac, January 1, 2027.

## Scores

57 questions over 56 notes. Corrected after reading every answer.

| Version | What changed | Correct | Right note first | Writing time |
| --- | --- | --- | --- | --- |
| Baseline | Chunks cut at 700 characters | 46 (81%) | 39 of 44 | 3.7 s |
| A | The model reads whole chunks | 47 (82%) | 39 of 44 | 3.9 s |
| B | A, plus notes are read by their layout | **50 (88%)** | **44 of 44** | 5.1 s |
| C | B, plus five answering steps | 50 (88%) | 44 of 44 | 8.4 s |

B leads the baseline by four questions. That's promising, not proof. C printed 51, but reading the answers brings it to 50, the same as B, and it takes 65% longer to write. The 26 locked questions haven't been used.

## Finding 1: the answer was there, but our code cut it off

**Question 15:** "When do I need to order the herb seeds?"

> Note: "I need to order the seeds by February 20"

| Version | Answer |
| --- | --- |
| Baseline | "I don't know based on the provided documents." |
| A | "I need to order the seeds by February 20 [0]." |

**Decision:** send whole chunks. The same change fixed questions 30 and 31. **Cost:** with more text to read, A also broke 49 and 54.

## Finding 2: the layout of a note carries meaning

**Question 51:** "How old is Arun?" The notes don't say.

> Dad - turns 61 in November
> Arun - allergic to shellfish

| Version | Answer |
| --- | --- |
| Baseline and A | "Dad - turns 61 in November [0]" |
| B | "Arun - allergic to shellfish [1]. I don't know how old Arun is based on the provided documents." |

**Question 44:** "When do I have to pay the parking fine?" It sits in a note titled "ideas for summer".

| Version | Answer |
| --- | --- |
| Baseline and A | "Rent is 1,350, due on the 1st [0]." |
| B | "You have to pay the parking fine before the 14th [1]." |

**Decision:** split notes where the writer left two blank lines, keep the title on every piece, and tell the model how to read arrows, bold and lines. This was Sagar's idea, from how they write their own notes.

## Finding 3: a right answer can come from wrong reasoning

**Question 54:** "Which pack of running socks is cheaper per pair?" 3 pairs cost 18 (6 each), and 6 pairs cost 30 (5 each).

| Version | Answer | Problem |
| --- | --- | --- |
| Baseline | "...18, which is 9 per pair... 30, which is 5 per pair. Therefore, the 6 pack is cheaper" | Right answer, wrong sum. 18 ÷ 3 is 6, not 9 |
| B | "...costs 18... costs 30. Therefore, the 3 pack is cheaper per pair." | Compared totals, never divided |

**Lesson:** the score alone hides this. Reading the answers showed it.

## Still wrong in every version

**Question 19:** "When is Leo's birthday?" The note gives Mom's birthday, and only a gift for Leo. All three answered "Leo's birthday is April 27 [0]." Questions 38 and 40 fail the same way: a true fact given to the wrong person or thing.

## A new mistake that B made

**Question 49:** "When is Rita off?" B said "Rita is off on Friday [1]." The notes say that Rita *starts* June 1, and that *Farah* is off next week. "Friday" appears in the note's title, "work stuff friday". That's our suspicion, and `evals/explain.py 49` tests it.

**Question 57:** "Do I have more in my emergency fund or in my car savings?" Baseline and A answered firmly and wrongly: "more in your emergency fund". B listed 3,200 and 4,500 and stopped. Our guess is that the legend's rule, "only state a fact if a note says it", made B avoid comparing. If C doesn't fix it, test a rule that allows comparing and adding numbers.

## Finding 4: thinking in steps moved the mistakes, it didn't remove them

| | Questions |
| --- | --- |
| C fixed | 27 (only just), 40, 49 |
| C broke | 17, 39, 55 |
| Still wrong | 19, 38, 54, 57 |

- **Fixed, 40:** "When is the next oil change for my bike?" C said "I don't know" instead of using the car's 94,000 km.
- **Broken, 55:** "Is my rent higher now than it was in my old apartment?" B compared 1,350 and 1,180 correctly. C said "I don't know".
- **Still wrong, 19:** "Leo's birthday is on April 27 [0]."

**Decision:** keep B as the base. C costs more time for the same score.

## Finding 5: code checks were the biggest jump so far

The 20 hard questions, January 1, 2027. These are mostly questions that went wrong before, so scores are low on purpose. Don't compare them with the 57-question scores.

| | Baseline | A | B | C | DE |
| --- | --- | --- | --- | --- | --- |
| Correct, of 20 | 9 | 10 | 13 | 14 | **18** |
| Wrong answers | 9 | 10 | 6 | 4 | **1** |
| Said "I don't know" correctly, of 8 | 3 | 2 | 4 | 5 | **8** |
| Writing time | 4.2 s | 4.2 s | 5.6 s | 10.0 s | 3.8 s |

- **Fixed, compared with B:** 19 (Leo), 38, 40, 49, 54 and 57.
- **Broke, 33:** "How much do my phone and internet cost together?" The code said 160 instead of 115. The phone bill is in two notes and was added twice. Fixed in code since, not rerun yet.
- **Still wrong, 27:** it said 95 a month, then "I don't know".
- **Careful:** the code was written after seeing these mistakes, so this score is flattering. The locked questions will show if it holds up. These are the script's own grades.

## Finding 6: loose rules plus code got all 20 hard questions

| | B | C | DE | M | MC |
| --- | --- | --- | --- | --- | --- |
| Strict rules in the prompt | yes | yes, plus steps | yes | no | no |
| Code checks and math | no | no | yes | no | yes |
| Correct, of 20 | 13 | 14 | 18 | 15 | **20** |
| Wrong answers | 6 | 4 | 1 | 5 | **0** |
| Writing time | 5.6 s | 10.0 s | 3.8 s | 2.6 s | 4.7 s |

- **Sagar's loose rules beat the strict ones:** M got 15 against 13 for B, in half the time. It fixed 27 and 49 and broke nothing in this set.
- **The code fixed the rest:** M still got 19, 38, 40, 54 and 57 wrong. All five are questions about whose fact it is, or math.
- **Part of the gain from DE to MC is the phone bill fix (33),** not the loose rules. 27 is the one the rules fixed.
- **Careful:** we've worked on these 20 questions all evening. 20 of 20 means the known mistakes are fixed, not that P_AI is always right.

## Finding 7: 56 of 57, and why we don't trust it yet

| | Baseline | A | B | C | DE |
| --- | --- | --- | --- | --- | --- |
| Correct, of 57 (script's grades) | 46 | 47 | 50 | 51 | **56** |
| Wrong answers | 9 | 10 | 6 | 4 | **0** |
| Said "I don't know" correctly, of 13 | 8 | 7 | 9 | 10 | **13** |
| Writing time | 3.7 s | 3.8 s | 5.1 s | 8.4 s | 4.3 s |

The only miss is 27. But the code was written after reading the mistakes on these same questions, and 48 of the 56 notes are short lists in one style. This is where **overfitting** hides. The mixed test has tables, a transcript, lecture notes, an error log, a journal, an email, a policy, a checklist and a note full of typos.

## Finding 8: on real notes, the code around the model was the bigger problem

First test on Sagar's own 13 notes, with 40 questions (32 the notes answer, 8 they don't). Jan 2, 2027, on the Mac.

**DE: 34 of 40, no wrong answers, and "I don't know" on all 8 it couldn't know.** All 6 misses were "I don't know" when the notes had the answer.

| Cause | Questions | What happened |
| --- | --- | --- |
| Our hardcoded rules | 13, 18 | 13: the check threw away a useful answer over a number that was only in a note's name. 18: two bold lines in a row were both read as titles, and only the second was kept. |
| Search | 17, 32 | The model gets the 4 closest pieces. The line with the answer was ranked 9th and 5th. |
| The model | 8, 30 | It had the right piece and still said it didn't know. On 30 it gave the right answer first. |

**MC: 32 of 40 by the script, 33 by hand.** It fixed 30 but lost 21 and 24. It was also marked wrong on 14, because the question accepted one form of a word and not another. It said "I don't know" on all 8 it couldn't know.

| | DE | MC |
| --- | --- | --- |
| Right (script) | 34/40 | 32/40 |
| Wrong answers | 0 | 1, by the grading gap on 14 |
| Right note found | 31/32 | 31/32 |
| Clear source | 17/32 | 16/32 |
| Writing time | 9.2 s | 9.1 s |

- **The two are too close to call.** One or two questions could be chance.
- **The hardcoded check threw out a good answer in both:** 13 in DE, and 24 in MC each time over a number from a note's name.
- **"Never both" didn't fix the contradictions.** MC has that rule and still broke it on several questions. That part points to the small model.

- **Changing the model first would have been the wrong move:** it can't read a line it never gets.
- **Our test hid the search problem.** "Note found" only compared titles, and long notes have many pieces. "Line found" now checks for the line itself.
- **The made-up notes hid it too.** They're short, so the right note nearly always meant the right line.

## Finding 9: more text and a second look didn't beat DE

Same 40 questions on real notes, January 2, 2027. DE2 and MC2 add 10 pieces instead of 4, the bold line fix, and a second look at flagged answers.

| | DE | MC | DE2 | MC2 |
| --- | --- | --- | --- | --- |
| Right (script) | **34** | 32 | 30 | **34** |
| Right, after reading the answers | **34** | 33 | 30 | 33 |
| Wrong answers (script) | **0** | 1 | 3 | 3 |
| Said "I don't know" correctly, of 8 | **8** | **8** | 7 | 7 |
| Exact line found, of 32 | not measured | not measured | 31 | 31 |
| Writing time | 9.2 s | 9.1 s | 17.1 s | 16.7 s |

- **Search is no longer what's failing.** For every question these two missed, the right line was in front of the model. 8 and 17 failed in all four versions. This points to the small model.
- **More text has a price.** DE2 lost 6 and 9, which DE had right, and gave facts for 36 that don't answer it. Writing took almost twice as long.
- **The second look ran 5 times:** it hurt 2 answers, helped 1 and left 2 scores the same. All 3 flags from the fact check were false alarms: a number from a note's name, and a month the note writes in short form. The flag for "answers and also says I don't know" came up twice and did no harm.
- **The math code broke 31 in both.** It read the numbers in "2nd" and "1st" as amounts and said 38 instead of 45. With 4 pieces it got this right.
- **Not separated:** 10 pieces and the bold line fix came together, so we can't say which one fixed 18.
- **The script passed 32 in MC2 by luck.** It named both subjects and never picked one.

## Finding 10: the simplest version did best

Same 40 questions on real notes, January 2, 2027. M and M2 have the loose prompt and no checks or math by code.

| | M | M2 | MC2 |
| --- | --- | --- | --- |
| Pieces of notes it reads | 4 | 10 | 10 |
| Checks and math by our code | no | no | yes |
| Right (script) | 35 | 34 | 34 |
| Right, after reading the answers | **35** | 33 | 33 |
| Wrong or off the question | **0** | 2 | 3 |
| Said "I don't know" correctly, of 8 | **8** | 7 | 7 |
| Exact line found, of 32 | 29 | 31 | 31 |
| Writing time | **4.8 s** | 10.2 s | 16.7 s |

- **Our checks and math added nothing here.** M2 and MC2 differ only in that code, and tie. The model got 31 right by itself, and the math code broke it. The second look fixed 27. MC2 is slower.
- **4 against 10 pieces, with everything else the same:** by hand, 10 fixed 13 and broke 20, 27 and 35. It found two more of the exact lines, but brought in more unrelated text.
- **What still fails in M:** in 17 and 32 the line never reached the model. In 8 and 13 it gave the right facts and then said "I don't know". In 21 it had the line and used another one.
- **Careful:** DE got 34, so one or two questions could be chance. On the made-up hard questions, M got 15 and MC 20. DE and MC also ran before the bold line fix, which is what gained M question 18.
- **Two script grades changed by hand:** 14 in M is right in other words, and 32 is right in none of the three.
- **"Exact line found" is off by at least one:** 22 counts as not found, but every version answers it correctly.

## Finding 11: for M, cutting and search mostly swap one mistake for another

January 2, 2027. Six sets, each adding one thing to the one before. Same model and prompt, with 4 pieces of notes. All code was locked before the first run.

| Set | Real 40, after reading | Missed | Wrong | Real 40, script | Mixed 30 | Writing time |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Today's cutting | 35 | 5 | 0 | 35 | 27 | 4.8 s |
| 2. Basic Layout | 35 | 3 | 2 | 34 | 27 | 5.2 s |
| 3. Line search | 35 | 1 | 4 | 35 | 28 | 7.4 s |
| 4. Full Layout | 33 | 2 | 5 | 32 | 28 | 6.7 s |
| 5. Closest lines | 33 | 6 | 1 | 33 | 28 | 11.7 s |
| 6. Fading text | **36** | 4 | 0 | 34 | 28 | 12.6 s |

- **By the rule set before the run, sets 1 and 6 tie,** because one question is not a real lead. Today's cutting is simpler and more than twice as fast. Nothing is decided until M2 is in.
- **Every step fixed some questions and broke others.** Going from set 5 to set 6 fixed five and broke two, from one extra line. Changes that small moving that many answers means much of the difference is chance.
- **Most failures had the right line.** Over all six sets there were 33 failures on the real questions, and in 20 of them the line that holds the answer was in front of the model. In 11 it wasn't. The other 2 were invented answers to a question the notes don't answer.
- **One line was never found,** not even by Line search.
- **The mixed questions are too easy to separate the sets.** Only one changed. The two wrong ones are the same in every set, and both are the model confusing who or what a fact is about.
- **Script grades changed by hand:** 14 is right in five sets and 16 in two, in other words. 32 passed in three sets without the right answer, as in Finding 10.
- **Times are rough.** The Mac was short of memory, and one answer took 42 seconds.

## Finding 12: 4 pieces beat 10, whatever the cutting

The same six sets with M2, which reads 10 pieces instead of 4. Right answers out of all 70 questions, after reading them:

| Set | M right | M wrong | M2 right | M2 wrong | M, real 40 and mixed 30 | M2, real 40 and mixed 30 |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Today's cutting | 62 | 2 | 57 | 5 | 35 and 27 | 33 and 24 |
| 2. Basic Layout | 62 | 4 | 60 | 4 | 35 and 27 | 36 and 24 |
| 3. Line search | 63 | 6 | 60 | 7 | 35 and 28 | 35 and 25 |
| 4. Full Layout | 61 | 7 | 50 | 11 | 33 and 28 | 27 and 23 |
| 5. Closest lines | 61 | 3 | 56 | 10 | 33 and 28 | 32 and 24 |
| 6. Fading text | **64** | 2 | 59 | 9 | 36 and 28 | 34 and 25 |

- **M got more right in all six sets, and never more wrong.** It also writes about 1.5 to 2 times as fast. One lead of two questions could be chance, but six out of six points the same way.
- **More text makes this model invent things.** M2 made up a price, a name and sales that never happened. M2 knew when to say "I don't know" less often in four of the sets.
- **On the mixed notes it fails easy questions it got right with 4 pieces:** where the umbrella is, whether 40 or 25 is more, and what 20 + 15 + 10 makes.
- **Full Layout is the weakest set for both.** Part of the reason is in Finding 13.
- **Fading text beat Closest lines for both M and M2,** by 3 questions each. It never clearly beat today's cutting.
- **Line search puts the right note first more often on the mixed notes:** 26 of 28 against 22. The score barely moved, because the model already got those right.
- **The script isn't good enough for small gaps.** Reading the answers changed its grade on several questions in most sets, in both directions. It can't tell "40 against 25, so the project is worth more" from the right answer.

## Finding 13: finding works, writing is what fails

January 2, 2027. All 840 answers of the six sets, read next to the exact text the model was given. The two phases are scored apart, on the 60 questions the notes can answer.

| | M, 4 pieces | M2, 10 pieces |
| --- | --- | --- |
| The right line was found | 57 to 59 | 58 to 60 |
| Found, and then answered right | 53 to 56 | 44 to 53 |

- **17 of the 125 failures come from finding.** The other 108 happened with the right line in front of the model, or on questions the notes can't answer.
- **The biggest kinds of failure:** saying something the notes don't say (36), only "I don't know" with the line there (21), mixing lines or notes (19), and the right facts followed by "I don't know" (18).
- **Extra text hurts sums and comparisons most:** 31 of 36 right with 4 pieces, 17 of 36 with 10.
- **Its tone says nothing.** Most wrong answers sound as sure as the right ones.
- **Why Full Layout is weakest, seen in the text it was given:** it took one bold line for a heading, and repeated it above many pieces that had nothing to do with it. Closest lines and Fading text were built on top of it, so they carry the same flaw.
- **Limits:** 70 questions, one person's notes, graded by reading. The failure kinds are Claude's judgement.

## Mistakes in the test itself

Four of our own grading decisions were wrong, and were found by reading the answers: two good refusals marked wrong, one unfinished comparison marked right, and one unfair question, now removed.

## The final README, on one screen

1. One line on what P_AI is, and a short recording.
2. The scores table above.
3. Findings 1 and 2, as before-and-after answers.
4. What it still gets wrong.
5. How to run it with one command.

Credit: a LinkedIn post about a similar app gave us the ideas of quote checking and hybrid search, if we end up using them.
