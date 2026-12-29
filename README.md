# Campus & Career Copilot
 
Solo capstone project by **Pondharani Devendra**.
 
- **Live app:** https://pondharani-campus-career-copilot.streamlit.app
- **GitHub:** https://github.com/Dharani-dev22/pondharani-campus-career-copilot
 
## Problem
Students need the current campus rule, with its conditions and source. Old versions,
unofficial notices and English-only text cause wrong answers.
 
## User
I am building this for a first-year student who needs the current rule. The career tabs
are extensions for students preparing for placements.
 
## Features
| Tab | Feature | Needs a Groq key |
|---|---|---|
| 1 | CampusGPT + BhashaBot: cited policy answers in English, Hindi, Marathi | yes |
| 2 | ScholarMatch: Python rules give Eligible / Not Eligible / Missing Info | only for the question box |
| 3 | OfferCheck + BondReader: red-flag rules, plus optional model flags | no |
| 4 | PlacementPrep: agent trace, questions, rubric scoring, confirm before export | only for scoring; without a key it uses a fixed plan and template questions |
 
Known limits I am aware of: red-flag and skill matching are keyword based and English only.
Hindi and Marathi answers need review by a fluent speaker. Interview scores and feedback
come from the model and can be inconsistent or wrong.
 
## Run locally (Windows)
Install Python 3.10+, then open Command Prompt inside the
`pondharani-campus-career-copilot` folder and run:
 
    py -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    notepad .env
    python -m streamlit run src/app.py
 
Get a free key at console.groq.com and paste it into `.env`. Never commit `.env`.
 
## Evaluate
The first command needs no key.
 
    py eval/run_eval.py --retrieval-only
    py eval/run_eval.py --arm baseline
    py eval/run_eval.py --arm improved
Add `--split heldout` only for the final measurement.
 
To score saved replies again without new API calls:
 
    py eval/run_eval.py --arm baseline --split heldout --rescore
    py eval/run_eval.py --arm improved --split heldout --rescore
 
## Deploy on Streamlit Community Cloud
1. Push this folder to a GitHub repository named `pondharani-campus-career-copilot`.
2. At share.streamlit.io, create an app and set the main file to `src/app.py`.
3. In the app's Secrets settings add:
 
       GROQ_API_KEY = "your-key"
       GROQ_MODEL = "openai/gpt-oss-120b"
 
4. Deploy. Anyone using a public app spends your API quota.
 
## Results (held-out set)
Model: `openai/gpt-oss-120b`. 20 held-out cases (14 answerable, 6 unanswerable), from a
frozen set of 30 (10 development + 20 held out). Policies: 31 current sections.
 
| Metric | Target | Baseline | Improved |
|---|---|---|---|
| hit@3 | >= 80% | 14/14 | 14/14 |
| Correctness | >= 80% | 12/20 | 19/20 |
| Abstain accuracy | >= 90% | 5/6 | 6/6 |
| Answers from archived versions | 0 | 0/20 | 0/20 |
 
Correctness is the automatic score from `eval/run_eval.py`, which checks the status and
looks for expected text. It is taken before the harness withholds any reply. Raw replies
are in `eval/results_baseline_heldout.json` and `eval/results_improved_heldout.json`.
 
After the run, I fixed the scorer to read number words and match whole numbers. Re-scoring
the same saved replies gives Baseline 13/20 and Improved 20/20. The table shows the
original frozen scores.
 
## One explained failure
**Case `C19`** (policy `L13`): "Can I still register for placements if I have a backlog?
How many are allowed?"
 
- **Retrieval:** the current `L13` section was retrieved, so this was not a retrieval miss.
- **Reply (improved run):** "Yes, you can still register for placements as long as you
  have no more than one active backlog."
- **Why it was scored wrong:** the case expects `must_contain: ["1"]`, but the model wrote
  the number as the word "one". The check compares text, so it rejected a reply that
  agrees with the policy. This is a fault in the scorer, not in retrieval or the answer.
- **Fix:** the scorer now reads number words from zero to twelve and matches whole
  numbers only. `C19` passes when the saved replies are scored again.
 
A related limit: the harness `SUPPORT` word-overlap check flagged the correct reply to
`C17`, so the app would have withheld it.
 
## Privacy
I use synthetic data only. Questions are sent to the Groq API; do not type personal details.
 