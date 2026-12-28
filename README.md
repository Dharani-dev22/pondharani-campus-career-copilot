# Campus & Career Copilot

Solo capstone project by **Pondharani Devendra**.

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
Hindi and Marathi answers need review by a fluent speaker.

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
    py eval/run_eval.py --retrieval-only          (no key needed)
    py eval/run_eval.py --arm baseline
    py eval/run_eval.py --arm improved
Add `--split heldout` only for the final measurement.

## Deploy on Streamlit Community Cloud
1. Push this folder to a GitHub repository named `pondharani-campus-career-copilot`.
2. At share.streamlit.io, create an app and set the main file to `src/app.py`.
3. In the app's Secrets settings add:

       GROQ_API_KEY = "your-key"
       GROQ_MODEL = "openai/gpt-oss-120b"

4. Deploy. Anyone using a public app spends your API quota.

## Results (held-out set)
| Metric | Target | Baseline | Improved |
|---|---|---|---|
| hit@3 | >= 80% | 14/14 | 14/14 |
| Correctness | >= 80% | 12/20 | 19/20 |
| Abstain accuracy | >= 90% | 5/6 | 6/6 |
| Answers from archived versions | 0 | 0/20 | 0/20 |

## One explained failure
In held-out case `C19` (*"Can I still register for placements if I have a backlog? How many are allowed?"*, policy `L13`), retrieval surfaced the right current section (`hit@3` = `14/14`), so the error was not a retrieval miss. Because `C19` combines a yes/no question with a numeric check (`must_contain: ["1"]`), the model likely phrased the limit in words (*"one active backlog"*) rather than the exact digit `"1"`, or left the second sub-question incomplete.

## Privacy
I use synthetic data only. Questions are sent to the Groq API; do not type personal details.