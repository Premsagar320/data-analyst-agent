import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and display total page count:
    'Page X of Y' on all pages.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Running Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(50, letter[1] - 34, "LangGraph Data Analyst Agent — Architecture & Empirical Specification")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.75)
            self.line(50, letter[1] - 40, letter[0] - 50, letter[1] - 40)

        # Running Footer (all pages)
        page_str = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(letter[0] - 50, 28, page_str)
        self.drawString(50, 28, "Autonomous AI Engineering — Empirical Architecture Document (compare.py results)")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.75)
        self.line(50, 38, letter[0] - 50, 38)

        self.restoreState()


def build_pdf(filename="Data_Analyst_Agent_Architecture_Report.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=46,
        bottomMargin=46
    )

    styles = getSampleStyleSheet()

    # Custom Color Palette
    PRIMARY = colors.HexColor("#0F172A")    # Slate 900
    ACCENT = colors.HexColor("#1D4ED8")     # Blue 700
    SECONDARY = colors.HexColor("#0D9488")  # Teal 600
    TEXT_DARK = colors.HexColor("#1E293B")  # Slate 800
    TEXT_MUTED = colors.HexColor("#475569") # Slate 600
    BG_LIGHT = colors.HexColor("#F8FAFC")   # Slate 50
    BORDER_LIGHT = colors.HexColor("#E2E8F0")

    # Typography styles
    styles.add(ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=PRIMARY,
        spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=13.5,
        textColor=SECONDARY,
        spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        'MetaBox',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=11,
        textColor=TEXT_MUTED
    ))
    styles.add(ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=PRIMARY,
        spaceBefore=9,
        spaceAfter=4,
        keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11.5,
        textColor=TEXT_DARK,
        spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        'BodyDarkBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=11.5,
        textColor=TEXT_DARK,
        spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=TEXT_DARK,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=2.5
    ))
    styles.add(ParagraphStyle(
        'CodeSnippet',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7,
        leading=9.5,
        textColor=colors.HexColor("#0F172A")
    ))
    styles.add(ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=10.5,
        textColor=colors.HexColor("#1E3A8A")
    ))
    styles.add(ParagraphStyle(
        'TableHead',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=10,
        textColor=colors.white
    ))
    styles.add(ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7,
        leading=9.5,
        textColor=TEXT_DARK
    ))

    story = []

    # =========================================================================
    # PAGE 1: TITLE, EXECUTIVE SUMMARY & END-TO-END ARCHITECTURE
    # =========================================================================
    story.append(Paragraph("Data Analyst Agent — Full Architectural & Empirical Specification", styles['DocTitle']))
    story.append(Paragraph("Head-to-Head Benchmark: ReAct Tool Calling vs. Fixed Pipeline, Heuristic Fix Loops & Sandboxed Execution", styles['DocSubtitle']))

    meta_table_data = [
        [
            Paragraph("<b>Author / Engineer:</b> Premsagar", styles['MetaBox']),
            Paragraph("<b>Core Frameworks:</b> LangGraph, LangChain Core, Google GenAI SDK", styles['MetaBox'])
        ],
        [
            Paragraph("<b>Repository:</b> github.com/Premsagar320/data-analyst-agent", styles['MetaBox']),
            Paragraph("<b>LLM Model:</b> Gemini 3.5 Flash Lite via ChatGoogleGenerativeAI", styles['MetaBox'])
        ]
    ]
    meta_table = Table(meta_table_data, colWidths=[250, 266])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, BORDER_LIGHT),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_LIGHT),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceBefore=2, spaceAfter=5))

    story.append(Paragraph("1. Executive Overview & Design Philosophy", styles['SectionH1']))
    story.append(Paragraph(
        "Standard Large Language Model (LLM) analytical pipelines are fundamentally brittle. When prompted to generate Python code for tabular data, models routinely hallucinate non-existent column names, assume incorrect data types, fail on formatted currency/strings, or emit syntactically valid code that produces silent semantic errors (e.g. returning NaN or empty DataFrames).",
        styles['BodyDark']
    ))
    story.append(Paragraph(
        "This project engineers an <b>autonomous, self-correcting Data Analyst Agent</b> built upon a directed cyclic graph (<b>LangGraph</b>). Rather than executing a blind one-shot generation, the agent supports two switchable architectures (<b>USE_TOOLS=1</b> for a dynamic ReAct tool loop and <b>USE_TOOLS=0</b> for the original fixed pipeline). The agent operates through an iterative cognitive cycle: <b>Inspection &rarr; ReAct / Direct Generation &rarr; Sandboxed Execution &rarr; Self-Reflective Fix Loops &rarr; Plain-English Synthesis</b>.",
        styles['BodyDark']
    ))

    story.append(Paragraph("2. End-to-End System Architecture", styles['SectionH1']))
    story.append(Paragraph(
        "The system coordinates state transitions across 5 core nodes and 1 conditional router, wrapped in a telemetry layer:",
        styles['BodyDark']
    ))

    arch_flow = [
        [Paragraph("<b>Stage</b>", styles['TableHead']), Paragraph("<b>Component / Node</b>", styles['TableHead']), Paragraph("<b>Core Responsibility & Operational Logic</b>", styles['TableHead'])],
        [
            Paragraph("<b>START</b>", styles['TableCell']),
            Paragraph("<b>inspect_node</b>", styles['TableCell']),
            Paragraph("Reads target CSV via pandas. Computes structural summary (rows, columns, dtypes, null counts, head sample). Initializes execution state: <code>retries=0, error='', output='', history=[], tool_calls=0</code>. Sets tool context path.", styles['TableCell'])
        ],
        [
            Paragraph("<b>EXPLORE / GEN</b>", styles['TableCell']),
            Paragraph("<b>generate_node</b>", styles['TableCell']),
            Paragraph("If <code>USE_TOOLS=1</code>: Binds LangChain tools (<code>get_dataframe_summary</code>, <code>get_sample_rows</code>) via <code>bind_tools</code> in an internal ReAct loop. If <code>USE_TOOLS=0</code>: Emits pandas code via direct prompt without tool calls.", styles['TableCell'])
        ],
        [
            Paragraph("<b>EXECUTE</b>", styles['TableCell']),
            Paragraph("<b>execute_node</b> (runner.py)", styles['TableCell']),
            Paragraph("Passes code through regex security filters (blocked imports, eval, file I/O). Spawns an isolated Python subprocess with a 15s timeout. Performs semantic output verification (flags empty/NaN results).", styles['TableCell'])
        ],
        [
            Paragraph("<b>DECIDE</b>", styles['TableCell']),
            Paragraph("<b>route()</b> (Conditional)", styles['TableCell']),
            Paragraph("State evaluation. If error is empty &rarr; 'explain'. If <code>retries >= MAX_RETRIES (3)</code> &rarr; 'explain'. If <code>_last_line(current_err) == _last_line(prev_err)</code> (stale loop short-circuit) &rarr; 'explain'. Else &rarr; 'fix'.", styles['TableCell'])
        ],
        [
            Paragraph("<b>REFINE</b>", styles['TableCell']),
            Paragraph("<b>fix_node</b>", styles['TableCell']),
            Paragraph("Formats prior attempts into an explicit 'MUST NOT BE REPEATED' block (excluding the latest failure, which appears under 'Your latest code'). Increments <code>retries + 1</code>. Supports tools in mode 1.", styles['TableCell'])
        ],
        [
            Paragraph("<b>SYNTHESIZE</b>", styles['TableCell']),
            Paragraph("<b>explain_node &rarr; END</b>", styles['TableCell']),
            Paragraph("If code executed cleanly, synthesizes raw stdout into concise 1–2 sentence analytical answers. If retries were exhausted, delivers an honest diagnostic message detailing the final error.", styles['TableCell'])
        ]
    ]
    t_arch = Table(arch_flow, colWidths=[65, 115, 336])
    t_arch.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('BOX', (0,0), (-1,-1), 1, BORDER_LIGHT),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_arch)

    # Force clean page break to Page 2
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: STATE CONTRACT & THE SMARTER FIX LOOP
    # =========================================================================
    story.append(Paragraph("3. State Definition & Typed Data Contract", styles['SectionH1']))
    story.append(Paragraph(
        "LangGraph manages state immutability and transitions via a strongly typed dictionary inheriting from <code>typing.TypedDict</code>. The schema maintains complete transparency across all nodes and edges:",
        styles['BodyDark']
    ))

    code_state = """class AgentState(TypedDict):
    csv_path: str      # Filesystem path to target CSV dataset
    question: str      # User's analytical question in natural language
    summary: str       # Initial structural summary (columns, types, missing, head)
    code: str          # Current Python pandas script generated by the agent
    output: str        # Raw captured stdout from subprocess execution
    error: str         # Captured traceback / stderr or semantic validation error
    retries: int       # Monotonically increasing attempt counter (0 to 3)
    answer: str        # Final synthesized natural language explanation
    history: list      # Chronological failed attempts: [{"code": str, "error": str}, ...]
    tool_calls: int    # Total count of tool calls executed during this run"""

    t_code = Table([[Paragraph(code_state.replace("\n", "<br/>").replace(" ", "&nbsp;"), styles['CodeSnippet'])]], colWidths=[516])
    t_code.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, BORDER_LIGHT),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_code)
    story.append(Spacer(1, 6))

    story.append(Paragraph("4. The Evolution & Engineering of the Smarter Fix Loop", styles['SectionH1']))
    story.append(Paragraph(
        "In basic agentic workflows, error recovery is typically implemented as a naive retry loop: passing the latest error back into the prompt. In practice, LLMs frequently get trapped in <b>regenerative oscillation</b>—producing the exact same broken fix or a minor syntax variant that fails with the identical underlying error.",
        styles['BodyDark']
    ))
    story.append(Paragraph("<b>Key Upgrades Implemented in agent.py:</b>", styles['BodyDarkBold']))

    story.append(Paragraph("&bull; <b>Persistent History Accumulation & Deduplication:</b> Every failed code snippet and its corresponding error message is recorded in <code>state['history']</code>. In <code>fix_node</code>, prior attempts (before the current failure) are formatted into an explicit section titled <i>'The following fixes have already been tried and MUST NOT be repeated'</i>, while the current error appears cleanly under 'Your latest code'.", styles['BulletText']))
    story.append(Paragraph("&bull; <b>Semantic Stale-Error Detection (<code>_last_line</code>):</b> Full tracebacks vary from run to run due to temporary file paths, line offsets, and system memory addresses. Comparing full tracebacks fails to catch stuck loops. We introduced an extraction helper that parses only the final non-empty line (the core exception class and message, e.g., <code>KeyError: 'revenue'</code>).", styles['BulletText']))
    story.append(Paragraph("&bull; <b>Early Short-Circuiting in <code>route()</code>:</b> If the current error's exception message matches the previous attempt's error message, the router terminates the retry loop immediately and routes to <code>explain_node</code>, preventing wasted tokens, API costs, and latency.", styles['BulletText']))

    callout_text = "<b>Engineering Design Rationale:</b> The <code>_last_line</code> heuristic eliminates redundant LLM retries when an identical exception message occurs consecutively. In empirical testing, identical consecutive exception signatures indicate that the model is oscillating without making progress. Terminating the cycle early conserves tokens and reduces overall execution latency on failure cases."
    t_callout = Table([[Paragraph(callout_text, styles['CalloutText'])]], colWidths=[516])
    t_callout.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EFF6FF")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#93C5FD")),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_callout)
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>Heuristic Boundary Analysis (Interview FAQ):</b>", styles['BodyDarkBold']))
    story.append(Paragraph(
        "1. <b>Stopping too early:</b> If Attempt 1 converts <code>df['Age']</code> to float and fails with <code>ValueError</code>, and Attempt 2 fixes Age but fails on <code>df['Fare']</code> with the same <code>ValueError</code>, the router stops despite progress.<br/>"
        "2. <b>Failing to stop:</b> If the error message embeds changing values (e.g. <code>KeyError: 'Rev'</code> &rarr; <code>KeyError: 'rev'</code>), the strings differ and retries continue.<br/>"
        "3. <b>Unclassifiable errors:</b> The agent cannot distinguish a simple syntax typo (fixable) from an underlying data schema impossibility (unfixable without additional data).",
        styles['BodyDark']
    ))

    # Force clean page break to Page 3
    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: REACT TOOL CALLING, SAFETY & STREAMLIT UI
    # =========================================================================
    story.append(Paragraph("5. ReAct Tool Calling Architecture (tools.py & agent.py)", styles['SectionH1']))
    story.append(Paragraph(
        "A critical milestone was transitioning the agent from passive prompt descriptions into <b>active, model-driven tool execution</b>. We implemented official LangChain Core <code>@tool</code> decorators and API-level tool binding:",
        styles['BodyDark']
    ))

    tools_spec = [
        [Paragraph("<b>Tool Name</b>", styles['TableHead']), Paragraph("<b>Parameters</b>", styles['TableHead']), Paragraph("<b>Implementation & Analytical Value</b>", styles['TableHead'])],
        [
            Paragraph("<b>get_dataframe_summary</b>", styles['TableCell']),
            Paragraph("<i>None</i>", styles['TableCell']),
            Paragraph("Reads the active CSV and outputs row/column counts, exact column identifiers, pandas dtypes, and null counts per column. Eliminates column hallucination.", styles['TableCell'])
        ],
        [
            Paragraph("<b>get_sample_rows</b>", styles['TableCell']),
            Paragraph("<code>n: int = 5</code> (capped at 20)", styles['TableCell']),
            Paragraph("Outputs the first N rows as formatted text. Allows the model to inspect actual value formatting (e.g., detecting currency symbols, date formats, or dirty whitespace).", styles['TableCell'])
        ]
    ]
    t_tools = Table(tools_spec, colWidths=[125, 95, 296])
    t_tools.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('BOX', (0,0), (-1,-1), 1, BORDER_LIGHT),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_tools)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>The <code>_run_tool_loop</code> Execution Engine:</b> In <code>generate_node</code> and <code>fix_node</code> when <code>USE_TOOLS=1</code>, the LLM is initialized via <code>get_chat_llm().bind_tools(ANALYST_TOOLS)</code>. When invoked, Gemini returns an <code>AIMessage</code> containing structured <code>tool_calls</code>. The engine intercepts these calls, executes the local Python tool function, wraps results in a <code>ToolMessage</code>, and appends them back to the message thread. The loop cycles iteratively (up to 5 rounds) until the model satisfies its information requirements and outputs the final code snippet. We also enhanced <code>clean_code()</code> to handle list-of-block outputs natively.",
        styles['BodyDark']
    ))

    story.append(Paragraph("6. Sandboxed Execution & Defense-in-Depth (runner.py)", styles['SectionH1']))
    story.append(Paragraph(
        "Allowing an LLM to generate and run arbitrary code poses severe security and stability risks. <code>runner.py</code> establishes a multi-layer defense system prior to and during code execution:",
        styles['BodyDark']
    ))
    story.append(Paragraph("&bull; <b>Layer 1 — Regex Security Denylist (<code>check_code</code>):</b> Prior to execution, code is matched against strict regex patterns. Blocked items include OS/network imports (<code>os, sys, subprocess, shutil, socket, requests, urllib</code>), hazardous built-ins (<code>open, eval, exec, compile, __import__</code>), and state-mutating file exports (<code>to_csv, to_excel, to_parquet</code>).", styles['BulletText']))
    story.append(Paragraph("&bull; <b>Layer 2 — Subprocess Process Isolation:</b> Validated code is injected into a synthetic script loading <code>df = pd.read_csv(...)</code> and written to a secure temporary file. It is executed in an isolated OS subprocess via <code>subprocess.run([sys.executable, path], capture_output=True, timeout=15)</code>. A 15-second watchdog timer terminates infinite loops.", styles['BulletText']))
    story.append(Paragraph("&bull; <b>Layer 3 — Semantic Output Sanity Check (<code>check_output</code>):</b> A zero exit code does not guarantee correctness. If stdout is empty, <code>check_output</code> returns an error requiring <code>print()</code>. If stdout evaluates to <code>NaN, None, [], {}</code>, or contains <code>'Empty DataFrame'</code>, it triggers a semantic error requiring filter verification.", styles['BulletText']))

    story.append(Paragraph("7. Streamlit User Interface Integration (app.py)", styles['SectionH1']))
    story.append(Paragraph(
        "The web interface is decoupled cleanly from the underlying agent graph. The UI layer communicates exclusively through the compiled agent invocation signature: <code>app.invoke({'csv_path': path, 'question': question})</code>.",
        styles['BodyDark']
    ))
    story.append(Paragraph(
        "<b>Architectural Flow:</b> When a user uploads a CSV, Streamlit buffers the upload into a managed <code>tempfile.NamedTemporaryFile</code> and passes the path to the agent. During analysis, a visual spinner provides user feedback. Once complete, the UI parses the output dictionary: displaying <code>result['answer']</code> prominently, reporting <code>result['retries']</code> in a metric caption, and placing <code>result['code']</code> and <code>result['output']</code> inside collapsible disclosure expanders for full transparency without visual clutter.",
        styles['BodyDark']
    ))

    # Force clean page break to Page 4
    story.append(PageBreak())

    # =========================================================================
    # PAGE 4: TELEMETRY, BENCHMARKS & INTERVIEW DEFENSE
    # =========================================================================
    story.append(Paragraph("8. Telemetry, Metrics & Observability (logger.py & _LoggedApp)", styles['SectionH1']))
    story.append(Paragraph(
        "To ensure production observability, the compiled LangGraph application is wrapped in a custom decorator class <code>_LoggedApp</code>. Every invocation records execution metrics to <code>logs/runs.csv</code> with automatic header migration if the 'mode' column is missing:",
        styles['BodyDark']
    ))

    telemetry_spec = [
        [Paragraph("<b>Field Name</b>", styles['TableHead']), Paragraph("<b>Data Type</b>", styles['TableHead']), Paragraph("<b>Telemetry & Diagnostic Purpose</b>", styles['TableHead'])],
        [Paragraph("<b>timestamp</b>", styles['TableCell']), Paragraph("ISO 8601 UTC", styles['TableCell']), Paragraph("Chronological indexing and audit trail for run history.", styles['TableCell'])],
        [Paragraph("<b>model</b>", styles['TableCell']), Paragraph("string", styles['TableCell']), Paragraph("Tracks model identifier (gemini-3.5-flash-lite) for version benchmarking.", styles['TableCell'])],
        [Paragraph("<b>mode</b>", styles['TableCell']), Paragraph("string (tools/fixed)", styles['TableCell']), Paragraph("Records execution mode determined by the USE_TOOLS environment variable.", styles['TableCell'])],
        [Paragraph("<b>question</b>", styles['TableCell']), Paragraph("string", styles['TableCell']), Paragraph("Records exact user prompt to evaluate query complexity patterns.", styles['TableCell'])],
        [Paragraph("<b>retries</b>", styles['TableCell']), Paragraph("integer (0-3)", styles['TableCell']), Paragraph("Measures cognitive load and self-correction frequency.", styles['TableCell'])],
        [Paragraph("<b>seconds</b>", styles['TableCell']), Paragraph("float", styles['TableCell']), Paragraph("High-resolution latency benchmarking via <code>time.perf_counter()</code>.", styles['TableCell'])],
        [Paragraph("<b>had_error</b>", styles['TableCell']), Paragraph("binary (0/1)", styles['TableCell']), Paragraph("Failure tracking flag indicating whether retries were exhausted.", styles['TableCell'])]
    ]
    t_telem = Table(telemetry_spec, colWidths=[80, 80, 356])
    t_telem.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('BOX', (0,0), (-1,-1), 1, BORDER_LIGHT),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_telem)
    story.append(Spacer(1, 4))

    story.append(Paragraph("9. Empirical Head-to-Head Benchmark: Tools vs. Fixed Pipeline", styles['SectionH1']))
    story.append(Paragraph(
        "Using <code>compare.py</code>, both modes were tested across 46 total runs on identical questions in basic, hard, and titanic suites. Raw telemetry is saved to <code>compare_results.csv</code> and <code>compare_results.txt</code>:",
        styles['BodyDark']
    ))

    comp_spec = [
        [Paragraph("<b>Mode (USE_TOOLS)</b>", styles['TableHead']), Paragraph("<b>Accuracy</b>", styles['TableHead']), Paragraph("<b>Mean Latency</b>", styles['TableHead']), Paragraph("<b>Median Latency</b>", styles['TableHead']), Paragraph("<b>Mean Retries</b>", styles['TableHead']), Paragraph("<b>Mean Tools</b>", styles['TableHead'])],
        [
            Paragraph("<b>fixed</b> (USE_TOOLS=0)", styles['TableCell']),
            Paragraph("23/23 (100.0%)", styles['TableCell']),
            Paragraph("8.00s", styles['TableCell']),
            Paragraph("<b>2.83s</b>", styles['TableCell']),
            Paragraph("0.00", styles['TableCell']),
            Paragraph("0.00", styles['TableCell'])
        ],
        [
            Paragraph("<b>tools</b> (USE_TOOLS=1)", styles['TableCell']),
            Paragraph("23/23 (100.0%)", styles['TableCell']),
            Paragraph("7.08s", styles['TableCell']),
            Paragraph("4.80s", styles['TableCell']),
            Paragraph("0.00", styles['TableCell']),
            Paragraph("1.00", styles['TableCell'])
        ]
    ]
    t_comp = Table(comp_spec, colWidths=[105, 80, 80, 80, 85, 86])
    t_comp.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('BOX', (0,0), (-1,-1), 1, BORDER_LIGHT),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_comp)
    story.append(Spacer(1, 3))

    story.append(Paragraph(
        "<b>Empirical Takeaway:</b> Accuracy was identical across clean benchmarks (100% in both modes). Fixed mode had lower median latency (2.83s vs. 4.80s) because it avoids the round-trip overhead of tool execution. In tools mode, the agent systematically executed 1 inspection tool call before generating code on 100% of queries.<br/>"
        "<b>Messy Data Benchmark (eval_messy.py on data/messy.csv):</b> Both modes achieved 4/5 (80.0%) accuracy. Both parsed currency strings ($1,200) and space-padded numbers cleanly, but both failed an un-stripped whitespace category filter, proving neither mode replaces explicit data cleaning.",
        styles['BodyDark']
    ))

    story.append(Paragraph("10. Architectural Defensibility & Interview FAQ", styles['SectionH1']))
    story.append(Paragraph("<b>Q1: Why doesn't this system use a LangGraph Checkpointer (MemorySaver / SqliteSaver)?</b>", styles['BodyDarkBold']))
    story.append(Paragraph(
        "<b>Answer:</b> Checkpointers are designed for multi-turn conversational follow-ups (keyed by <code>thread_id</code>), distributed crash recovery, or Human-in-the-Loop pause/resume flows (<code>interrupt_before</code>). Our agent executes <b>atomic analytical queries</b>: state is passed in-memory across nodes during a single <code>app.invoke()</code> run. Adding a checkpointer would introduce database overhead without functional benefit for atomic runs.",
        styles['BodyDark']
    ))
    story.append(Paragraph("<b>Q2: How does the agent handle messy real-world data and unanswerable questions?</b>", styles['BodyDarkBold']))
    story.append(Paragraph(
        "<b>Answer:</b> 1) <i>Dirty formats:</i> Tools like <code>get_sample_rows</code> let the model spot string currency signs ($1,200) before generating code; if naive arithmetic fails, the fix loop catches <code>TypeError</code> and cleans the series. 2) <i>Unanswerable questions:</i> If a requested column does not exist, the model encounters <code>KeyError</code>. If repeated, the <code>_last_line</code> router short-circuits retries and routes to <code>explain_node</code>, delivering a clean explanation rather than crashing.",
        styles['BodyDark']
    ))
    story.append(Spacer(1, 4))

    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_LIGHT, spaceBefore=2, spaceAfter=4))
    story.append(Paragraph(
        "<i>Report generated for portfolio review, technical due diligence, and system documentation. Source code, evaluation suites, and commit logs maintained at github.com/Premsagar320/data-analyst-agent.</i>",
        styles['MetaBox']
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {filename}")

if __name__ == "__main__":
    build_pdf()
