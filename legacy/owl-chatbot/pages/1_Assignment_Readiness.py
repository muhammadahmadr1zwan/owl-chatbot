"""
Assignment Readiness - check a draft against the assignment's own instructions.
Short checklist out: Present / Missing / Needs review / Not evaluated. Not a grade prediction.
"""

import html
from pathlib import Path

import streamlit as st

from readiness import checker, genai, inputs, schema, state, wordcount

ROOT = Path(__file__).resolve().parents[3]  # repo root; this page lives in legacy/owl-chatbot/pages
FIXTURES = ROOT / "fixtures" / "readiness"
DEMO_CASES = {
    "1 - Complete / high quality": "draft_1_complete.txt",
    "2 - Okay / needs improvement": "draft_2_okay.txt",
    "3 - Failing / missing major requirements": "draft_3_failing.txt",
}
STATUS_STYLE = {
    "Present": ("#3fb950", "✓ Present"),
    "Missing": ("#f85149", "✗ Missing"),
    "Needs review": ("#e3a008", "? Needs review"),
    "Not evaluated": ("#8b949e", "– Not evaluated"),
}
LEVEL_STYLE = {"Clear": "#3fb950", "Needs clarification": "#e3a008", "Unable to evaluate": "#f85149"}

st.set_page_config(page_title="Assignment Readiness", page_icon="assets/purdue_logo.png", layout="wide")
st.markdown("""
<style>
  .stApp { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); }
  h1, h2, h3 { color: #CEB888 !important; }
  table.rd { width: 100%; border-collapse: collapse; font-size: 0.92rem; }
  table.rd th { background: rgba(206,184,136,0.15); color: #CEB888; text-align: left; padding: 8px; }
  table.rd td { border-top: 1px solid rgba(255,255,255,0.12); padding: 8px; vertical-align: top; }
  .quote { color: #c9d1d9; font-style: italic; }
  .pill { font-weight: 700; white-space: nowrap; }
  .muted { color: #9aa4ae; font-size: 0.85rem; }
</style>
""", unsafe_allow_html=True)

ss = st.session_state
for k in ("instructions", "draft", "rubric", "concern"):
    ss.setdefault(k, "")
ss.setdefault("extracted", None)
ss.setdefault("result", None)
ss.setdefault("msgs", {})


# ---------------------------------------------------------------- callbacks

def on_upload(field: str):
    f = ss.get(f"up_{field}")
    if f is None:
        return
    got = inputs.extract_upload(f.name, f.getvalue())
    if got.ok:
        ss[field] = got.text
        ss.msgs[field] = ("info", f"Loaded {f.name} ({wordcount.count_words(got.text)} words). "
                                  "Check the extracted text below and correct it if needed.")
    else:
        ss.msgs[field] = ("error", got.message + " Your current text was kept.")


def load_demo():
    name = ss.get("demo_case")
    ss.instructions = (FIXTURES / "assignment_instructions.txt").read_text(encoding="utf-8")
    ss.rubric = (FIXTURES / "rubric.txt").read_text(encoding="utf-8")
    ss.draft = (FIXTURES / DEMO_CASES[name]).read_text(encoding="utf-8")
    ss.msgs = {"draft": ("info", f"Loaded synthetic demo draft: {name}.")}


def load_demo_draft_only():
    ss.draft = (FIXTURES / DEMO_CASES[ss.get("demo_case")]).read_text(encoding="utf-8")
    ss.msgs = {"draft": ("info", f"Swapped in synthetic demo draft: {ss.get('demo_case')}. Instructions kept.")}


@st.cache_resource(show_spinner=False)
def get_checker():
    return genai.connect()


def run_stage(fn, *args):
    """Run a model stage; on failure show why and keep every input."""
    try:
        return fn(get_checker(), *args), None
    except checker.BlockedInput as exc:
        return None, str(exc)
    except genai.ConfigError as exc:
        return None, f"Configuration problem: {exc}"
    except genai.ConnectionFailure as exc:
        return None, (f"Could not reach Purdue GenAI ({exc}). Check your network/VPN and try again. "
                      "Your inputs are kept.")
    except schema.InvalidModelOutput as exc:
        return None, f"The checker's response could not be validated: {exc}"


def show_msg(field):
    if field in ss.msgs:
        kind, text = ss.msgs[field]
        (st.error if kind == "error" else st.info)(text)


def text_input_block(field, label, required, height, help_text):
    st.markdown(f"**{label}** {'· required' if required else '· optional'}")
    st.file_uploader(f"Upload {label.lower()} (.txt or text-based .pdf)", type=inputs.SUPPORTED_TYPES,
                     key=f"up_{field}", on_change=on_upload, args=(field,))
    show_msg(field)
    st.text_area(f"{label} text (paste here, or review/correct the uploaded text)", key=field,
                 height=height, help=help_text)


def understanding_box(title, u):
    color = LEVEL_STYLE[u["level"]]
    body = f"<b>{title}:</b> <span class='pill' style='color:{color}'>{u['level']}</span>"
    if u["reason"]:
        body += f" — {html.escape(u['reason'])}"
    st.markdown(body, unsafe_allow_html=True)
    for q in u["questions"]:
        st.markdown(f"&nbsp;&nbsp;• {html.escape(q)}", unsafe_allow_html=True)


# ---------------------------------------------------------------- page

st.title("Assignment Readiness Check")
st.caption("Checks your draft against the explicit requirements in your assignment instructions. "
           "It does not predict grades or guarantee full points.")

with st.expander("Synthetic demo cases (prepared examples, not student work)"):
    st.selectbox("Demo case", list(DEMO_CASES), key="demo_case")
    c1, c2 = st.columns(2)
    c1.button("Load instructions, rubric and draft", on_click=load_demo)
    c2.button("Swap in this draft only", on_click=load_demo_draft_only)
    st.caption("Labels describe how the examples were written. They are not tool output.")

st.header("1 · Inputs")
left, right = st.columns(2)
with left:
    text_input_block("instructions", "Assignment instructions", True, 260,
                     "The text your instructor gave you. Only requirements stated here (or in the rubric) are checked.")
with right:
    text_input_block("draft", "Student draft", True, 260, "Your current draft.")
    n_words = wordcount.count_words(ss.draft)
    st.caption(f"{n_words} words · counted in Python: {wordcount.CONVENTION}")

with st.expander("Optional: rubric and your main concern"):
    text_input_block("rubric", "Rubric", False, 150,
                     "Extra explicit criteria. Conflicts with the instructions are flagged.")
    st.text_area("Your main concern (optional)", key="concern", height=80,
                 placeholder="e.g. I'm not sure my limitation paragraph is clear enough.",
                 help="Focuses the optional suggestions. It never changes a requirement's status.")

instr_problem = inputs.problem(ss.instructions, "Assignment instructions", True)
rubric_problem = inputs.problem(ss.rubric, "Rubric", False)
draft_problem = inputs.problem(ss.draft, "Student draft", True)

# ---------------------------------------------------------------- step 2: checks
st.header("2 · Proposed checks")
checks_ok = state.checks_current(ss.extracted, ss.instructions, ss.rubric)
if ss.extracted and not checks_ok:
    st.warning("Outdated: the instructions or rubric changed after these checks were extracted. "
               "Extract the checks again before evaluating.")
for p in (instr_problem, rubric_problem):
    if p:
        st.error(p)
if st.button("Extract checks from instructions" + (" again" if ss.extracted else ""),
             disabled=bool(instr_problem or rubric_problem), type="primary" if not checks_ok else "secondary"):
    with st.spinner("Reading the instructions and listing explicit requirements…"):
        extracted, err = run_stage(checker.extract_requirements, ss.instructions, ss.rubric)
    if err:
        st.error(err)
    else:
        ss.extracted = extracted
        for r in extracted["requirements"]:
            ss[f"sel_{r['requirement_id']}"] = r["default_selected"]
        st.rerun()

selected = []
if ss.extracted and checks_ok:
    ex = ss.extracted
    understanding_box("Instructions", ex["instructions_understanding"])
    if ex["instructions_understanding"]["level"] != "Clear":
        st.caption("Answering clarification questions in the app is not supported yet. "
                   "Edit the instructions above (or ask your instructor) and extract the checks again.")
    for c in ex["conflicts"]:
        st.warning(f"Rubric conflict: {c['description']}\n\nInstructions: “{c['instruction_evidence']}”"
                   + (f"\n\nRubric: “{c['rubric_evidence']}”" if c["rubric_evidence"] else ""))
    st.caption("All traceable checks are selected by default. Unselected checks are reported as Not evaluated.")
    for r in ex["requirements"]:
        rid = r["requirement_id"]
        tag = "calculated in Python" if r["kind"] == "word_count" else f"from the {r['source']}"
        st.checkbox(f"**{rid}** · {r['requirement']}  _({tag})_", key=f"sel_{rid}")
        quote = html.escape(r["instruction_evidence"])
        warn = "" if r["evidence_verified"] else " <b style='color:#e3a008'>· source passage not found — result capped at Needs review</b>"
        st.markdown(f"<div class='muted' style='margin:-12px 0 6px 28px'>Source: <span class='quote'>“{quote}”</span>{warn}</div>",
                    unsafe_allow_html=True)
        if ss.get(f"sel_{rid}"):
            selected.append(rid)
    if ex["word_limit"]["status"] == "none":
        st.caption("No word limit is stated in the instructions or rubric, so length is not judged.")
    for n in ex["notes"]:
        st.caption(n)
    st.caption(f"Extracted by `{ex['model']}` in {ex['seconds']} s.")

# ---------------------------------------------------------------- step 3: evaluate
st.header("3 · Evaluate")
m1, m2 = st.columns([1, 2])
with m1:
    st.radio("Mode", ["Default"], help="One checker pass over the selected checks.")
    st.caption("Fast — not available yet  \nComprehensive — not available yet")
with m2:
    n_content = sum(1 for r in (ss.extracted or {}).get("requirements", [])
                    if r["kind"] == "content" and r["requirement_id"] in selected)
    level, color = state.effort(n_content, wordcount.count_words(ss.draft), bool(ss.rubric.strip()),
                                bool(ss.concern.strip()))
    st.markdown(f"Effort: <span class='pill' style='color:{color}'>● {level}</span> "
                f"<span class='muted'>({n_content} content checks, {wordcount.count_words(ss.draft)} draft words)</span>",
                unsafe_allow_html=True)
    st.caption("A rough relative estimate of how much the checker has to read and judge. Not a measured time.")

if draft_problem:
    st.error(draft_problem)
blocked = bool(draft_problem or not checks_ok or not selected)
if not checks_ok:
    st.caption("Extract the checks first.")
elif not selected:
    st.caption("Select at least one check.")
if st.button("Evaluate draft", type="primary", disabled=blocked):
    with st.spinner("Checking the draft against the selected requirements…"):
        result, err = run_stage(checker.evaluate, ss.extracted, ss.instructions, ss.rubric, ss.draft,
                                selected, ss.concern)
    if err:
        st.error(err)
    else:
        ss.result = result


# ---------------------------------------------------------------- step 4: results

def results_table(res):
    rows = []
    for r in res["results"]:
        color, label = STATUS_STYLE[r["status"]]
        ev = "".join(f"<div class='quote'>“{html.escape(q)}”</div>" for q in r["draft_evidence"])
        expl = html.escape(r["explanation"])
        flag = " <span style='color:#e3a008'>⚠ evidence check failed</span>" if r["validation_notes"] and r["kind"] == "content" else ""
        rows.append(f"<tr><td><b>{r['requirement_id']}</b> {html.escape(r['requirement'])}</td>"
                    f"<td class='pill' style='color:{color}'>{label}</td><td>{ev}{expl}{flag}</td>"
                    f"<td>{html.escape(r['next_action']) or '—'}</td></tr>")
    st.markdown("<table class='rd'><tr><th>Requirement</th><th>Status</th><th>Evidence / explanation</th>"
                "<th>Next action</th></tr>" + "".join(rows) + "</table>", unsafe_allow_html=True)


def render_results(res):
    understanding_box("Instructions", res["input_understanding"]["instructions"])
    understanding_box("Draft", res["input_understanding"]["draft"])
    if any(u["level"] != "Clear" for u in res["input_understanding"].values()):
        st.caption("Unaffected requirements were still evaluated. To resolve a question, correct the input above "
                   "and evaluate again.")
    counts = {s: sum(r["status"] == s for r in res["results"]) for s in STATUS_STYLE}
    cols = st.columns(4)
    for col, (s, n) in zip(cols, counts.items()):
        color, label = STATUS_STYLE[s]
        col.markdown(f"<div class='pill' style='color:{color};font-size:1.3rem'>{n}</div>"
                     f"<div class='muted'>{label}</div>", unsafe_allow_html=True)
    st.write("")
    results_table(res)

    fixes = [r for r in res["results"] if r["status"] in ("Missing", "Needs review") and r["next_action"]]
    st.subheader("Required fixes")
    if fixes:
        for r in fixes:
            st.markdown(f"- **{r['requirement_id']}** {html.escape(r['next_action'])}")
    else:
        st.caption("None found for the evaluated checks.")
    if res["suggestions"]:
        st.subheader("Optional suggestions (about your concern)")
        st.caption("These do not change any requirement's status.")
        for s in res["suggestions"]:
            st.markdown(f"- {html.escape(s['suggestion'])}"
                        + "".join(f"<br><span class='quote'>“{html.escape(q)}”</span>" for q in s["draft_evidence"]),
                        unsafe_allow_html=True)

    with st.expander("Details: source passages and evidence checks"):
        for r in res["results"]:
            st.markdown(f"**{r['requirement_id']} · {html.escape(r['requirement'])}** ({r['source']})")
            st.markdown(f"<span class='muted'>Source passage:</span> <span class='quote'>“{html.escape(r['instruction_evidence'])}”</span>",
                        unsafe_allow_html=True)
            for n in r["validation_notes"]:
                st.caption(n)
        st.caption("A verified quote shows the text exists in the draft; it does not prove the judgment is right.")
    wc = res["word_count"]
    st.caption(f"Word count: {wc['count']} ({wc['convention']}) · limit: {wc['limit']['description']}. "
               f"Checked by `{res['model']}` in {res['seconds']} s. Not a grade prediction.")


st.header("4 · Results")
if ss.result is None:
    st.caption("No evaluation yet.")
elif state.results_current(ss.result, ss.instructions, ss.rubric, ss.draft, ss.concern, selected):
    render_results(ss.result)
else:
    st.warning("Outdated: the draft, instructions, rubric, concern, or selected checks changed since this "
               "evaluation. Evaluate again to get current results. Your inputs are kept.")
    with st.expander("Show the outdated results (not current)"):
        render_results(ss.result)
