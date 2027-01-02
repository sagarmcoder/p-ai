# P_AI journey

This file records how P_AI got here: what was decided, why, and every question asked along the way. The steps to build it are in `plan.md`.

**Status:** P_AI answers from Sagar's real notes on the Mac. Since then it has been tested on 40 questions about them (January 2, 2027): 34 right, 0 wrong. The code and the scoring test are in pull request 2, waiting for review.

## What P_AI was meant to be

There was an earlier voice prototype first. These are the descriptions from this repo.

| Date | Where | Words |
| --- | --- | --- |
| November 7, 2025 | `p-ai` repo, first README | "Retrieval-Augmented Personal Assistant" |
| November 7, 2025 | `p-ai` repo, instruction to the model | "You are a precise study assistant." |
| November 10, 2025 | `p-ai` repo, README | "RAG Productivity Assistant" |
| February 8, 2026 | `p-ai` repo, README | "Enterprise Knowledge Retrieval System" |

So it began as a personal assistant, and the description drifted towards a company document tool. The `p-ai` repo is still tagged `voice-assistant`.

### What Sagar has said in this project

The old code never mentions notes, messages or a calendar. These come from Sagar:

- December 30, 2026: a personal assistant for laptop and phone that looks at the calendar, and answers from comments and notes. "Almost like a note-taking app."
- January 1, 2027: a personal assistant that can also access notes and messages.

## Timeline

| Date | What happened |
| --- | --- |
| May 29, 2025 | First version: a voice assistant using Vosk, then Whisper. It matched fixed commands such as telling the time. |
| November 7 to 10, 2025 | A new repo for document answers: upload a PDF, search it, get an answer on AWS. Not connected to the voice part. |
| February 8, 2026 | README rewritten as a company document tool. |
| December 30, 2026 | First full check. Search was returning the first chunks saved, not the closest ones. Fix and three tests are in pull request 2. `plan.md` written. |
| January 1, 2027 | Back to the original idea of a personal assistant. This file started. |

## Decisions

| Date | Decision | Why | Who |
| --- | --- | --- | --- |
| Dec 30 | Run on AWS, and keep it easy to move | AWS is already set up, and Google Cloud may come later | Sagar |
| Dec 30 | Plan first, build only when Sagar says go | To get the idea right | Sagar |
| Jan 1 | P_AI is a personal assistant for notes and messages | That was the original goal | Sagar |
| Jan 1 | Use public healthcare documents to demo it | Real notes and messages are too private to show | Suggested by Claude, Sagar agreed, then parked the same day |
| Jan 1 | Build P_AI as the personal assistant, and park every other idea, including Alberta health | It was the original goal, and Sagar can test it for real. Why Alberta health was parked is below | Sagar |
| Jan 1 | Start coding, with Sagar placing the code | "The hype is there" | Sagar |
| Jan 1 | First milestone: answers from a few exported notes. Second: sync from the Notes app on the Mac | Answers have to work before syncing is worth building | Suggested by Claude, Sagar agreed |
| Jan 1 | Start with 10 notes Sagar picks, and explore a synced folder of Markdown files as the way in | Sharing one note at a time is too slow, and nobody will move a big set of notes by hand | Sagar |
| Jan 1 | Start with free models on the Mac, no AWS | Nothing gets added to the AWS bill while learning | Suggested by Claude, Sagar can change it |
| Jan 1 | Keep Python for the backend, and learn TypeScript for the screen | Python suits the AI work, and the screen is a good place to learn TypeScript | Suggested by Claude, Sagar agreed |
| Jan 1 | Sagar places each code snippet | To understand how everything connects | Sagar |

**Proposed, not decided:**

- **Version one:** typed questions, answered from Sagar's own notes, with sources and "I don't know" when the answer isn't there. Messages, calendar and voice come later.
- **The real test:** Sagar uses it on their own notes for a week. Every wrong answer becomes a new test question.
- **Demos:** made-up notes only, so nothing private is shown.
- **How it's built:** a React chat screen, two copies of the app plus a background worker, a free model on the laptop while building, and no model training.

## Questions and answers

### What is P_AI for?

**Short answer:** "It's a personal assistant that answers from my own notes and documents, and shows me where each answer came from."

The problem is that what you know is spread across notes, messages and files, and you can't remember where. A general chatbot can't see any of it. P_AI searches your own material first, then answers only from what it found.

Demos would use made-up notes, so other people can try it without seeing your private life.

Today it only reads PDFs. Notes, messages and calendar aren't built.

### Can it sync with my iCloud notes?

**Short answer:** "Yes, through my Mac. iCloud already syncs my notes to the Notes app there, and a small script on the Mac can read them."

We found no official way to connect to iCloud Notes directly. The script would use AppleScript, Apple's tool for controlling Mac apps. It works one way: P_AI reads your notes and never changes them.

The limits:

- The Mac has to be on for new notes to come through.
- macOS will ask you to allow it.
- Locked notes are left out.
- Pictures and other attachments may be lost.

This comes from reading about it, not from a test. Sources: the [apple-notes-mcp project](https://github.com/sweetrb/apple-notes-mcp) and Apple's guide to exporting notes.

**Proposed, not decided:** sync only one folder named "P_AI", so you choose what it can see. Sagar agreed to build the sync right after answers work on a few notes exported by hand.

### What other ways are there to get notes in?

**Short answer:** "Besides reading the Notes app on my Mac, I can send notes from my phone, sync a folder of text files, or write them in P_AI itself."

| Way | Good | Not so good |
| --- | --- | --- |
| Script on the Mac reads the Notes app | You keep using Apple Notes as you do now | The Mac has to be on |
| iPhone Shortcut or share sheet | Works from the phone | You send each note yourself, and P_AI must be reachable from the phone |
| A synced folder of Markdown files | Simple, and works with many note apps | You would write notes outside Apple Notes |
| Write notes in P_AI itself | Nothing to sync | You have to build the editor, and change habits |
| Unofficial iCloud access | No Mac needed | Needs your Apple sign-in and can break at any time, so we advise against it |

These are options to compare. None has been tested.

### How would a synced folder of Markdown files work?

**Short answer:** "P_AI watches one folder. Whatever lands in it gets read, and anything that can write a text file can feed it."

Markdown is plain text with light formatting, saved as `.md` files. The folder would be `~/Documents/P_AI-notes`, outside the code so your notes never reach GitHub. It would be built in three parts:

1. **Read:** P_AI reads the 10 files and answers from them.
2. **Keep up:** each time it syncs, it adds new files, updates changed ones and removes deleted ones. It spots a change by saving a **hash**, a short fingerprint of each file's contents, and comparing it next time.
3. **Fill it automatically:** a script copies notes from Apple Notes into the folder.

**Why one folder is a good design:** P_AI only has to understand one thing, a folder of text files. Apple Notes, another notes app or a phone shortcut can all feed it, and P_AI doesn't change. This is called **decoupling**.

**To check:** Apple's guide shows Markdown export in the macOS 26 version of Notes. An older Mac would need PDF export or copy and paste.

### Could this become an app other people download?

**Short answer:** "Yes, later. First it has to work well for me."

A version for other people needs more than the one on your Mac:

- Accounts, so nobody can see anyone else's notes.
- Somewhere to run it, and a way to pay for each person's questions.
- A privacy policy, and a way for people to delete their data.
- A way to get notes in that works without your Mac setup.
- Apple's review, if it goes in the App Store.

Two choices now keep that open: each cloud service stays behind one small file, and the screen is separate from the backend.

### Can it cover all of Alberta's health information, small towns included?

**Short answer:** "No, so I don't claim it. It answers from the documents I gave it, and says when the answer isn't there."

Sagar's rule: only claim Alberta if it does the people there justice, small towns included. It can't today, so the idea is **parked**:

- **The lists are old.** The provincial hospital list Claude found dates from 2018, and Statistics Canada's facility list from 2019 to 2020.
- **The facts change quickly.** Emergency department changes are normally updated twice a week. A wrong or old answer could hurt someone, such as by sending them to a closed department.
- **Permission is limited.** Alberta Health Services doesn't allow its site to be copied without written permission.
- **Tools already exist.** Albertans can already look this up on official sites, such as MyHealth Alberta.

**MyHealth Alberta needs care too.** One part of its terms allows unmodified, credited, non-commercial copies. Another part says its content can't be put into "any information retrieval system", except for personal use. P_AI is that kind of system, so ask for permission before using those pages in a demo you share.

**If the idea comes back:** start with alberta.ca pages. They may be copied unmodified, with credit, for non-commercial use. Check each page's own terms first.

Sources: [MyHealth Alberta terms](https://myhealth.alberta.ca/Pages/terms-conditions.aspx), [Alberta Health Services terms](https://www.albertahealthservices.ca/about/page635.aspx), [alberta.ca terms](https://alberta.ca/disclaimer.aspx). Checked January 1, 2027.

### What is the process of making it better called?

**Short answer:** "Evaluation-driven development. I write test questions first, measure a score, change one thing, and measure again."

The scored test questions are called **evals**. Improving the search part is called **retrieval tuning**. The loop is:

1. Write questions with known answers, including some the documents can't answer.
2. Measure a starting score, called the **baseline**.
3. Change one thing, such as how long each chunk is.
4. Run the same questions again. Keep the change only if the score improves.
5. Keep some questions aside until the end, so you don't just tune for the ones you've seen. This is called a **held-out set**.

Measure search and answers separately. If search didn't find the right passage, a better model won't fix it.

### Are we training a model?

**Short answer:** "No. I'm improving what the model is given, not the model itself."

Training a model further is called **fine-tuning**. It teaches style or behaviour well, but it's a poor way to add facts that change, such as new notes. With search, a new note can be used as soon as it's saved, and the answer can point to its source.

### Are the 1,024 numbers called parameters?

**Short answer:** "No, they're an embedding. Parameters are the numbers inside the model."

- **Embedding, or vector:** the 1,024 numbers bge-m3 produces for one piece of text. Each number is a **dimension**. They're stored in Postgres, and every chunk and question gets its own.
- **Parameters:** what the model learned in training. gemma3:4b has about 4 billion, and bge-m3 roughly 570 million. Adding notes doesn't change them.

### Does 4 billion parameters mean it was trained on 4 billion 0s and 1s?

**Short answer:** "No. It has 4 billion learned numbers, called weights, that were adjusted by training on a lot of text."

- **Weights** are decimal numbers, such as 0.0123. Nearly all parameters are weights.
- **Training data** is the text and images the model practised on. Training nudges the weights after each wrong guess.
- **Quantization** stores each weight in fewer bits. The copy on the Mac is 3.4 GB, so roughly 6 bits per weight instead of 16. It fits on a laptop but loses a little accuracy.

### Should P_AI use the GitHub API, and does the Developer Program badge help?

**Short answer:** "Yes to GitHub as a source, because my projects are part of what I know. The badge alone doesn't prove much."

- It fits the one-folder design: a script writes READMEs, issues and commits as Markdown files.
- The [Developer Program](https://docs.github.com/en/integrations/concepts/github-developer-program) is open to people with a GitHub API integration in production or development and a support email. It isn't a certification.
- "Integrates with the GitHub API" is fine to say. GitHub's logo can't be P_AI's logo, or suggest that GitHub endorses it ([logo rules](https://brand.github.com/foundations/logo)).
- It comes after Apple Notes sync, starting with public repos only.

### How does the scoring work, and how do we avoid overfitting?

**Short answer:** "Accuracy is correct answers divided by all questions. I tune on one set and check on a locked set I haven't looked at."

- **Now:** 1 for correct, 0 for wrong. The seconds cover search plus writing the answer.
- **Added the same night:** +1 for correct, 0 for a wrong "I don't know", -1 for a made-up answer. Also: is the right note ranked first, is the source right, and how long does each part take?
- **Overfitting** can happen without training, if we keep changing P_AI until it only suits our own test questions. Separate practice and locked questions show whether that happened.

### What is ground truth?

**Short answer:** "The right answer, written down by a person before the test runs."

If the notes don't hold the answer, the ground truth is "I don't know". Leo's birthday is an example: no note has it, so April 27 was wrong. That was Mom's birthday, in the same note.

Sagar questioned this answer. The test notes are about made-up people, but the challenge was useful: every ground truth now comes with the exact quote that proves it, checked by an automatic test.

### Should we comment out old tests when P_AI changes?

**Short answer:** "No. Keep them, and add new ones. The history file records each version's scores."

If the questions change along with the code, a higher score could just mean easier questions. Old bugs can also come back, and old tests catch that. That's called **regression testing**.

### Could it answer "how did we fix this bug?" from GitHub?

**Short answer:** "Yes, in two stages. First find the right pull request, then read its code."

Pull requests already hold what changed and why. The quality depends on what was written there: an empty description gives P_AI little to work with.

### Someone posted a similar RAG app. Are we copying?

**Short answer:** "No. The pattern is common. Mine answers from my own changing notes, on my own machine, and later from my GitHub fixes."

On January 1, 2027, Sagar found a LinkedIn post about an app that answers from 541 pages of GitLab's public handbook. It uses hybrid search, and code checks every quote before showing it. It reports 87.5% on 48 questions, and 5 of 5 unanswerable questions refused. That score can't be compared with ours, because the questions and documents are different.

What we took from it: try hybrid search and quote checking. Quote checking alone wouldn't have caught the Leo mistake, because the quote was real but about the wrong person.

### What is GitLab?

**Short answer:** "A GitHub competitor: code storage, reviews and CI/CD pipelines in one place."

Companies of all sizes use it, and it has a free tier. CI/CD pipelines test, build and release code. Data pipelines move and clean data, which is a different job.

### Is the model bad at understanding my notes?

**Short answer:** "Partly. Search was perfect on my test. Three answers were lost to our own code, and the rest were the model misreading what it was given."

Layout matters too. Sagar separates topics with blank lines and connects ideas on one line or with arrows. P_AI throws some of that away before the model sees it, so we fix the preparation first. This isn't training: we give the model clearer input and a few examples.

### Why did it say 900 is bigger than 1,400?

**Short answer:** "It predicts words, it doesn't calculate. It wrote its conclusion first and the numbers after."

The answer began "The Vancouver trip has a bigger budget", then listed 900 and 1,400 correctly. By then the conclusion was already written. Small models do this more often. This is our likely explanation, not a proven one. To test it, ask the model to list the facts first and then decide, and use several comparison questions instead of one.

### How should P_AI read connections in notes?

**Short answer:** "As related, not as cause and effect, unless the note says so clearly."

Sagar's view: notes are scattered thoughts that somehow connect, so understand the sense first. The risk is that loose connections can become invented facts, like Leo's birthday. So P_AI may say things seem related, but only states what the note says.

Example: the note says "bad sleep → coffee". P_AI can say they're linked. It can't say that coffee causes the bad sleep, because the note doesn't say which way it goes.

### Can we make it answer step by step?

**Short answer:** "Yes. It finds the lines first, checks that they answer the question, and only then decides. That's called step-by-step prompting."

It may fix comparison mistakes and invented answers. It costs time, because the model writes more. It's tested as its own version, C.

### Why were the baseline's answers firmer than B's?

**Short answer:** "Probably because of our own rule, not the extra context. Version A had more context and was just as firm."

The legend says to state only what a note says. No note says which amount is bigger, so B may have held back. Firm isn't the same as right: the baseline's firm answer was wrong.

### Does the model see numbers as text?

**Short answer:** "More or less. It sees everything as tokens, small pieces of text, and it has no calculator inside."

It learned patterns about numbers, so easy sums often work and longer ones slip. The fix is **tool use**: the model picks the numbers and the operation, and code does the math.

### Why Haiku and not another model?

**Short answer today:** "Haiku is my starting point, because the job is small, it's cheap, and it runs in Canada. I'll confirm it against other models on my own test questions."

The real reasons so far:

- **The job is small.** Search finds the passages, and the model writes a short answer from them. That may not need a bigger model.
- **Cost.** See the table.
- **Location.** AWS lists a route for Haiku 5.5 that stays in its Canadian regions. That matters for private notes.

| Model on AWS, Canada | In, per million tokens | Out, per million tokens | My estimate for 1,000 questions |
| --- | --- | --- | --- |
| Amazon Nova Lite | $0.064 | $0.256 | $0.22 |
| Claude Haiku 5.5 | $0.11 | $0.55 | $0.44 |
| Claude Sonnet 5.6 | $2.20 | $11.00 | $8.80 |

Prices are in US dollars from AWS's price list on December 30, 2026. The estimate assumes 1,500 tokens in and 500 out per question.

**Don't say Haiku is the cheapest or the best.** Nova Lite costs less, and nothing has been compared yet. Test all three on the same questions, then pick the cheapest one that is good enough. Write the scores here when they exist.

### Does this use AWS credits?

**Short answer:** "Yes, each question costs a little, so I build with a free local model and use AWS for the final scores."

Twenty test questions on Haiku should cost about one cent. A database or server left running costs far more than the questions do.

### What do big companies mean by multiple workers?

**Short answer:** "Several copies of the app share the traffic, and slow jobs go to a queue that separate workers empty."

- A **load balancer** sends each request to one of several copies of the app.
- A **queue** holds slow jobs, such as reading a large PDF, so the user doesn't wait.
- A **worker** takes jobs from the queue. If the queue grows, you add workers.
- A **cache** keeps answers to repeated questions.

P_AI has none of this today: an upload is handled while the user waits. The idea is to run two copies and a worker on the laptop, send fake traffic, and see what breaks first.

### Can Docker workers make the test run faster?

**Short answer:** "Not on one Mac. The bottleneck is the model, and there's only one graphics chip to run it."

Docker on a Mac can't use that chip either, so Ollama runs outside Docker. Workers help when the slow part is waiting, such as calls to a cloud model, or when many files load in the background. The test's versions also share one database, so they have to run one after another.

### Would an Ubuntu VM or a server make tests faster?

**Short answer:** "A VM on my Mac wouldn't, because it shares the same hardware. A rented GPU server would, but it costs money."

Teams run tests automatically on a server when code is pushed (CI), split them across machines (sharding), and use GPU servers that answer many questions together (batching).

### Does Kubernetes stop test runs from clashing in the database?

**Short answer:** "No. Kubernetes decides where containers run. I'd give each run its own database."

Separate databases, transactions and locks control who can change what. For one person, Docker Compose with workers and a queue is enough.

### Why not run the versions on GitHub CI?

**Short answer:** "We can. It's free for public repos, and it can run all versions at once on separate machines."

GitHub's standard Linux machines for public repos have 4 processors, 16 GB of memory and no graphics chip, so each answer is probably slower than on the Mac. Quick code checks can run on every push, and the full test when someone clicks a button. Only made-up notes go there.

### What are a queue, Docker Compose and Kubernetes for?

Think of a restaurant:

- **Jobs** are order tickets, and the **queue** is the rail that holds them.
- **Containers** are the cooks: packaged programs that do the work.
- **Machines** are the kitchens.
- **Docker Compose** opens one kitchen with all its cooks, using one command.
- **Kubernetes** manages many kitchens: it decides which cook works where and replaces any who drop out.

A queue lets the app reply right away while workers do slow jobs in the background. If a worker crashes, its job goes back in line.

### Two workers sync the same note at once. What goes wrong?

Sagar's answer: a **lost update**, where one person's change disappears under another's. That's the right name for a real problem. Seeing old data while someone else is writing is a **stale read**.

In P_AI today, the likely result is a duplicate. Both workers remove the old copy and both add a new one. Two fixes: a **lock**, so one waits for the other, and a **unique rule** in the database, so the same note can't exist twice.

### What crashes: the task or the worker?

**Short answer:** "Either one. If a job fails, the queue retries it. If a worker dies, Kubernetes or Docker starts a new one, and its job goes back in line."

A job that keeps failing goes to a **dead-letter queue**, so it doesn't block the rest.

### Should I learn JavaScript or stay with Python?

**Short answer:** "Both, each for what it's good at. Python runs the AI and the backend, and TypeScript runs the screen."

TypeScript is JavaScript with types, which catch many mistakes before the code runs. It builds on JavaScript you already know.

### Is the proof the ground truth?

No. The answer is the ground truth. The proof is the line in the note that shows it's right, and "must have" is what the script looks for. Question 22's proof was cut off by mistake, so Sagar couldn't check it, but the score wasn't affected.

### Why did it give the right answer and then say "I don't know"?

It writes a word at a time and doesn't plan the whole reply. The prompt tells it to answer from the notes, and to say "I don't know" when it can't. A small model can follow both at once.

### So is it the model we have to switch?

Not first. Only 2 of the 6 misses were the model's. Our rules lost 2 and search lost 2. Claude first told Sagar it was probably the model, and corrected that after tracing each miss.

### Could it correct itself before the final answer? Is that backpropagation?

Sagar's idea, and a real technique called self-correction. It isn't backpropagation or fine-tuning: those change the model for good, while this only gives it a second try at one answer. Research says small models are poor at noticing their own mistakes, and do better when something else tells them when to look again. So DE2 and MC2 run the second look only when our code flags something, and the model decides.

## Buzzwords, in plain words

| Word | What it means | Where P_AI uses it |
| --- | --- | --- |
| RAG | Find the right text first, then let a model answer from it | The whole app |
| Chunking | Cutting notes into pieces | Version B changes this |
| Embedding | Numbers that stand for the meaning of a text | Search |
| Retrieval, top-k | Finding the k closest chunks. Ours is 4 | Search |
| Recall@4 | How often the right note is in the top 4 | "Note found" in the scores |
| Grounding | Answering only from the given text | The prompt |
| Hallucination | A confident answer the text doesn't support | Leo's birthday |
| Abstention | Correctly saying "I don't know" | "Said don't know" in the scores |
| In-context learning | Teaching with instructions or examples in the prompt, without training | The legend |
| Chain of thought | Working in steps before answering | Version C |
| NER, named entity recognition | Finding names, places and dates in text | Not used yet. Step 1 of version C, "who is the question about?", is close to it |
| Entity linking | Deciding which person or thing a fact belongs to | What went wrong with Leo |
| Ground truth | The known right answer | The test |
| Ablation study | Changing one thing at a time to see what it does | Baseline, A and B |
| Overfitting | Getting good at the test and not at the real job | Why some questions are locked |
| Bottleneck | The slowest part, which sets the speed of everything | The model writing answers |
| Isolation | Runs or users can't touch each other's data | The test has its own database |
| Transaction | A group of changes all happen, or none do | Sync saves all notes at once |
| Lock | Only one worker at a time changes something | Not used yet |
| Queue | Holds jobs and hands them to workers | Step 7 |
| Idempotency | Doing the same job twice does no harm | Syncing twice doesn't duplicate notes |
| CI | Tests run automatically when code is pushed | Step 7 |
| Kubernetes | Runs many containers across many machines | Not needed for one person |
| Leave-one-out | Remove one piece and ask again, to see if it caused the answer | `evals/explain.py` |
| Calibration | Sounding as sure as you are right | Question 57 |
| Hedging | Being too careful to give an answer | Version B on question 57 |
| Regression | Something that used to work and broke | PASS turning into WRONG |
| Source priority | Which source wins when several have an answer | The calendar idea |

## How we'll build it together

Started January 1, 2027.

1. Claude gives one small TypeScript snippet, and says what it does, which file it goes in, and what it connects to.
2. Sagar puts it in place.
3. Sagar says in their own words what it does.
4. Claude checks the wiring, and we run it.
5. Anything learned or asked goes in this file.

## Still open

- Are iCloud notes the main place, or are there others? Should the Apple Notes script copy only a "P_AI" folder? Later, which messages and which calendar?
- What may be sent to a cloud model, and what must stay on the laptop?
- Does Sagar agree to the proposed version one?
- What are three real questions Sagar would ask it? They become the first test questions.
- Which model wins on our own test questions?

## Build log

### Step 1: get it running on the Mac

Given to Sagar on January 1, 2027. Two fixes, each placed by Sagar:

1. `pyproject.toml`: add `pdfminer.six`, which the code used but never listed. Without it, a fresh install crashes.
2. `app/main.py`: turn on pgvector before creating the tables. Without it, a new database doesn't know what a vector is.

**What to remember:** "it works on my machine" often means something is installed there that the project never wrote down.

Sagar ran it on January 1, 2027. The app started on the Mac, with Postgres running in Docker.

### Step 2: use free models on the Mac

Done January 1, 2027. Sagar added `local_models.py`, which talks to Ollama, and a `USE_LOCAL` setting that picks the Mac or AWS.

- **bge-m3** turns text into 1,024 numbers, called an **embedding**. Notes with similar meaning get similar numbers, which is how search works.
- **gemma3:4b** writes the answer.

First results, using one made-up note, "Leg day is Tuesday":

| Question | Answer |
| --- | --- |
| When is leg day? | "Tuesday [0]." |
| What is my dog called? | "I don't know based on the provided documents." |

Two questions aren't a score. They only show that the parts are connected.

**Is `USE_LOCAL=true` the Mac or AWS?** The Mac. When it's true, the function returns the local answer straight away, so the AWS lines below it never run.

**Does the app have to restart after changing `.env`?** Yes. It reads that file only when it starts.

### Step 3: read real notes

Given to Sagar on January 1, 2027. A new address, `/notes/sync`, reads every Markdown file in the notes folder. Sagar has 13 notes in it.

Done the same evening. All 13 notes loaded, and the first real question was answered correctly with its source. What the output showed, and what comes next, is in `plan.md`.

**What to remember:** when an answer is wrong, look at the snippets first. If the right note isn't there, search failed. If it is there, the model failed.

### Step 4: save the work and get a score

Sagar asked Claude to do the commits, write the 20 questions and prepare the scoring. File access to the Mac wasn't connected, so the questions use 12 made-up notes instead of the real ones. The code went to GitHub in pull request 2.

The test uses its own database, `p_ai_eval`, so the real notes aren't touched. Claude tested the script with a stand-in for the models. The real score has to come from Sagar's Mac.

**Baseline, January 1, 2027, on Sagar's Mac: 17 out of 20.** Search found the right note 15/15, answers were right 14/15, and it said "I don't know" correctly 3/5. Question 15 was lost to the 700-character cut. Questions 19 and 20 were made up from unrelated facts in the notes. Question 2 passed but cited a source that doesn't exist. After the first two, answers took about 2.5 seconds.

**Bigger test, same evening.** It has 49 made-up notes, 40 practice questions and 20 locked ones. Each run shows the ground truth, writes a table, and adds a line to `evals/HISTORY.md` in the repo. The first run on Sagar's Mac scored 31 out of 40.

**Sagar's November 2025 plan** set out a one-week build: FastAPI, S3, a database on AWS with pgvector, and Bedrock. The comparison with today is in `plan.md`.

**Versions A and B, same evening.** Sagar said go. The test grew to 56 notes, 58 practice questions and 26 locked ones, including messy notes in Sagar's style. One command runs baseline, A and B and compares them. Version C waits until those results are in.

**First ablation results, January 1, 2027.** Baseline 46, A 47 and B 50 out of 57, after fixing four grading mistakes by hand. Sagar's idea of reading notes by their layout gave the biggest gain, and it improved search too. Leo still gets Mom's birthday, which version C is meant to catch.

**Version C, same night.** It printed 51 and was 50 after reading every answer, the same as B, and 65% slower. Its steps showed that it approved its own mistakes, and that our code threw away one right answer.

**Version DE, same night.** Sagar asked if this many small versions really help, and suggested testing D and E together. Both are now one version, with a quick test of 20 hard questions.

**Sagar asked: "What is the big lesson?"** If you mark your own exam, a wrong answer you believed still looks right. C did that with Leo's birthday. So something else has to check, and here that's plain code.

**Sagar asked: "Is ablation at this level really helping?"** It showed that the reading guide helps and the five steps don't. From here on, changes are bigger and the hard questions go first.

**Sagar asked: "Isn't that hardcoding?"** Partly, yes. No names are written in the code, but the rule fits only notes laid out like "Mom - ...". Rules are fine as a safety net and bad as the brain. So two versions without rules were added: EX (examples in the prompt) and Q (a newer model).

**Sagar asked: "What's the real issue?"** The model matches words but doesn't check whose fact it is. Sources are in `BEHAVIORS.md`.

**Sagar's reaction to DE on question 27:** it answered "95 a month" and then added "I don't know". B did this too, and the baseline didn't. Sagar prefers the older, looser prompt, so version M keeps the splitting and uses three loose rules.

**Version DE on the hard questions: 18 of 20**, against 13 for B. Sagar then asked to drop the strict rules completely and keep it to two tests: M (loose rules) and MC (loose rules plus the code). Older versions don't need to run again, because their answers are saved.

**M and MC, just after midnight on January 2, 2027.** M got 15 of 20 and MC got 20 of 20. Sagar's loose rules beat Claude's strict ones, and the code fixed the rest.

**Sagar asked: "How did it get beagle?"** The dog sitting note says Biscuit is "a nine year old beagle". It never says Biscuit is Sam's. The question said "Sam's dog", so the model took the only dog in the notes and agreed. Going along with something wrong in the question is called accepting a **false premise**.

**Sagar asked: "How many types of notes do we test on? I'm worried it's overfitting."** Right to worry. Of 56 notes, 48 were short lists and 8 were long stories. There were no tables, transcripts, logs or emails, and money was covered only by small notes. 10 new notes and 30 questions were added (`--mixed`), and the code wasn't changed to suit them.

**Sagar asked: "Could Google Colab with CUDA run the tests faster?"** Probably faster, yes. CUDA is NVIDIA's way of running work on its graphics cards, and Ollama uses it by itself. It needs setup for Postgres, and only made-up notes should go there.

**Version MC on all 57: 54**, against 56 for DE. The 20 hard questions had MC ahead, so the quick test alone was misleading.

**Sagar asked to use only real notes, with different seeds.** The word seed is right. The new private test reads the real notes on the Mac, never changes them, and can rearrange copies. The repo doesn't need to be private for this.

**First test on real notes, January 2, 2027: DE 34 of 40, MC 32.** Claude wrote 40 questions, and Sagar spotted that one proof was cut off, so all 40 were checked again. Sagar also rejected the questions drafted by the local model: a good question is one a person would really ask.

**Claude corrected itself the same night.** It first blamed the model for the misses. Tracing each one showed that 4 of the 6 came from our own code and search.

**Sagar asked: "Isn't this hardcoding again?"** Partly. A hand-written rule still spots the problem, but the model now decides the answer. Comparing and adding is still done by code, because code is better at math.

**DE2 and MC2 on real notes, January 2, 2027: 30 and 33 of 40.** Sagar's question was whether a self-correction loop helps. It didn't here, mostly because the hand-written check that starts it raised false alarms. Sagar's doubt about hardcoding was right again. Claude had expected the loop to fix three questions; it fixed none of them and broke one.

**So is it the model now?** More likely than before. At first the model often didn't get the right line. Now it does, and it still misses.

**Sagar read the answers and said the score is misleading, January 2, 2027.** MC2's answers read better than DE2's almost everywhere, even where both pass. The score only checks that the right words are there. Sagar wants answers judged on structure, whether they make sense, how relevant and accurate they are to the notes, and whether the facts check out. This is a way to read the results, not a new set of metrics.

- **Agreed by the numbers too:** by hand, MC2 beat DE2, 33 to 30. The version called best was DE, not DE2, because it had no wrong answers.
- **Why MC2 reads better, our guess:** its prompt says to answer like a helpful friend in a sentence or two. DE2 has the long list of reading rules.
- **Still true:** a clear answer can hide an invented detail. MC2 added one or two that the proof lines don't show.

### Are we heading in the right direction?

Sagar's concern, January 2, 2027: fixing each missed question with a new rule is writing if-else blocks, not machine learning. Anyone can ask a million questions about the same notes, and code can't cover them all. Sagar is right, and Claude had been steering that way with the fact check and the math code.

**Rule from now on: never add a rule because one question failed.**

**Sagar's idea:** besides the notes, P_AI needs general knowledge of language, like a library book or encyclopedia, so it knows that two ways of writing a month are the same thing. A language model already learned much of this in training. It was our hand-written check that didn't know it: the model had read the short form of the month correctly.

**Agreed direction, January 2, 2027.** Each part has one job:

1. **The notes** hold the facts.
2. **Search** finds the right lines and leaves out the junk.
3. **The model** does the understanding: dates, comparing, wording, and saying "I don't know".
4. **Our code** connects them and shows the source. It never decides what's true.

**The test for every change:** would it help on notes and questions we've never seen? If it only fixes one question, we don't build it. Test questions show which part is weak. They aren't a list of things to patch.

**What we learned by removing code from the plan:** the tests showed that our extra rules made answers worse. Search had the exact line for 31 of 32 answerable questions, so what's left is cleaner search and a model that reads better. Both help every question.

**Also from Sagar:** sending the notes to a cloud model is fine, if it's ever needed. That isn't the main question now.

### Is overfitting happening because our code decides the output?

**Short answer:** "Yes, that's where it is. We never trained the model, so it can't overfit to our questions. Our rules and choices can."

The sign: DE got 56 of 57 (98%) on made-up notes, where its rules were written, and 34 of 40 (85%) on real ones.

### If we use the plain model, is there no worry of overfitting?

**Short answer:** "Less, but not none. We've seen these 40 questions, and our choices came from them. New questions that nobody looks at while building give a cleaner result."

Two corrections. The model isn't untouched: gemma3:4b was fine-tuned by Google to follow instructions, just never on these notes. And it sees the notes fresh with every question in every version, because it keeps nothing between questions. What changes between versions is our prompt, search and code.

**Proposed by Claude, waiting for Sagar:** a version called **M2**. It's MC2 without the fact check, the math code and the second look, and with nothing added. MC2 and M2 both run on the old 40 questions, plus 10 to 15 new ones that Sagar writes and keeps unseen until M2 is finished. Later, as its own test, a short note by Sagar about how they write, for the model to read: the encyclopedia idea, in Sagar's words.

**The honest risk:** on the 20 hard made-up questions, the version without code checks (M) got 15 and the one with them (MC) got 20. So M2 may give more wrong answers about whose fact something is. That would be a reason for a better model, not for new rules.

### How does Sagar write notes?

In Sagar's words, summed up, January 2, 2027:

- A line of many equal signs or hyphens separates topics. So do blank lines. The topics on either side may be **loosely coupled**: different, but around the same idea.
- Bold and arrows are used a lot too.
- Notes are for whatever is on Sagar's mind, often without a reason. The goal is to look back, remember why it was written, connect the dots and stay organized.

Sagar said not everything here has to be used. What to use is still open. It would be tested by itself, after M2.

**What the code does today:** it splits only at two or more blank lines. A line of equal signs or hyphens isn't a break, so the topics around it stay in one piece. Claude checked this on a made-up example. Whether those lines survive the export from Apple Notes isn't checked yet.

### What's the difference between Sagar's questions and Claude's?

Claude wrote the 40 after reading the notes, so they tend to follow the notes' words and go for facts that are easy to check. Sagar asks the way they really think, often without remembering what the note says. That's the job P_AI has to do. Claude also builds the code, so Claude shouldn't be the one who knows the test questions.

### If we don't change the code because of them, are the old questions still unseen?

The model never remembers them, so to the model they're always new. The risk is in us: 10 pieces, the checks and MC2 were all chosen after reading those answers. If we stop changing things because of them, they stay useful for comparing versions. For a fair final score, new ones are better.

### What does "reads 4 pieces" or "reads 10 pieces" mean?

Long notes are cut into pieces. For each question, search ranks all the pieces by how close they are in meaning, and the model only reads the top few. With 4, the right piece can be missed: it was ranked 5th and 9th on two questions. With 10, it's nearly always there, but so is more text that has nothing to do with the question. We picked 10 after seeing those two misses, so M (4) against M2 (10), with everything else the same, tests whether it really helps.

**Status:** Sagar likes testing M, M2 and MC2, and hasn't said go yet.

### Who decides things like the number of pieces?

**Sagar does.** Claude went from 4 pieces to 10 without asking, and that was wrong, because it changes what the model sees and so how well it answers. From January 2, 2027, any choice that affects answers (pieces, chunking, search, prompt, model) goes to Sagar first, before anything changes: the options, what each costs, and Claude's pick. Sagar picks and says why, and then both discuss it.

### Why not improve the chunking instead of changing the number of pieces?

Sagar's point, and the better fix. Three separate things decide what the model reads:

| | Question it answers |
| --- | --- |
| **Chunking** | What goes inside each piece? |
| **Ranking** | Which pieces come first? |
| **Count** | How many does the model read? |

Raising the count pulled in the right line, and unrelated text with it. Our guess is that the line ranked 9th because it's one short line in a piece about other things. With better pieces, the right one should rank higher, and fewer would be needed.

**Put to Sagar, not decided yet:** Layout, Meaning or Line search. They're explained below.

### Why not test M and MC, which never saw the 40 questions?

Also right. Both were built before those questions existed. MC already had that fair run: 33 by hand. M has never run on them, so it still can. Sagar doesn't have to write new questions for now. Real ones can come from using the app.

### What if someone else uses it?

Sagar's rule: nobody should have to explain their writing style or bring their own questions before it works. So the idea of a note about how Sagar writes is dropped. Common habits, such as headings, lists, blank lines and divider lines, should work for everyone.

**Every change now has to pass two questions:** does it work for someone who isn't Sagar, and does it still work with 10,000 notes? The mixed set of 30 questions on very different made-up notes, never run so far, is the first check.

### What are the three chunking options?

There are two separate questions: where do we cut, and what do we search? We use these three names everywhere.

| Name | What it does | Good | Not so good |
| --- | --- | --- | --- |
| **Layout** | Cuts at dividers, headings and blank lines. Any line made only of repeated symbols counts as a divider | Quick, free, and easy to see why it cut there | A long note with no breaks gives it nothing to go on, so it cuts by size |
| **Meaning** | Cuts where the topic changes, by comparing each line with the next | Handles messy notes and transcripts | Slower sync, and short lines say little. Someone has to choose how different a new topic is, and tuning that on one person's notes could overfit |
| **Line search** | Searches single lines, then gives the model the whole section | Short facts don't get buried | More to store and search, and more code. It sits on top of Layout or Meaning |

- **Claude's pick:** Layout first, by itself. Add Line search only if short facts still get buried.
- **Sagar on Layout:** these habits fit most people, and the symbol doesn't matter. It's like drawing a line across a page.
- **Sagar on Line search:** it seemed like more hardcoding. Claude's view is that it isn't, because it treats every note and question the same, but it is extra machinery.
- **Sagar on Meaning: keep it for later.** Other people's notes will vary, and many won't have clear breaks, so the final product will probably need it.

**Another idea from Sagar:** use README files too. They're full of headings and tables. We'd test on them, not train, because the model doesn't change.

**Sagar's decision, January 2, 2027:** run M, M2 and MC2 first with today's cutting. Then Layout by itself, then Line search on top, to see what each step changes. Keep test questions apart from the code.

**Our check before each change: would it help on notes and questions we've never seen?** For Layout, yes: it's built from common ways of separating things in any note, and tested on made-up notes. Any repeated symbol counts as a divider.

**Result: M did best, with 35 of 40 and no code checks** (RESULTS.md, finding 10). Sagar's doubt about the rules held up. Sagar now chooses which version gets Layout.

**Seen in the real export:** very few divider lines, and none made of equal signs or hyphens. So Layout may change little on these notes, even if it helps on others.

### Did M win because it was trained on fewer pieces?

**Short answer:** "No, neither was trained. They use the same model and the same instructions. M just reads 4 pieces of the notes for each question, and M2 reads 10."

So the number of pieces is the only difference between them, and it goes both ways: 10 found more of the right lines and also more unrelated text. Sagar is right that there's no clear winner yet: 35 against 33 is two questions.

**Sagar's decision, January 2, 2027:** only M and M2 continue, and those two get settled before any chunking change. Layout wasn't used in any test so far.

### Did the tests so far use Layout or Line search?

**Short answer:** "No. Every test so far used Today's cutting."

**"Today's cutting" is the official name, chosen by Sagar,** for how notes are cut now: split at two or more blank lines, with long pieces cut at about 1,200 characters. Since M, M2, DE2 and MC2, bold lines in a row are also all kept.

### Is chunking about overfitting?

**Short answer:** "Not by itself. It's about giving each piece one clear topic, so its embedding stands for something. It can still overfit if we choose the cutting by what fixes our own test questions."

**Plan being discussed, not agreed yet:** run M and M2 with Today's cutting, then Layout, then Layout plus Line search, on both the 40 real questions and the 30 mixed ones. All code is finished and locked before the batch starts. A change stays only if it helps on both sets without adding wrong answers. A gap of one or two questions counts as a tie.

**Sagar agreed to this plan, January 2, 2027.** Also agreed: in a tie, the simpler version wins. Layout and Line search are first checked on a few made-up notes, looking only at whether notes are cut and found properly, not at scores. Line search without Layout is left out for now.

**Claude's principles for building it, from Sagar:** use general habits of note writing, keep test questions and their answers out of the code and the prompt, and bring Sagar every choice that affects answers. Waiting for Sagar: the Line search choices, and whether Layout keeps three extras Claude added (bold lines as small headings, headings that label everything under them, and long pieces cut between lines).

### Is it better to tell a model what to do than what not to do?

Sagar's question. It's common advice for writing prompts, because "never do X" doesn't say what to do instead. Our own example: the rule "Give the answer or say you don't know, never both" was still broken several times.

**Idea for after this batch:** reword that rule as what to do, as its own change, and measure it. The prompts of M and M2 stay the same until then, so the chunking results stay comparable.

### What does Layout do beyond dividers, headings and blank lines?

Claude had added three things without asking, and brought them to Sagar on January 2, 2027, before any run:

| Extra | Sagar's answer |
| --- | --- |
| A bold line that stands alone starts a new piece | Yes, if it really stands alone. Check all around it. Proposed: nothing to its left or right, and a gap above. Text may follow directly below |
| Each piece is labelled with its heading | Sagar wondered if a label is too strong, and left it to Claude. Chosen: a hint, "found under this heading", that ends at the next heading or divider. The note's own text stays as it is |
| Long pieces are cut between lines | **Never cut inside a line.** Look for a real separation first, such as a few empty lines. Where to cut a long topic is still open |

Sagar's way of looking at it: think about how the model would scan a note, and give it the clearest version of that.

**One line longer than the size limit:** planned to be cut at the end of a sentence, never in the middle of one, because some exports put a whole transcript on one line. Sagar was told and hasn't confirmed it yet.

### Which change brought what? Five sets, one step at a time

Sagar noticed that Layout had grown into several changes at once, so a score couldn't show which one helped. On January 2, 2027, the plan was split into five sets. Each adds one thing to the set before:

1. **Today's cutting**
2. **Basic Layout:** divider lines and blank-line gaps only
3. **Line search**
4. **Full Layout:** bold titles, headings as hints, and long topics cut at the biggest gap, then at the end of a line (settled by Sagar: "exactly")
5. **Linked pieces:** each piece knows what's above and below it

**Linked pieces is Sagar's idea.** In notes, what sits above or below something often matters. It works like a linked list: each piece points to its neighbours. This is known as neighbour or window retrieval.

**Is it hardcoding or overfitting?** No, as long as it treats every note the same way. It keeps information that cutting throws away. It would become overfitting if we chose how much to link by checking which setting fixes our own questions.

**Waiting for Sagar:** whether to run all five in one batch, the first three first, or all five on M only, and the choices for Line search and Linked pieces.

### Line search, settled by Sagar

January 2, 2027. Sagar chose "Yes, use all three":

1. Each line is searched together with its note title and heading, so a short line like "doors 7 pm" still says what it's about.
2. The model reads the piece that line sits in, up to about 1,200 characters. One line is too little and the whole note is too much.
3. M gets 4 different pieces and M2 gets 10. If two lines found are in the same piece, it takes one spot, not two.

### Is Linked pieces the same as Line search?

No. Line search **finds** the right piece. Linked pieces shows what's **around** it once it's found. Sagar's picture of it: one topic, then the next, then a new one, all joined in the order they sit in the note.

**Sagar's addition:** the closest neighbours should count most, and each one further away should count less, like a scale that fades. **Still open**, with three options: fading text (3 lines one step away, 1 line at two steps, only the heading at three), a fading search score, or only the closest 2 or 3 lines.

**What might happen:** it could help when an answer runs across two pieces. It could hurt by adding text that distracts a small model. The test will tell.

### Where do the five sets run?

On Sagar's Mac, M first. M2 waits until Sagar is away from the Mac. Nothing runs until all five sets are written, checked on made-up notes and locked.

### Sets 2, 3 and 4 are written

Each has its own switch, and each adds one thing to the set before: `M.basic`, `M.line`, `M.full`, and the same for M2. Checked on made-up notes only: where notes are cut, that no words are lost, and that one piece never takes two spots. No real scores yet.

**Small cases that came up while writing it:**

| Case | What happens |
| --- | --- |
| A bold title or heading with nothing under it | Kept as ordinary text, because it may be a note in itself. Two in a row are both given as hints |
| Blocks of code | Never cut at lines inside them that look like headings or dividers |
| A divider made of any symbol | Counts, as long as the whole line is one symbol repeated 3 or more times |
| A long topic with several equally big gaps | Cut at the one nearest the middle |

**Worth knowing before reading the scores:** Basic Layout only differs from Today's cutting where a note has divider lines. Few of the test notes do, so sets 1 and 2 may come out almost the same. That would say something about these notes, not that dividers don't matter.

### Linked pieces becomes two sets, so there are six

January 2, 2027. Sagar found the closest lines the safest, because many of their headings don't describe what's under them: "I end up writing different things about the notes at the end." They also wanted to see whether fading makes sense at all. So both are tested, and neither shows a neighbour's heading:

- **Set 5, Closest lines:** set 4 plus the 3 closest lines from the piece just above and the piece just below.
- **Set 6, Fading text:** set 5 plus 1 line from the pieces two steps away, then nothing.

Links stay inside one note. A neighbour across a divider, a big gap or a title is marked "a separate topic nearby". No line is shown twice. Every piece knows its place in its note, like a node in a linked list.

**Titles in Line search stay,** even though some don't fit what's under them, because the line's own words are searched too. Set 3 will show if notes with odd titles get worse.

**Saved for a better model (Sagar's idea):** let the model follow the chain itself, asking for the next piece until the answer is complete. That's how a person reads. It needs several calls per question and a model that knows when to stop. Order for later: first the better model on the winning setup, then this idea, so we know which one helped.

### Sagar said go

M's six sets run first, then M2's six sets right after, on Sagar's Mac. Sagar reads M's answers while M2 runs. The code is locked until both are done. A trial run on made-up notes caught a crash in sets 5 and 6 before locking, and it's fixed.

**Checked before the run:** M2 with neighbours sends the model about twice as much text as M with neighbours. On the made-up notes it fits the model's reading limit. Real notes have longer lines, so this is worth checking if M2's answers look cut off.

### M's six sets are in

January 2, 2027, 10:39 AM. Read by hand, today's cutting got 35 of 40 and Fading text, Sagar's idea, got 36. Neither told Sagar anything wrong. That's a tie by our rule, and Fading text takes more than twice as long. The others were the same or worse, with more wrong answers. Most failures had the right line in front of the model, which points to the model more than to the cutting. M2's six sets are running, and the code stays locked until they're done.

### M2's six sets are in, and M wins all six

January 2, 2027. Over all 70 questions, M got more right than M2 in every set. So reading 4 pieces is better than 10 for this model. Sagar's question of whether changing the cutting helps has an answer for now: not clearly. Today's cutting got 62 and Fading text 64, which is a tie, and today's cutting is the simplest and fastest.

**Claude's suggestion, for Sagar to decide:** stop changing the cutting, keep M, and test a stronger model on the same questions.

### Sagar's architecture idea: one part finds, another writes

January 2, 2027, 12:28 PM. Before more testing, Sagar asked for a full analysis of every answer, and for everything so far to be locked. That's `CHECKPOINT.md`.

**The idea:** let the local part only find the right pieces, keep the best sets and tests for that first phase, and let something else write the answer. "Just arch idea. Let's talk about this."

**Where we are already:** P_AI works in two phases today. `bge-m3` and Postgres find the pieces, and Gemma only writes. So the idea means swapping the writer and keeping the finder. It also means scoring the phases apart: was the right line found, and when it was, was the answer right?

**Open:** which model writes, whether pieces of real notes may leave the Mac for it, and whether 10 pieces does better with a stronger writer. Nothing is built or run until Sagar decides.

**Sagar's view on cutting:** probably no more of it, because there's no point in tuning it for a model this small.

### Sagar's questions about the analysis

January 2, 2027. Sagar asked for one detailed file, because the sets were hard to keep apart.

**Does the model really understand the question?** For one fact in one place, mostly yes. Not reliably when it must add, compare, notice whose fact it is, or say that something isn't there.

**Does it form relations?** Sometimes. It joined notes correctly a few times, and wrongly when they only shared a word.

**Why do people use Ollama or Gemma?** Ollama is the program that runs models, and Gemma is the model. Small models are mostly used for narrow jobs: sorting requests, pulling out fields, short summaries, and choosing a tool. Looking up one fact in notes is within its reach. Being a trusted assistant isn't.

**What did it change?** The writer is the next thing to change, not the cutting. Scores are in Finding 13 of `RESULTS.md`.
