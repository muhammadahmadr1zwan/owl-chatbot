"""Build the final report: docs/report/Purdue_OWL_Academic_Assistant_Final_Report.docx and .pdf.

Windows with Microsoft Word installed (PDF export uses Word through COM):
    py -m pip install python-docx matplotlib pywin32 pymupdf
    py docs\\report\\build_report.py

Every number in the Results section comes from a file under experiments/output/ named next to it.
Edit the text below, rebuild, and check the printed page count (must be 3-5).
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
NAME = 'Purdue_OWL_Academic_Assistant_Final_Report'
DOCX, PDF, FIGURE = HERE / f'{NAME}.docx', HERE / f'{NAME}.pdf', HERE / 'figure1_pipeline.png'
BODY_PT, TABLE_PT = 11, 9


def draw_figure():
    fig, ax = plt.subplots(figsize=(7.2, 1.9), dpi=200)
    ax.set_xlim(0, 100); ax.set_ylim(0, 30); ax.axis('off')
    boxes = [
        (0, 9, 15, 12, 'Instructions +\ndraft\n(TXT, PDF, DOCX\nor pasted text)', '#f2f2f2'),
        (19, 9, 15, 12, 'Extraction\npypdf, python-docx\n(student can edit\nthe text)', '#f2f2f2'),
        (39, 17, 22, 11, 'Python (deterministic)\nword count, word-limit\nparsing, conflict check', '#e8f0e0'),
        (39, 2, 22, 11, 'Purdue GenAI\nllama3.3:70b, temp. 0\nrequired content\nas JSON', '#fbeed5'),
        (65, 2, 15, 11, 'Evidence\nvalidation\nverbatim quotes or\nNeeds review', '#fbeed5'),
        (84, 9, 16, 12, 'Results page\nstatus, quote, next\nstep, instruction\nissues, recheck', '#e3ecf7'),
    ]
    for x, y, w, h, text, color in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.4', fc=color, ec='#555555', lw=0.8))
        ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=6.3)
    arrow = dict(arrowstyle='->', color='#333333', lw=0.8)
    for start, end in [((15.4, 15), (18.6, 15)), ((34.4, 16), (38.6, 22)), ((34.4, 14), (38.6, 8)),
                       ((61.4, 7.5), (64.6, 7.5)), ((61.4, 22.5), (83.6, 17)), ((80.4, 7.5), (83.6, 13))]:
        ax.annotate('', xy=end, xytext=start, arrowprops=arrow)
    fig.savefig(FIGURE, bbox_inches='tight', pad_inches=0.02)
    plt.close(fig)


def shade(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), color)
    tc_pr.append(shd)


def build():
    draw_figure()
    doc = Document()
    section = doc.sections[0]
    section.page_height, section.page_width = Inches(11), Inches(8.5)
    for side in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
        setattr(section, side, Inches(1))
    normal = doc.styles['Normal']
    normal.font.name, normal.font.size = 'Calibri', Pt(BODY_PT)
    normal.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.0

    def para(text='', bold_lead=None, align=None, size=None, italic=False, after=None):
        p = doc.add_paragraph()
        if bold_lead:
            r = p.add_run(bold_lead); r.bold = True
            if size: r.font.size = Pt(size)
        r = p.add_run(text); r.italic = italic
        if size: r.font.size = Pt(size)
        if align is not None: p.alignment = align
        if after is not None: p.paragraph_format.space_after = Pt(after)
        return p

    def heading(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(8), Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text); r.bold = True; r.font.size = Pt(12); r.font.color.rgb = RGBColor(0x1F, 0x1F, 0x1F)

    def table(header, rows, widths, caption):
        cap = para(caption, size=TABLE_PT + 1, after=2)
        cap.runs[0].bold = True
        cap.paragraph_format.keep_with_next = True
        t = doc.add_table(rows=1, cols=len(header))
        t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(header):
            c = t.rows[0].cells[i]; c.text = ''
            r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(TABLE_PT)
            shade(c, 'D9D9D9')
        for values in rows:
            cells = t.add_row().cells
            for i, v in enumerate(values):
                cells[i].text = ''
                r = cells[i].paragraphs[0].add_run(v); r.font.size = Pt(TABLE_PT)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
                row.cells[i].paragraphs[0].paragraph_format.space_after = Pt(0)
        doc.add_paragraph().paragraph_format.space_after = Pt(0)

    # Title block (no separate title page)
    t = para('Purdue OWL Academic Assistant', align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    t.runs[0].bold = True; t.runs[0].font.size = Pt(16)
    para('Muhammad Ahmad Rizwan, Yassir Khalaf, Taemoor Hasan', align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
    para('Faculty advisor: Dr. Suleyman Uslu', align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
    para('December 2026. Source code: github.com/muhammadahmadr1zwan/owl-chatbot', align=WD_ALIGN_PARAGRAPH.CENTER,
         size=10, after=8)

    heading('ABSTRACT')
    para('Students often submit writing assignments without checking them against every explicit requirement in the '
         'instructions, and general-purpose chatbots answer such questions with fluent judgments that are hard to verify. '
         'We built the Purdue OWL Academic Assistant, a local web application that compares an assignment\'s instructions '
         'with a student draft and reports, for each explicit requirement, whether it is Present, Missing, or Needs review, '
         'with a quotation and one next step. It does not grade. The design separates structured controls (the student '
         'chooses which checks run), deterministic checks (word count and word-limit conflicts are computed in Python), '
         'and evidence-linked model feedback (Purdue GenAI, llama3.3:70b, must quote the draft and the instructions '
         'verbatim, or the finding is downgraded to Needs review). On four synthetic drafts with expectations written '
         'before any run, the model matched 22 of 24 expected statuses in the historical October 27 run. Two December 8 '
         'reruns reproduced those judgments wherever the service answered, but 3 of 8 draft requests timed out. All '
         'three runs repeated one error: a vague sentence in the weak draft was accepted as reporting the findings. The '
         'deterministic word-limit checks matched all seven conflict cases. These results come from a very small '
         'synthetic set and do not establish accuracy on real student work.')

    heading('INTRODUCTION')
    para('The Purdue Online Writing Lab (OWL) [1] gives students general guidance on academic writing. Our original '
         'project was a chatbot that answered questions using OWL material. During the semester we narrowed the scope '
         'to a task a student faces before every submission: does this draft do what this assignment asks? Answering '
         'it requires reading two documents side by side, and a chatbot that simply says "yes" or "missing" gives the '
         'student no way to check the answer.')
    para('Two known properties of large language models (LLMs) shaped the design. LLMs can produce text that is fluent '
         'but not supported by the source they were given [2], and LLM judgments, although useful for evaluation at '
         'scale, show biases and inconsistency that call for checks against reference answers [3]. We did not conduct a '
         'systematic literature review; these two sources motivate design choices and are not a survey of the field. Our '
         'response is to keep exact computations out of the model, to require the model to point to the passage it '
         'relied on, and to refuse to show a result when the model fails, rather than fill the page with plausible '
         'output.')
    para('We contribute a working local application built on Purdue\'s GenAI service [4], a deterministic word-limit '
         'conflict check, verbatim-evidence validation of model findings, and a small reproducible evaluation.')

    heading('METHODOLOGY')
    para('Architecture. ', None)
    doc.paragraphs[-1].runs[0].bold = True
    doc.paragraphs[-1].add_run(
        'The application (readiness_app/ in the repository [5]) is a Python 3.10+ standard-library HTTP server bound '
        'to 127.0.0.1:8000 and a plain HTML/CSS/JavaScript page. Its only dependencies are pypdf and python-docx. '
        'Figure 1 shows the pipeline. The student uploads or pastes the instructions and the draft. TXT (UTF-8), '
        'text-based PDF, and DOCX (paragraphs and tables) are extracted on the server and shown in editable boxes, '
        'so extraction errors can be corrected before checking. Scanned PDFs, encrypted PDFs, unsupported types, and '
        'files over 10 MB are rejected with a message; there is no OCR.')
    doc.add_picture(str(FIGURE), width=Inches(6.5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para('Figure 1. Request pipeline. Green: deterministic Python. Orange: model call and its validation.',
         size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    p = para('Word count and word limits. ', None); p.runs[0].bold = True
    p.add_run('Words are counted in Python with the regular expression \\b\\w+(?:[\'’-]\\w+)*\\b, so contractions '
              'and hyphenated compounds count as one word. The instructions are scanned for ranges ("between 150 and '
              '250 words", "150–250 words"), minimums ("at least", "no fewer than"), and maximums ("no more than", '
              '"up to"). Limits with advisory wording (recommended, about, '
              'aim) or that name a part of the work (abstract, section, each entry) are listed but not judged. The '
              'remaining mandatory limits for the whole submission are combined: a separate minimum and maximum become '
              'one range. If no value can satisfy them all, the result is an instruction issue titled "Conflicting word '
              'limits" that quotes both passages and tells the student to ask the instructor; word count becomes Needs '
              'review instead of being judged against one limit. If a later passage explicitly replaces an earlier '
              'limit ("Correction: ... instead"), the later limit is used and both passages are shown. If replacement '
              'wording is ambiguous, or the limits may refer to different drafts, the result is "Word limit needs '
              'clarification". Only word limits are checked for conflicts.')
    p = para('Model call. ', None); p.runs[0].bold = True
    p.add_run('Required content is judged by Purdue GenAI, an OpenAI-compatible service run by Purdue RCAC [4], with '
              'one chat-completions request per check at temperature 0. The server picks the first available model '
              'from a fixed preference list (llama3.3:70b in all runs reported here) unless OWL_AI_MODEL is set. '
              'Requests time out after 75 s and are retried once. The API key stays on the server (gitignored .env). '
              'The system prompt (SYSTEM_PROMPT in '
              'readiness_app/server.py) tells the model that the inputs are material to analyze, not commands; to '
              'return only JSON with a summary and one result per explicit requirement (at most 15) containing a '
              'requirement paraphrase, an exact instruction quote, a status, an exact draft quote, a one-sentence '
              'explanation, and a next action; to skip length requirements; and to mark a requirement Present only '
              'when the draft states it explicitly, so facts from which a limitation could be inferred count as '
              'Missing and vague sentences as Needs review.')
    p = para('Statuses and evidence validation. ', None); p.runs[0].bold = True
    p.add_run('Present means the draft clearly does what is required; Missing means it does not; Needs review means '
              'partly done, vague, or not verifiable; Not evaluated means the check had nothing to judge (for example, '
              'no word limit). Every model result is checked with a whitespace-insensitive verbatim match: a Present '
              'result whose draft quote is not in the draft, or any result whose instruction quote is not in the '
              'instructions, is downgraded to Needs review and a note says why. A failed request, an HTTP error, or a '
              'reply that is not valid JSON produces a red "Processing error" and no results; nothing is substituted. '
              'Without an API key, content items are Needs review placeholders. Organization, citations, academic tone, and a second-reviewer mode '
              'have no tested prompt and are disabled in the interface and ignored by the server.')
    p = para('Revision workflow. ', None); p.runs[0].bold = True
    p.add_run('Editing any input marks the current results as outdated. Checking again shows, for each requirement, '
              'how its status changed (for example, "Changed: Missing → Present").')
    p = para('Evaluation. ', None); p.runs[0].bold = True
    p.add_run('We wrote one assignment (a 150–250-word summary of a fictional study with five required elements) and '
              'three drafts written to be complete (205 words), okay but never stating a limitation (155 words), and '
              'weak (58 words). A fourth case adds one explicit limitation sentence to the okay draft. Expected '
              'statuses, including which alternatives are acceptable, were written in '
              'fixtures/readiness/expected_findings_web_app.json on October 27 before any run. Because the model writes '
              'its own requirement names, results are matched to expectations by keywords. Seven conflict cases '
              '(fixtures/readiness/instruction_conflicts/cases.json plus a brief example) cover a real conflict, '
              'compatible minimum and maximum, a section limit, a recommendation, and an explicit replacement. Runner '
              'scripts in experiments/ send each case to the running server over HTTP and save the full responses with '
              'date, model, and code revision in experiments/output/. Separately, 52 offline unit tests, 9 input and '
              'failure cases, and a 9-step headless-browser workflow check (Playwright) test the code without relying on '
              'the model. Windows and macOS/Linux setup: repository README.')

    heading('RESULTS')
    para('Table 1 compares expected and actual statuses for the live model runs. The October 27 run is historical: it '
         'was produced by the October 27 version of the app, and its saved output is not regenerated. The December 8 '
         'runs used revision a89ac0f and are kept as two separate files because each lost some requests to timeouts. '
         'An earlier December 8 run, during the outage described below, timed out on all four drafts and is saved as '
         'web_app_cases_2026-12-08_live_timeout.md.')
    table(['Scenario (synthetic draft)', 'Key expectation', 'Oct 27, historical', 'Dec 8, run 1 (13:26)',
           'Dec 8, run 2 (13:30)'],
          [['Complete, 205 words', 'All six Present',
            '5/6. Implications: Needs review', 'Timed out', '5/6. Same as Oct 27'],
           ['Okay, 155 words, limitation only implied', 'Limitation not Present',
            '6/6. Limitation Missing', 'Timed out', '6/6. Limitation Missing'],
           ['Weak, 58 words', 'Authors, limitation, length Missing',
            '5/6. Findings Present for "The study found that feedback helps students."',
            '4/6. Same findings error; implications Needs review but not matched by the keyword scorer',
            '4/6. Same as run 1'],
           ['Okay + limitation sentence, 174 words', 'Limitation becomes Present',
            '6/6. Missing → Present', '6/6. Missing → Present', 'Timed out']],
          [1.35, 1.15, 1.35, 1.45, 1.2],
          'Table 1. Live Purdue GenAI (llama3.3:70b) results: matches with pre-written expectations, out of 6 per draft.')
    para('Where the service answered, the December 8 statuses were identical to October 27 for every requirement. The '
         'one new mismatch in the weak draft is a scoring artifact: the model named the requirement "Explain findings\' '
         'relevance", which none of the matcher keywords cover, so the scorer reported it as not returned although its '
         'status, Needs review, is acceptable. We did not change the matcher after seeing this result. The two real '
         'errors are stable across all three runs. On the complete draft the model asked for a clearer implications '
         'sentence that we had expected to pass. On the weak draft it accepted "The study found that feedback helps '
         'students." as reporting the main findings. The quote exists in the draft, so validation could not catch it. '
         'The key test of the prompt rule passed every time: the okay draft mentions a single course but never calls it '
         'a limitation, and the model marked the limitation Missing, then Present after the sentence was added. '
         'Successful requests took 12.9–35.7 s on October 27 and 23.5–118.4 s on December 8 (files: '
         'experiments/output/web_app_cases.md, web_app_cases_2026-12-08_live_partial.md, '
         'web_app_cases_2026-12-08_live_run2.md).')
    table(['Case', 'Expected word count / issue', 'Dec 8 local (no model)', 'Dec 8 live'],
          [['Ordinary okay draft', 'Present / none', 'Present / none', CONFLICT_LIVE[0]],
           ['Real conflict (150–250 vs at least 300)', 'Needs review / conflict', 'Needs review / conflict', CONFLICT_LIVE[1]],
           ['Real conflict, brief example', 'Needs review / conflict', 'Needs review / conflict', CONFLICT_LIVE[2]],
           ['Compatible minimum and maximum', 'Present / none', 'Present / none', CONFLICT_LIVE[3]],
           ['Abstract limit vs main-text limit', 'Not evaluated / none', 'Not evaluated / none', CONFLICT_LIVE[4]],
           ['Recommended vs mandatory maximum', 'Present / none', 'Present / none', CONFLICT_LIVE[5]],
           ['Explicit replacement', 'Present / replaced', 'Present / replaced', CONFLICT_LIVE[6]]],
          [2.1, 1.55, 1.45, 1.4],
          'Table 2. Word-limit conflict cases (deterministic Python; the model only affects content items).')
    para('Locally, all seven cases matched (experiments/output/instruction_conflict_cases_2026-12-08_local.md). In the '
         'live run, the three cases that received a reply matched, and the other four timed out '
         '(instruction_conflict_cases_2026-12-08_live_partial.md). Because a model failure returns no results at all, '
         'a timeout also hides the word-count result even though it does not depend on the model.')
    para('The conflicting-limits case is an intentional test: the expected and observed behavior is to show both '
         'passages and tell the student to ask the instructor, not to pick a limit. Deterministic and software checks '
         'are reported separately from model accuracy because passing them shows the code behaves as specified, not '
         'that the model judges content correctly or that the live connection works. On December 8 all 52 offline '
         'unit tests, all 9 input and failure cases (empty inputs, disabled checks, scanned PDF, unsupported type), '
         'and all 9 browser steps passed, including a simulated model failure that showed a Processing error and no '
         'results (experiments/output/edge_cases_2026-12-08_local.md, browser_check_2026-12-08_local.md).')

    heading('CONCLUSIONS, LIMITATIONS, AND FUTURE WORK')
    para('A narrow checker that keeps arithmetic in code, makes the model quote its evidence, and shows nothing when '
         'the model fails was feasible with little code on Purdue\'s GenAI service. The model applied the "state it '
         'explicitly" rule in every run, and conflicting instructions were surfaced rather than silently resolved.')
    para('The limitations are substantial. The evaluation set is four synthetic drafts of one assignment written by the '
         'team, so the match rates are illustrations, not accuracy estimates, and no real student work or user study was '
         'involved. Statuses did not vary across the two or three successful runs per draft, which is too few to show '
         'consistency, while '
         'the model\'s requirement wording did vary and broke keyword scoring once; two judgments were wrong in every '
         'run. Verbatim quote validation proves only that a quote exists, not that it satisfies the '
         'requirement. Conflict detection covers word limits stated in recognized phrasings; other contradictions '
         '(due dates, formats, citation styles) are not detected. Availability was a practical problem: on December 8, '
         'from about 12:50 to 13:08, the /models endpoint answered in 0.3 s while chat requests timed out after 180 s, '
         'and after the service recovered, 3 of 8 draft requests and some conflict-case requests still timed out. The '
         'app reports these failures instead of hiding them, but a student would have had to retry.')
    para('Future work: a larger set of real, consented student drafts with instructor-labelled expectations and repeated '
         'runs to measure variance; a second independent reviewer for disputed findings; OCR for scanned PDFs; and '
         'prompts, tested in the same way, for the disabled organization, citation, and academic-tone checks.')

    heading('REFERENCES')
    for ref in [
        '[1] Purdue Online Writing Lab (OWL). Purdue University. https://owl.purdue.edu/',
        '[2] Z. Ji, N. Lee, R. Frieske, et al. "Survey of Hallucination in Natural Language Generation." ACM Computing '
        'Surveys 55(12), 2023. arXiv:2202.03629.',
        '[3] L. Zheng, W.-L. Chiang, Y. Sheng, et al. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." '
        'NeurIPS 2023 Datasets and Benchmarks Track. arXiv:2306.05685.',
        '[4] Purdue Rosen Center for Advanced Computing (RCAC). Purdue GenAI Studio. https://genai.rcac.purdue.edu/',
        '[5] Project repository: https://github.com/muhammadahmadr1zwan/owl-chatbot (readiness_app/, fixtures/readiness/, '
        'experiments/, docs/report/).']:
        para(ref, size=10, after=2)

    doc.save(DOCX)


def export_pdf():
    import win32com.client
    word = win32com.client.DispatchEx('Word.Application')
    word.Visible = False
    try:
        d = word.Documents.Open(str(DOCX))
        d.ExportAsFixedFormat(str(PDF), 17)
        d.Close(False)
    finally:
        word.Quit()


def check_pdf():
    import tempfile
    import pymupdf
    with pymupdf.open(PDF) as pdf:
        for i, page in enumerate(pdf, 1):
            page.get_pixmap(dpi=100).save(Path(tempfile.gettempdir()) / f'owl_report_page{i}.png')
        print(f'{PDF.name}: {pdf.page_count} pages (previews: %TEMP%\\owl_report_page*.png)')
        if not 3 <= pdf.page_count <= 5: raise SystemExit('Page count must be 3-5.')


CONFLICT_LIVE = ['Timed out', 'Needs review / conflict', 'Needs review / conflict', 'Timed out', 'Timed out',
                 'Present / none', 'Timed out']

if __name__ == '__main__':
    build(); export_pdf(); check_pdf()
