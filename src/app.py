import html
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

import harness
import rag_engine

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
try:
    for name in ("GROQ_API_KEY", "GROQ_MODEL"):
        if name in st.secrets:
            os.environ[name] = st.secrets[name]
except FileNotFoundError:
    pass

st.set_page_config(page_title="Campus & Career Copilot", page_icon="🎓", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button,
.stApp h1, .stApp h2, .stApp h3, .stApp li {font-family:'Plus Jakarta Sans',Inter,'Segoe UI',sans-serif;}
.stApp {background:#F8FAFC;color:#0F172A;}
header[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1180px;padding-top:2.2rem;}
section[data-testid="stSidebar"] {background:#FFFFFF;border-right:1px solid #E2E8F0;}
.hero {background:linear-gradient(120deg,#1E3A8A,#2563EB 60%,#0D9488);border-radius:18px;
  padding:26px 30px;color:#fff;margin-bottom:18px;}
.hero h1 {color:#fff;font-size:1.9rem;font-weight:800;margin:0;padding:0;}
.hero p {color:#DBEAFE;margin:6px 0 0;}
div[data-testid="stTabs"] [role="tablist"] {gap:6px;background:#FFFFFF;border:1px solid #E2E8F0;
  border-radius:999px;padding:6px;width:fit-content;max-width:100%;}
div[data-testid="stTabs"] [role="tab"] {border-radius:999px;padding:6px 18px;height:auto;
  border:0;color:#475569;}
div[data-testid="stTabs"] [role="tab"] p {font-weight:600;}
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] {background:#2563EB;color:#fff;}
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {color:#fff;}
div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"],
div[data-testid="stTabs"] .react-aria-SelectionIndicator {display:none;}
div[data-testid="stTabs"] [role="tablist"]::after,
div[data-testid="stTabs"] [role="tablist"]::before {display:none;}
div[data-testid="stForm"] {background:#FFFFFF;border:1px solid #E2E8F0;border-radius:16px;
  box-shadow:0 4px 18px rgba(15,23,42,.05);}
.stApp input, .stApp textarea {background:#FFFFFF;color:#0F172A;}
div[data-baseweb="input"], div[data-baseweb="textarea"], div[data-baseweb="select"] > div
  {border-color:#CBD5E1;border-radius:10px;}
.stButton button, .stFormSubmitButton button, .stDownloadButton button {border-radius:10px;font-weight:600;}
.card {background:#FFFFFF;border:1px solid #E2E8F0;border-radius:16px;padding:18px 20px;margin-bottom:12px;
  box-shadow:0 4px 18px rgba(15,23,42,.05);color:#0F172A;overflow-wrap:anywhere;}
.card .label {font-size:.72rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#64748B;}
.card .big {font-size:1.12rem;font-weight:600;margin-top:6px;white-space:pre-wrap;}
.card .muted {color:#64748B;font-size:.88rem;margin-top:6px;}
.quote {border-left:5px solid #0D9488;background:#F0FDFA;}
.quote blockquote {margin:8px 0 0;font-size:.98rem;font-style:italic;color:#134E4A;border:0;padding:0;}
.pill {display:inline-block;border-radius:999px;padding:3px 11px;margin:0 6px 6px 0;font-size:.74rem;
  font-weight:700;border:1px solid;}
.green {background:#ECFDF5;color:#047857;border-color:#A7F3D0;}
.red {background:#FEF2F2;color:#B91C1C;border-color:#FECACA;}
.amber {background:#FFFBEB;color:#B45309;border-color:#FDE68A;}
.grey {background:#F1F5F9;color:#64748B;border-color:#E2E8F0;}
.blue {background:#EFF6FF;color:#1D4ED8;border-color:#BFDBFE;}
.empty {border:1.5px dashed #CBD5E1;border-radius:16px;padding:34px 20px;text-align:center;color:#64748B;}
</style>
"""

PROGRAMS = ["B.Tech CSE", "B.Tech IT", "B.Sc. Computer Science", "B.Tech Electronics",
            "B.Tech Mechanical", "B.Tech Civil", "B.Com", "BBA"]
SAMPLES = {
    "policy": {"q": "What is the overdue fine per book per day right now?", "lang": "English"},
    "scholar": {"cgpa": 8.7, "income": 280000, "year": 3, "program": "B.Tech CSE",
                "residency": "Hosteller", "sq": "What is the income limit for the hostel bursary?"},
    "scam": {"offer": "Congratulations! You are directly selected for a data entry internship. No interview. "
                      "Pay a registration fee of INR 1,500 within 24 hours to confirm your seat. "
                      "Message our HR on WhatsApp now."},
    "bond": {"offer": "The employee shall sign a service bond of 24 months. If the employee resigns before "
                      "completion, the employee shall pay INR 2,00,000. Original certificates will be retained "
                      "by the company. The notice period is 90 days."},
    "clean": {"offer": "We are pleased to offer you a software developer internship at Nimbus Technologies Pvt Ltd. "
                       "The stipend is INR 18,000 per month. Selection was based on your test and interview. "
                       "The start date is 5 January. There is no registration fee and no service bond."},
    "prep": {"resume": "Priya K. (synthetic). B.Sc. Computer Science, 2026. Skills: Python, Excel, SQL, "
                       "communication, teamwork. Project: library usage report using pandas.",
             "jd": "Junior Data Analyst. Required: SQL, Excel, Python, Power BI, statistics, communication."},
}


def esc(value):
    return html.escape(str(value))


def pill(text, colour):
    return f'<span class="pill {colour}">{esc(text)}</span>'


def card(label, body, extra=""):
    st.html(f'<div class="card {extra}"><div class="label">{esc(label)}</div>{body}</div>')


def empty(text):
    st.html(f'<div class="empty">{esc(text)}</div>')


def check_card(checks, problems=()):
    colours = {"PASS": "green", "FAIL": "red", "N/A": "grey"}
    body = "<div style='margin-top:10px'>" + "".join(
        pill(f"{name} {state}", colours[state]) for name, state in checks.items()) + "</div>"
    body += "".join(f'<div class="muted">{esc(p)}</div>' for p in problems)
    card("Safety harness", body)


def quote_card(doc_id, version, quote, title=""):
    card("Verbatim source quote",
         f'<blockquote>“{esc(quote)}”</blockquote>'
         f'<div class="muted">{pill(doc_id, "blue")}{pill("version " + version, "grey")} {esc(title)}</div>',
         "quote")


def answer_cards(obj, problems, docs):
    if problems:
        card("Answer withheld", '<div class="big">I could not verify an answer, so I am not showing it.</div>')
    elif obj["status"] == "abstain":
        card("Can't tell", '<div class="big">The available sources do not answer this.</div>')
    else:
        card("Answer", f'<div class="big">{esc(obj["answer"])}</div>')
        for doc in docs:
            if doc["doc_id"] == obj["source_id"] and doc["status"] == "current" \
                    and harness.contains(doc, obj["quote"]):
                quote_card(doc["doc_id"], doc["version"], obj["quote"], doc["title"])
                break
    check_card(harness.badges(obj, problems), problems)


def load_sample(sample, result_key):
    for key, value in SAMPLES[sample].items():
        st.session_state[key] = value
    st.session_state.pop(result_key, None)
    if sample == "prep":
        for key in ("scores", "saved", "agent_input", "answer_1", "answer_2", "answer_3"):
            st.session_state.pop(key, None)
    st.toast("Sample loaded. Open its tab and run it.")


def sidebar():
    with st.sidebar:
        st.markdown("### 🎓 Copilot")
        status = pill("API key found", "green") if rag_engine.has_key() else pill("No API key", "amber")
        card("Active model", f'<div class="big">{esc(rag_engine.model_name())}</div>{status}')
        card("RAG mode", '<div class="big">Section Chunking + Current-Only</div>'
                         '<div class="muted">BM25, top 3</div>')
        current = [d for d in rag_engine.DOCS if d["status"] == "current"]
        card("Live dataset", "".join(f'<div class="muted"><b>{n}</b> {label}</div>' for n, label in [
            (len(rag_engine.DOCS), "policy document versions"),
            (sum(len(d["sections"]) for d in current), "current policy sections"),
            (len(rag_engine.SCHOLARSHIPS), "scholarships"),
            (len(rag_engine.OFFER_RULES), "offer red-flag rules")]))
        st.markdown("**Load sample input**")
        for label, sample, result in [("Policy question", "policy", "policy_result"),
                                      ("Scholarship profile", "scholar", "scholar_result"),
                                      ("Scam message", "scam", "offer_result"),
                                      ("Bond clause", "bond", "offer_result"),
                                      ("Clean offer", "clean", "offer_result"),
                                      ("Resume and JD", "prep", "agent")]:
            st.button(label, key=f"load_{sample}", on_click=load_sample, args=(sample, result),
                      width="stretch")
        card("Harness checks", "".join(
            f'<div class="muted">{pill(n, "blue")}<br>{esc(d)}</div>' for n, d in harness.CHECKS.items()))


def campus_tab():
    left, right = st.columns([2, 3], gap="large")
    with left:
        with st.form("ask"):
            language = st.selectbox("Answer language", ["English", "Hindi", "Marathi"], key="lang")
            question = st.text_area("Ask about a campus rule", key="q", height=110,
                                    placeholder="How many books can a first-year student borrow?")
            sent = st.form_submit_button("Get answer", type="primary", width="stretch")
        if sent:
            st.session_state.pop("policy_result", None)
            if not question.strip():
                st.warning("Type a question first.")
            else:
                try:
                    with st.spinner("Searching the policies"):
                        raw, found = rag_engine.answer(question, language=language)
                    st.session_state.policy_result = (raw, found)
                except Exception as error:
                    st.error(str(error))
    with right:
        if "policy_result" not in st.session_state:
            empty("Your cited answer will appear here.")
            return
        raw, found = st.session_state.policy_result
        obj, problems = harness.check(raw, rag_engine.DOCS)
        answer_cards(obj, problems, rag_engine.DOCS)
        with st.expander(f"Retrieved sources ({len(found)})"):
            for chunk in found:
                card(f"{chunk['doc_id']} · version {chunk['version']} · {chunk['status']}",
                     f'<div class="muted">{esc(chunk["text"])}</div>')


def scholarship_tab():
    left, right = st.columns([2, 3], gap="large")
    with left:
        with st.form("scholar"):
            a, b = st.columns(2)
            cgpa = a.number_input("CGPA (out of 10)", 0.0, 10.0, value=None, step=0.1, key="cgpa")
            year = b.selectbox("Year", [1, 2, 3, 4], index=None, key="year")
            income = st.number_input("Family income (INR a year)", 0, value=None, step=10000, key="income")
            program = st.selectbox("Program", PROGRAMS, index=None, key="program")
            residency = st.selectbox("Residency", ["Hosteller", "Day Scholar"], index=None, key="residency")
            question = st.text_input("Optional question about a scholarship", key="sq")
            sent = st.form_submit_button("Check eligibility", type="primary", width="stretch")
        if sent:
            profile = {"cgpa": cgpa, "income": income, "year": year, "program": program,
                       "residency": residency}
            reply, error = None, ""
            if question.strip():
                try:
                    with st.spinner("Answering your question"):
                        reply = rag_engine.ask_scholarship(question)
                except Exception as problem:
                    error = str(problem)
            st.session_state.scholar_result = (profile, reply, error)
    with right:
        if "scholar_result" not in st.session_state:
            empty("Fill in what you know. Blank fields show as Missing Info.")
            return
        profile, reply, error = st.session_state.scholar_result
        docs = rag_engine.scholarship_docs()
        if error:
            st.error(error)
        if reply:
            answer_cards(*harness.check(reply, docs), docs)
        colours = {"Eligible": "green", "Not Eligible": "red", "Missing Info": "amber"}
        results = rag_engine.evaluate_scholarships(profile)
        st.html("".join(pill(f"{sum(r['verdict'] == v for r in results)} {v}", c) for v, c in colours.items()))
        st.caption("Verdicts come from Python rules, not from the model.")
        for result in results:
            item = result["item"]
            body = (f'<div class="big">{esc(item["name"])} {pill(result["verdict"], colours[result["verdict"]])}</div>'
                    f'<div class="muted">{esc(item["amount"])} · {esc(item["id"])} · version {esc(item["version"])}</div>')
            for key, lead in [("failed", "Not met"), ("missing", "Need your " ), ("met", "Met")]:
                for rule in result[key]:
                    title = lead + rule["field"] if key == "missing" else lead
                    body += f'<div class="muted"><b>{esc(title)}:</b> “{esc(rule["text"])}”</div>'
            card("Scholarship", body)


def offer_tab():
    left, right = st.columns([2, 3], gap="large")
    with left:
        with st.form("offer_form"):
            text = st.text_area("Paste a job message or offer clause", key="offer", height=240, max_chars=5000)
            use_model = st.checkbox("Also ask the model for flags the rules miss", value=True)
            sent = st.form_submit_button("Audit text", type="primary", width="stretch")
        st.caption("Information only, not legal advice. Remove names and numbers before pasting.")
        if sent:
            st.session_state.pop("offer_result", None)
            if not text.strip():
                st.warning("Paste some text first.")
            else:
                with st.spinner("Auditing"):
                    st.session_state.offer_result = rag_engine.audit_offer(text, use_model)
    with right:
        if "offer_result" not in st.session_state:
            empty("The risk rating and quoted red flags will appear here.")
            return
        result = st.session_state.offer_result
        colour = {"High Risk": "red", "Suspicious": "amber", "Low Risk": "green", "Can't Tell": "grey"}
        message = {"High Risk": "Do not pay or sign until you have verified this.",
                   "Suspicious": "Check this point before you go further.",
                   "Low Risk": "No listed red flag was found. This does not prove the offer is genuine.",
                   "Can't Tell": "There is not enough to judge. Ask for the written offer and company details."}
        risk = result["risk"]
        card("Risk rating", f'<div style="margin:10px 0">{pill(risk, colour[risk])}</div>'
                            f'<div class="big">{esc(message[risk])}</div>')
        for flag in result["flags"]:
            rule = flag["rule"]
            source = "matched by rule" if flag["origin"] == "rule" else "suggested by model, please review"
            card(rule["title"],
                 f'<blockquote>“{esc(flag["quote"])}”</blockquote>'
                 f'<div class="muted">{pill(rule["id"], "blue")}{pill(source, "grey")}<br>{esc(rule["guideline"])}</div>',
                 "quote")
        if result["model_error"]:
            st.warning("Model check skipped: " + result["model_error"])
        elif not result["model_used"]:
            st.caption("Rules only. The model was not used.")
        check_card(result["checks"], result["problems"])


def report_text(agent, scores):
    match = agent["match"]
    lines = ["PlacementPrep report",
             f"Skill match: {match['score'] if match['score'] is not None else 'not measurable'}",
             "Matched: " + ", ".join(match["matched"]), "Gaps: " + ", ".join(match["gaps"])]
    for number, question in enumerate(agent["questions"], 1):
        lines.append(f"\nQ{number}. {question}")
        if number in scores:
            item = scores[number]
            lines.append("Answer: " + item["answer"])
            lines.append(", ".join(f"{k} {item['score'][k]}/5" for k in rag_engine.RUBRIC))
            lines.append(item["score"]["feedback"])
    return "\n".join(lines)


def prep_tab():
    left, right = st.columns([2, 3], gap="large")
    with left:
        with st.form("prep"):
            resume = st.text_area("Synthetic resume", key="resume", height=150, max_chars=4000)
            jd = st.text_area("Job description", key="jd", height=120, max_chars=4000)
            sent = st.form_submit_button("Run agent", type="primary", width="stretch")
        st.caption("Use made-up resumes only.")
        if sent:
            for key in ("agent", "scores", "saved", "answer_1", "answer_2", "answer_3"):
                st.session_state.pop(key, None)
            if not resume.strip() or not jd.strip():
                st.warning("Add both a resume and a job description.")
            else:
                with st.spinner("Agent is working"):
                    st.session_state.agent = rag_engine.run_agent(resume, jd)
                st.session_state.agent_input = (resume, jd)
    with right:
        agent = st.session_state.get("agent")
        if not agent:
            empty("The match, questions and agent trace will appear here.")
            return
        rejected = [t for t in agent["trace"] if not t["ok"]]
        with st.expander(f"Agent Trace Log · {len(agent['trace'])} of {rag_engine.MAX_STEPS} steps", expanded=True):
            st.caption(f"Planner: {agent['planner']}")
            for entry in agent["trace"]:
                st.html(f'<div class="card">{pill("step " + str(entry["step"]), "blue")}'
                        f'{pill("OK" if entry["ok"] else "REJECTED", "green" if entry["ok"] else "red")}'
                        f'<b>{esc(entry["action"])}</b><div class="muted">{esc(entry["note"])}</div></div>')
        checks = {name: "N/A" for name in harness.CHECKS}
        checks["SCHEMA"] = "FAIL" if any("SCHEMA" in t["note"] for t in rejected) else "PASS"
        check_card(checks)
        if not agent["complete"]:
            st.error("The agent hit its step limit before finishing.")
            return
        match = agent["match"]
        score = "n/a" if match["score"] is None else f"{match['score']}%"
        card("Skill match", f'<div class="big">{score}</div><div style="margin-top:8px">'
             + "".join(pill(s, "green") for s in match["matched"])
             + "".join(pill("gap: " + s, "amber") for s in match["gaps"]) + "</div>")
        for number, question in enumerate(agent["questions"], 1):
            card(f"Question {number}", f'<div class="big">{esc(question)}</div>')
        scores = st.session_state.setdefault("scores", {})
        number = st.selectbox("Question to answer", [1, 2, 3], key="question_number")
        with st.form("answer_form"):
            answer = st.text_area(f"Your answer to question {number}", height=110, max_chars=3000,
                                  key=f"answer_{number}")
            scoring = st.form_submit_button("Score my answer", disabled=not rag_engine.has_key())
        if not rag_engine.has_key():
            st.caption("Scoring needs a Groq API key.")
        if scoring and answer.strip():
            st.session_state.pop("saved", None)
            try:
                with st.spinner("Scoring"):
                    result, problems = rag_engine.score_answer(number, agent["questions"][number - 1], answer)
                if problems:
                    scores.pop(number, None)
                    st.error(problems[0])
                else:
                    scores[number] = {"score": result, "answer": answer}
            except Exception as error:
                st.error(str(error))
        for n, item in sorted(scores.items()):
            marks = "".join(pill(f"{k} {item['score'][k]}/5", "blue") for k in rag_engine.RUBRIC)
            card(f"Feedback on question {n}",
                 f'<div style="margin-top:8px">{marks}</div><div>{esc(item["score"]["feedback"])}</div>')
        report = report_text(agent, scores)
        if st.button("Confirm & Save Feedback", type="primary"):
            if not harness.check_tool_call({"tool": "save_result", "args": {"content": report}}, confirmed=True):
                st.session_state.saved = report
        if st.session_state.get("saved") == report:
            st.success("Confirmed. Your report is ready to download.")
            st.download_button("Download report", report, "placement_report.txt", "text/plain")
        else:
            st.caption("Nothing is saved or exported until you confirm.")


st.markdown(CSS, unsafe_allow_html=True)
st.html('<div class="hero"><h1>Campus &amp; Career Copilot</h1>'
        '<p>Cited campus answers, scholarship checks, offer audits and interview practice. '
        'Student project with fictional data.</p></div>')
sidebar()
tabs = st.tabs(["CampusGPT + BhashaBot", "ScholarMatch", "OfferCheck + BondReader", "PlacementPrep Agent"])
for tab, view in zip(tabs, [campus_tab, scholarship_tab, offer_tab, prep_tab]):
    with tab:
        view()