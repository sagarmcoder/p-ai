# P_AI plan

> ⭐ **Our rule:** build every change from habits most people share, check it on made-up notes, and lock it before we look at any scores.

Written January 1, 2027, and added to since. "You" is Sagar. Newest decisions are at the end. Real notes are never quoted here.

## Where we are

**P_AI answers questions from Sagar's real notes, on their Mac, for free.** The first real question came back right, with its source.

That is **one real question, and it was right**. It shows the parts are connected. It doesn't show how good P_AI is, so we then built a test. On January 2, 2027, version DE got **34 of 40** on your real notes with no wrong answers, and 56 of 57 on made-up ones. Details are in `RESULTS.md`.

| Part | Today |
| --- | --- |
| Reading Markdown notes | Works, 13 notes loaded |
| Searching by meaning | Works, tried on one real question |
| Writing an answer with a source | Works, tried on one real question |
| Saying "I don't know" | Worked once, on a made-up note |
| Noticing deleted notes | Not built |
| Filling the folder from Apple Notes | Not built, you export by hand |
| Chat screen, voice, calendar | Not built |
| Running on AWS | The old code is still there, switched off and untested |

**Saved:** tonight's code is on GitHub, in [pull request 2](https://github.com/sagarmcoder/p-ai/pull/2).

## How it works

1. You run a sync. P_AI reads every `.md` file in `~/Documents/P_AI-notes`.
2. It cuts each note into pieces called **chunks**.
3. **bge-m3** turns each chunk into 1,024 numbers that stand for its meaning, called an **embedding**.
4. Postgres, running in Docker, stores the chunks and their numbers.
5. You ask a question, and it becomes numbers too. Postgres finds the four closest chunks.
6. **gemma3:4b** writes an answer using only those chunks.

This pattern is called **RAG**, retrieval-augmented generation: find first, then write.

| File | Its job |
| --- | --- |
| `app/main.py` | Starts the app and connects the addresses |
| `app/config.py` | Settings, including the Mac or AWS switch |
| `app/routers/notes.py` | Reads your notes folder |
| `app/routers/query.py` | Takes a question and returns an answer |
| `app/services/chunker.py` | Cuts notes into chunks |
| `app/services/embeddings.py` | Gets the numbers for a piece of text |
| `app/services/retriever.py` | Finds the closest chunks |
| `app/services/generator.py` | Builds the prompt and gets the answer |
| `app/services/local_models.py` | Talks to the models on your Mac |

## What we did

| When | What | Who |
| --- | --- | --- |
| Dec 30 | Checked the old code. Search returned the first chunks saved, not the closest. Fixed it with three tests, in [pull request 2](https://github.com/sagarmcoder/p-ai/pull/2) | Claude |
| Jan 1 | Installed the tools, started Postgres in Docker and made the branch `build/local-notes` | Sagar |
| Jan 1 | Fix 1: listed the missing PDF package, so a fresh install starts | Sagar |
| Jan 1 | Fix 2: turned on vector support before creating the tables | Sagar |
| Jan 1 | Added `local_models.py` and the `USE_LOCAL` switch, so no AWS is used | Sagar |
| Jan 1 | Added `/notes/sync`, loaded 13 notes and asked the first real question | Sagar |

Claude wrote the snippets, and Sagar placed and ran them.

## What the first real answer taught us

The answer was right, but the output shows four things to improve:

1. **Two different notes can share the label `[0]`.** The label is the chunk's position inside its own note, and three of the four chunks were number 0. With a longer answer, you couldn't tell which note it means.
2. **Long chunks are cut before the model sees them.** Chunks can be about 1,200 characters, but only 700 are sent. Two of the four ended in "…", which is that cut.
3. **It always sends four chunks, even unrelated ones.** Only one was needed here. Extra text can distract a small model.
4. **The first sync was slow.** It took minutes for 13 notes. We haven't measured why. It also redoes every note each time, even if nothing changed.

## Decisions and why

| Decision | Why | What we gave up |
| --- | --- | --- |
| Build P_AI as your personal assistant, and park the other ideas | It was the original goal, and you can test it on yourself | Alberta health and the other ideas, for now |
| Your notes first. Messages, calendar and voice later | One source done well beats four half done | The more exciting features come later |
| One folder of Markdown files as the way in | Anything that can write a text file can feed it, so P_AI only learns one format | Pictures and attachments |
| Search plus a model, and no training | A new note works as soon as it's synced, and answers can show a source | Nothing we need today |
| Free models on the Mac while building | No cost, and your notes stay on your Mac | Speed, and the quality of larger models |
| bge-m3 for search | Free, and its 1,024 numbers fit the database as it was | We haven't compared it with others |
| gemma3:4b for answers | Small enough for your Mac's free space | We haven't compared it with others |
| Postgres with pgvector | The project already used it. It keeps notes and vectors together, and runs on AWS or Google Cloud too | The speed of a specialist vector database, which 13 notes don't need |
| Test D and E together as one version | They fix different questions, and the report shows which one acted, so small separate runs add little. Sagar's call | A fully separate score for each |
| Try the 20 hard questions before a full run | Waiting for 57 answers after every change is slow | The quick score can't be compared with the 57-question one |
| Judge P_AI on Sagar's real notes, on the Mac only | Made-up notes can't show how it does on the real ones. The repo stays public, and the notes never enter it | Claude can't see the notes or answers unless Sagar shares them |
| Add 10 very different notes and 30 questions | Sagar noticed the test had no variety. 48 of 56 notes were short lists of about 60 words or less | More to maintain |
| Three loose rules instead of the strict legend | Sagar's call. 15 of 20 against 13, in half the time, and no more "95 a month. I don't know" | The warning about arrows and causes. Watch question 42 |
| Code checks are a safety net, not the brain | Sagar pointed out that rules like "the line starts with Mom" are close to hardcoding. They only fit notes written that way. A better prompt or model comes first | A quick score gain from rules |
| Code checks the facts, not the model | In C, the model approved its own mistake about Leo | Code can also reject a right answer, so we watch for lost ones |
| Python backend, TypeScript screen | Python suits AI work, and the screen is where you want to learn TypeScript | One language for everything |
| Score on made-up notes first | Nothing private goes to Claude or GitHub, and anyone can rerun the test | It doesn't prove P_AI handles your real notes |
| Test quote checking and hybrid search, and credit the idea | Seen in a LinkedIn post about a similar app over GitLab's handbook. We keep each one only if our score improves | More steps per answer |
| Answer in five steps instead of one jump | The model wrote a wrong conclusion before looking at its own numbers | Slower answers, and more instructions for a small model |
| Test the 700-character fix, the legend and the procedure as separate versions | If they change at once, we can't tell which one moved the score | More runs |
| The legend says "related", not "causes" | Sagar's notes are open-ended, and P_AI shouldn't invent a stronger link than the note has | Some answers will sound less certain |
| Fix reading before search | Search was 30 out of 30, and the answers weren't | Hybrid search waits |
| Keep P_AI to your notes only, not general knowledge | An older prompt idea allowed both. With a small model that already makes things up, it would be harder to trust | It can't answer general questions |
| Keep the repo public | GitHub runs our tests for free on public repos, and the test notes are made up | Anyone can see unfinished work, so passwords and real notes must never go in |
| Retire question 58 | It expected "I don't know", but another note gave a fair reason. The test was wrong, not P_AI | One question fewer |
| Keep old test questions switched on, and add new ones with a higher set version | Scores only compare when the questions are the same | The test takes longer as it grows |
| Every ground truth carries a quote from its note | The person writing the test can be wrong too, so the proof is there to check | A little more work per question |
| Practice and locked questions | If we tune until practice looks good, the locked ones show whether it really improved | Fewer questions to learn from |
| A wrong answer costs a point, and a wrong "I don't know" doesn't | A confident wrong answer is the worst thing an assistant can do | One more number to explain |
| GitHub files keep the details instead of short summaries | A summary written in advance can drop the one detail you ask about later | More text to store and search |
| You place every snippet | You understand the wiring and can explain it | Some speed |
| AWS later, with Google Cloud possible after | You chose AWS. The `USE_LOCAL` switch shows that models can be swapped | Nothing yet |

## Next steps

My suggested order. Each step ends with something you can see working.

### 1. Save the work

- [x] Commit tonight's code and push it to GitHub. Your notes and `.env` stay out of it.
- [ ] Review pull request 2. Your branch already contains that fix.
- [x] Keep the repo public (decided January 1, 2027).

**Done when:** a broken laptop wouldn't cost you the work.

### 2. Get a score

- [x] Write 20 questions with the right answers, including 5 the notes can't answer. They use 12 made-up notes, so they're safe in a public repo.
- [x] Write a small script that asks all 20 and counts two things: did search find the right note, and was the answer right? Run it with `python evals/run.py "what changed"`.
- [x] Run it on your Mac and record the first score. The **baseline** is 17 out of 20 (January 1, 2027): search 15/15, answers 14/15, "I don't know" 3/5. Two wrong answers were made up, and one was lost to the 700-character cut.
- [x] Build a bigger test: 49 made-up notes, 40 practice questions and 20 locked ones, with the ground truth beside each answer and a history of every run.
- [x] Run the 40 practice questions on the current version: **31 out of 40 (78%)**. Every later version is compared with this.
- [ ] Record the locked score too.
- [ ] Later, add private questions about your real notes, kept only on your Mac.

**Done when:** you can say "18 out of 20" instead of "it seems good".

### What the 40-question baseline showed

Search found the right note first for all 30 answerable questions. So the problems come after search.

| Cause | Questions | Fix |
| --- | --- | --- |
| Our 700-character cut hid the answer | 15, 30, 31 | Send whole chunks |
| The model used a true fact about the wrong person or thing | 19, 38, 40 | Clearer rules with examples in the prompt, then checking |
| It didn't say "I don't know" when it should | 37 | Same |
| It gave the right answer, then said "I don't know" | 27 | Same |
| It had both numbers and picked the smaller as bigger | 34 | Try a stronger model |

Our test also made two mistakes. It failed 20, which was a correct refusal in other words, and passed 34, which was wrong. They cancel out, so the hand-checked score is also 31. Question 28 passed too, but it gave Sagar a task that belonged to someone else. Only 1 of 30 answers had a clear source.

### 3. Fix what we saw, one change at a time

- [x] Fix the test's two grading mistakes. Keep checking answers by hand.
- [ ] Send whole chunks to the model.
- [ ] Give every source its own number and note title.
- [ ] **Respect how notes are laid out.** See "How notes are written" below.
- [ ] Add a few examples to the prompt that show when to say "I don't know". This is **in-context learning**, from Sagar's own next-steps list.
- [ ] Compare gemma3:4b with a stronger free model that fits on the Mac.
- [ ] Try **quote checking**: the model copies the line it used, and code checks that the line is in the note and is about the person or thing asked for.
- [ ] Later, try an **LLM judge**: a second model grades the answers. Check it against hand grading first.
- [ ] Later, try **hybrid search**, when GitHub adds names and error codes. Search isn't the weak part today.
- [ ] Run the 40 practice questions after each change, and name the run after the change. Keep the change only if the score holds or goes up.
- [ ] Run the 20 locked questions once, at the end.

**Done when:** you have a before and after score, and can explain what moved it.

#### How notes are written

Sagar's point, January 1, 2027: layout carries meaning. Two blank lines separate topics, the same line or an arrow means connected, and a title may not describe everything under it. Other people write differently.

Today P_AI loses this. It treats one blank line and two the same, so separate topics end up in one chunk. Blank lines that contain spaces, which exported notes can have, aren't seen as breaks at all.

**Principle, from Sagar:** notes are a scattered collection of thoughts that somehow connect. Get the sense of the note first, then answer. Keep connections open unless the note says them in a clear sentence.

**The legend (Sagar said go, January 1, 2027):**

| In the note | How P_AI reads it |
| --- | --- |
| Two or more blank lines | A different thought. Don't assume a connection |
| One blank line | Probably the same topic |
| Same line | Related, and about the same person or thing |
| An arrow | Related somehow. Don't say it causes or leads to something unless the note does |
| Bullets or numbers | Belong with the line above |
| Title or subtitle | A hint about what's under it, not a promise |
| Bold | Stands out to the writer |
| Italic | Tone or style. Read the words normally |
| A full, clear sentence | Take it as written |

**Guard rail:** P_AI may say that two things *seem related*. It may only state a fact if the note says it about that person or thing.

**Example:** if the note says "bad sleep → coffee", P_AI can say you linked them. It can't say coffee causes bad sleep.

**The versions, all on the same new question set (58 practice, 26 locked).** Changing one thing at a time and measuring it is an **ablation study**:

| Version | What changes |
| --- | --- |
| Baseline again | Nothing in P_AI. Only the test changes: messy notes, more comparison questions and fixed grading |
| A | Stop cutting chunks at 700 characters |
| B | A, plus the legend: code handles breaks and titles, and the model gets the rest in its prompt |
| C, later | B, plus the answering procedure below. Built only after the first three are compared |

**The answering procedure, from Sagar's idea:**

1. Who or what is the question about, and what does it want to know?
2. Copy the lines that are about that exact person or thing.
3. Do those lines answer the question? If not, say "I don't know" and stop.
4. Work it out if needed: compare, add or combine.
5. Answer in one or two sentences, with the source.

Only the answer is shown. The steps are saved in the test results, to see which one failed.

- [x] Get Sagar's go on the legend.
- [x] Add messy notes, comparison questions and a fairer grader.
- [x] Build A and B. They're switches, off in the app until they prove themselves.
- [x] Run baseline, A and B on the Mac, and compare. Results are below.
- [ ] Look at how it treats arrows and loose connections in the real results, then decide what to do about them.
- [x] Build C.
- [x] Run C on the Mac. Sagar expected a drop and Claude expected a gain. It tied with B.
- [x] Read C's steps for 17, 19, 38, 39, 54, 55 and 57. Causes are in `BEHAVIORS.md`, number 13 and 14.
- [x] Build D and E as one version, `DE` (Sagar's call): B, plus code that checks whose fact it is, plus code that does the math.
- [x] Run `DE` on the 20 hard questions: 18 right. Baseline 9, A 10, B 13, C 14.
- [x] Fix question 33: the phone bill is in two notes, and the code added it twice (160 instead of 115).
- [x] Two tests (Sagar's call, no strict rules): `M`, loose rules only, got 15 of 20. `MC`, loose rules plus the code from DE, got 20 of 20.
- [x] Run `DE` on all 57: **56 of 57**, no wrong answers, one miss (27).
- [x] Run `MC` on all 57: **54**, two fewer than DE. Missed 1, 41 and 42. Analysis waits until after the test on Sagar's notes (Sagar's call).
- [ ] Run `MC` on the 30 mixed questions, for overfitting (Sagar's worry). 10 new kinds of notes.
- [x] Private test on Sagar's real notes only (`evals/mine.py`, then `run.py --mine`): DE 34 of 40, MC 32. Everything stays in `~/Documents/P_AI-test` on the Mac.
- [x] Claude read 12 of the 13 notes (with Sagar's permission, read only) and wrote 40 questions: 32 the notes can answer and 8 they can't. Sagar picks between these and Ollama's.
- [ ] Free up disk space. Most notes were only in iCloud, and reading them had to download them first.
- [ ] Then the same test with rearranged copies of the notes (`--seed 7`).
- [ ] Parked, to keep it to two tests: run `EX` on the hard questions: B plus four solved examples (in-context learning, from Sagar's November 2025 list). No checks by code.
- `M` is B's note splitting, with three loose rules instead of the full legend (Sagar's idea: "we just need messy rules").
- [ ] Run `Q` on the hard questions: B with qwen3.5:4b (3.3 GB). The Mac has 16 GB of memory but only 5.7 GB of free disk, so clear space first. A 9B model (6.6 GB) doesn't fit yet.
- [ ] Scoring idea from Sagar: firm wrong costs more than unsure. Proposed: right 1, right but unsure 0.5, "I don't know" when the answer was there 0, unsure and wrong -0.5, firm and wrong -1. Add it once we've picked a model.
- [ ] Run the locked questions once, on the winner.
- [ ] Turn the winner on for Sagar's real notes.
- [ ] Later: shorter answers and faster writing. Sagar parked this on January 1, 2027.
- [ ] If comparison questions such as 34 still fail after C, try a stronger model.

#### Results, January 1, 2027

Real answers and the decision behind each change are in `RESULTS.md`, which the final README will be built from.

Everything we notice about how the model behaves, and every idea we haven't tested yet, is in `BEHAVIORS.md`.

Corrected after reading every answer. 57 practice questions, gemma3:4b in every version.

| | Baseline | A: whole chunks | B: A plus legend | C: B plus steps |
| --- | --- | --- | --- | --- |
| Correct | 46 (81%) | 47 (82%) | **50 (88%)** | 50 (88%) |
| Right note ranked first | 39 of 44 | 39 of 44 | 44 of 44 | 44 of 44 |
| Writing time | 3.7 s | 3.9 s | 5.1 s | 8.4 s |

- **A** fixed the three answers lost to the cut. More text also made it slightly worse at stopping.
- **B** fixed four more, got all 8 messy questions right, and made search better.
- **B still fails** when a fact belongs to someone else (19, 38, 40), when a title looks like a fact (49), on price per pair (54), by contradicting itself (27), and by not finishing a comparison (57).
- **C** tied with B. It fixed the bike and Rita, broke two easy refusals and a comparison, and was 65% slower.
- **Decision:** B is the base for the next version. C stays in the test as a switch.
- **Be careful:** four questions is a small lead. Check it with the locked questions before calling it proven.

### 4. Make sync real

- [ ] Skip notes that haven't changed, by comparing a fingerprint of each file, called a **hash**.
- [ ] Remove deleted notes from P_AI.
- [ ] Write the script that copies one Apple Notes folder into the notes folder.

**Done when:** you write a note on your phone and can ask about it after a sync.

### 4b. Add GitHub as a source

Sagar's goal, January 1, 2027: ask "how did we fix this bug?" and have P_AI find the pull request, read the discussion and the code, and explain the fix.

- [ ] **Stage 1, find it:** a read-only script saves one Markdown file per merged pull request: title, description, comments, files changed and a link. Also READMEs and issues. P_AI searches them like any note.
- [ ] **Stage 2, look at the code:** after search finds the right pull request, P_AI fetches its code changes from GitHub and explains them.
- [ ] Add "how did we fix..." questions to the test before building each stage.
- [ ] Start with Sagar's own public repos. Work and client repos need the owner's permission first.

**Done when:** it answers "how did we fix search in P_AI?" correctly, with a link to the pull request.

### 5. Build the chat screen

- [ ] A small React page in TypeScript: ask, read the answer, open the source.
- [ ] A sync button, and follow-up questions that remember the conversation.

**Done when:** you stop needing the terminal to use it.

### 6. Use it for a week

- [ ] Use it daily. Every wrong answer becomes a new test question.

**Done when:** you've used it for seven days and know what it's bad at.

### 7. Make it solid

- [ ] Start everything with one command using Docker.
- [ ] Run the tests automatically on every pull request.
- [ ] Run the full test on GitHub when someone clicks a button, with each version on its own machine. Free while the repo is public.
- [ ] Add a queue and a worker, run two copies of the app, and send fake traffic to see what breaks first.

### 8. Run it on AWS

- [ ] Set a spending alert before starting anything.
- [ ] Replace the old chat models, which look retired.
- [ ] Compare Claude Haiku 5.5, Claude Sonnet 5.6 and Amazon Nova Lite on your 20 questions, using made-up notes if yours are too private.
- [ ] Add a login before putting it anywhere others can reach.

### Later

Voice, calendar, email and reminders, once answers from notes are reliable.

## Your November 2025 plan, compared with today

| November 2025 | Today |
| --- | --- |
| Upload, search, answer and health check | Built |
| Answer only from the notes, or say you don't know | Built, but it fails too often |
| Free model instead of Bedrock | Built, with Ollama |
| Evaluation script, and whether search found the note | Built, and bigger than planned |
| Citations with title and location | Partly. Labels aren't clear yet |
| Check your chunks, in-context learning | Next, in step 3 |
| Document ranking | The right note is already first, so it waits |
| LLM judge | Later in step 3 |
| Saving questions and answers, timing logs | Not built. Useful for the week of real use |
| Docker, automatic tests (CI), a live link | Not built, step 7 and 8 |
| Login and users | Not built. Needed before anyone else can reach it |
| Probability score for answers | Parked. A model can be confident and wrong |
| Reminders and email, speech | Later |

The main changes are notes first instead of PDFs, and the Mac first instead of AWS.

### Use case to keep: the calendar knows dates best

Sagar's idea, January 1, 2027. When the calendar is connected and someone asks "when is Mom's birthday?":

1. Look in the calendar first, because that's where dates are kept up to date.
2. If it's there, answer from it and name the calendar as the source.
3. If it isn't, look in the notes.
4. If they disagree, show both instead of quietly picking one.

This is called **source priority**. It should depend on the question: calendar first for dates, notes first for ideas and plans.

## Your call

1. **Is the order right?** I put the score before the chat screen, so we know what we're improving. If you'd rather see a screen first, step 5 can move up. The risk is polishing something before we know it answers well.
2. **Which 20 questions?** Start with the ones you'd really ask.
3. **Which Apple Notes folder should sync?** One folder named "P_AI" is the safest choice.
4. **May your real notes ever go to AWS?** If not, AWS only gets made-up notes.
5. **What from your vision matters most after notes?** I suggested voice, then calendar.

## AWS, for step 8

Prices in US dollars from AWS's price list on December 30, 2026, for Canada:

| Item | Estimate |
| --- | --- |
| 1,000 questions with Nova Lite | $0.22 |
| 1,000 questions with Claude Haiku 5.5 | $0.44 |
| 1,000 questions with Claude Sonnet 5.6 | $8.80 |
| Smallest RDS database, 20 GB, per month | About $16 |
| Small Lightsail server, 1 GB, per month | About $7 |

The question costs assume 1,500 tokens in and 500 out each.


## Jan 2, 2027: after the first test on real notes

- **Decision: fix our code before trying a stronger model.** 4 of DE's 6 misses on real notes came from our code or search (RESULTS.md, finding 8).
- **Decision: a check may question an answer, but not replace it** (Sagar: "we cannot afford to hardcode here"). When something looks off, the model reads the notes again and its second answer stands. The cost is a slower answer when that happens, and a wrong fact can now get through, so we watch the wrong answers.
- **Decision: 10 pieces of notes instead of 4.** The lines we needed were ranked 5th and 9th. This was chosen after seeing those two, so it needs other questions to confirm it. More text can also distract the model.
- **Fixed:** bold lines in a row are all kept.
- **Decision: don't use Ollama's drafted questions.** They copy a line instead of asking something a person would ask. Questions should pass Sagar's test: what would a good human assistant say?
- **Versions:** DE2 and MC2 are DE and MC with these changes (commit ad7407f). Next: run the better one on the same 40 questions, then on the made-up practice set to see if anything broke, then a stronger model with nothing else changed.
- **Decision: one version with all the changes, not one at a time.** The saved steps show what the second look did on each question, so its effect can still be read on its own. Sagar's go, January 2, 2027, 12:58 AM.
- **Decision: keep the rules only if they earn their place.** They're training wheels for a small model. If a stronger model does as well without them, they go.
- **Decision: the plan, journey, behaviours and results are in the public repo** (Sagar's call), under `docs/`. Anything from real notes, and account details, stays out. The test reports on real notes stay private.
- **Result: DE2 got 30 and MC2 33 (34 by the script), against 34 for DE.** DE stays the best version, and the only one with no wrong answers (RESULTS.md, finding 9).

**Proposed next, waiting for Sagar:**

- [ ] Try a stronger model on the same 40 questions. The right lines now reach the model, so this is the fair moment to test it. The Mac needs free disk space first: it had 3.8 GB before the last run, and qwen3.5:4b takes 3.3 GB.
- [ ] Remove the fact check that looks for names and numbers. Keep only "you answered and also said you don't know".
- [ ] Stop the math code from reading dates as amounts, or remove it if the stronger model doesn't need it.
- [ ] Make question 32 fail unless the answer picks one.
- [ ] Settle on a number of pieces between 4 and 10.
- [ ] When comparing versions, show the real answers side by side and judge more than the score: are the facts right, does it answer the question, is everything in it relevant, and is it clear? (Sagar's feedback, January 2, 2027. The order is Claude's suggestion, not agreed yet.)
- [ ] Suggested, not agreed: use MC2's writing style for the stronger model, with DE's zero wrong answers as the bar.

**Decided by Sagar, January 2, 2027:**

- **No rules written to fix individual missed questions.** They don't carry over to other questions.
- **Real notes may go to a cloud model if needed.** This replaces the limit that they stay on the Mac. They still never go in the public repo.

**On hold:** the "Proposed next" list above, until Sagar agrees on a direction.
- **Sagar decides every choice that affects answers,** before it's built: options, costs and Claude's pick, then a discussion. Going from 4 to 10 pieces wasn't asked, so it's open again.
- **It has to work for other people's notes and at scale,** not only for Sagar's. No setup about someone's writing style.

**Ideas kept for later, from Sagar:** the Meaning way of chunking, for notes without clear breaks, and README files as test notes. The options are explained in `JOURNEY.md`.

**Next, in Sagar's order (January 2, 2027):**

- [x] Run M, M2 and MC2 on the 40 real questions. M got 35, the others 33.
- [x] Write Layout (now `app/services/layout.py`), off by default.
- [ ] Only M and M2 continue (Sagar). Settle those two before any chunking change.
- [ ] Sagar picks what comes next: the mixed notes, Layout or Line search.
- [ ] Add Line search on top and run again.
- [ ] Run the best one on the 30 mixed questions, which no version has seen.

**Agreed plan (Sagar, January 2, 2027), now being split into five sets, see `JOURNEY.md`:** one batch, about an hour, with all code locked before it starts.

| | M (4 pieces) | M2 (10 pieces) |
| --- | --- | --- |
| Today's cutting | real 40 done: 35. Mixed 30 to run | real 40 done: 33. Mixed 30 to run |
| Layout | both sets | both sets |
| Layout plus Line search | both sets | both sets |

- **Keep a change only if** it helps on both sets and adds no wrong answers. One or two questions is a tie, and the simpler version wins a tie.
- [x] Sagar decides the Line search choices: search each line with its title and heading, read its piece, count different pieces.
- [x] Write Basic Layout, Line search and Full Layout, each with its own switch, and check them on made-up notes.
- [x] Sagar decides how Linked pieces fades: both ways are tested, as sets 5 (closest lines) and 6 (fading text).
- [x] Write both, check them the same way, then lock the code.
- [x] Run M's six sets on the Mac (Sagar said go, January 2, 2027). Today's cutting and Fading text tie, see Finding 11 in `RESULTS.md`.
- [x] Run M2's six sets right after. M beats it in every set, see Finding 12.
- [x] Lock everything as tested: commit `4367cde`, described in `CHECKPOINT.md`.
- [x] Read all 840 answers and score the two phases apart, see Finding 13. Claude's advice: keep today's cutting, and test a stronger writer with 4 and 10 pieces.
- [ ] Later, in finding: bold lines shouldn't become headings, and long notes where every piece has the same title look alike to the search.
- [ ] Discuss: keep the finding part, and let a stronger model write the answers (Sagar's idea).
- [ ] Sagar reads the answers side by side and picks what's next. Claude's pick: gemma4:12b (7.2 GB, same family, free), on the two tied sets, same 70 questions.
- [ ] Later: a better model on the winning setup, then let it ask for the next piece itself.
- [ ] After the batch: reword "never both" as what to do, and measure it alone.
