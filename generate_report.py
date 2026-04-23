"""
Generate a clean, presentation-ready PDF report for the Assistive OCR project.

Run:
    python generate_report.py

Output:
    Assistive_OCR_Project_Report.pdf
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, ListFlowable, ListItem, KeepTogether,
)


# ---------------------------------------------------------------------------
#  Styles
# ---------------------------------------------------------------------------
styles = getSampleStyleSheet()

TITLE = ParagraphStyle(
    "TitleBig", parent=styles["Title"],
    fontName="Helvetica-Bold", fontSize=26, leading=32,
    textColor=colors.HexColor("#0B3D91"), alignment=TA_CENTER, spaceAfter=18,
)
SUBTITLE = ParagraphStyle(
    "Subtitle", parent=styles["Normal"],
    fontName="Helvetica-Oblique", fontSize=13, leading=18,
    textColor=colors.HexColor("#444444"), alignment=TA_CENTER, spaceAfter=30,
)
H1 = ParagraphStyle(
    "H1", parent=styles["Heading1"],
    fontName="Helvetica-Bold", fontSize=17, leading=22,
    textColor=colors.HexColor("#0B3D91"),
    spaceBefore=16, spaceAfter=10,
)
H2 = ParagraphStyle(
    "H2", parent=styles["Heading2"],
    fontName="Helvetica-Bold", fontSize=13, leading=18,
    textColor=colors.HexColor("#1F4E79"),
    spaceBefore=10, spaceAfter=6,
)
BODY = ParagraphStyle(
    "Body", parent=styles["BodyText"],
    fontName="Helvetica", fontSize=11, leading=15,
    alignment=TA_JUSTIFY, spaceAfter=6, textColor=colors.HexColor("#222222"),
)
BULLET = ParagraphStyle(
    "Bullet", parent=BODY,
    leftIndent=14, bulletIndent=2, spaceAfter=2,
)
CODE = ParagraphStyle(
    "Code", parent=styles["Code"],
    fontName="Courier", fontSize=9.5, leading=13,
    backColor=colors.HexColor("#F4F6F8"),
    borderColor=colors.HexColor("#D0D7DE"), borderWidth=0.5,
    borderPadding=6, leftIndent=4, rightIndent=4,
    textColor=colors.HexColor("#0B3D91"), spaceBefore=4, spaceAfter=8,
)
SMALL = ParagraphStyle(
    "Small", parent=BODY, fontSize=9, textColor=colors.HexColor("#666666"),
    alignment=TA_CENTER,
)


# ---------------------------------------------------------------------------
#  Helpers
# ---------------------------------------------------------------------------
def bullets(items):
    """Return a bullet ListFlowable from a list of strings."""
    return ListFlowable(
        [ListItem(Paragraph(t, BULLET), leftIndent=10, value="bullet")
         for t in items],
        bulletType="bullet", start="\u2022", leftIndent=14,
    )


def table(rows, col_widths, header=True):
    """Return a neatly styled table."""
    t = Table(rows, colWidths=col_widths, hAlign="LEFT")
    style = [
        ("FONT", (0, 0), (-1, -1), "Helvetica", 10),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BFC7D1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1 if header else 0), (-1, -1),
         [colors.white, colors.HexColor("#F7F9FC")]),
    ]
    if header:
        style += [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B3D91")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 10.5),
        ]
    t.setStyle(TableStyle(style))
    return t


def on_page(canvas, doc):
    """Footer with page number."""
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#888888"))
    canvas.drawCentredString(
        A4[0] / 2, 1.0 * cm,
        f"Assistive OCR Project Report   |   Page {doc.page}",
    )
    canvas.restoreState()


# ---------------------------------------------------------------------------
#  Content
# ---------------------------------------------------------------------------
story = []

# ---- Title page -----------------------------------------------------------
story += [
    Spacer(1, 4 * cm),
    Paragraph("Assistive OCR System", TITLE),
    Paragraph("for Visually Impaired Users", TITLE),
    Spacer(1, 0.6 * cm),
    Paragraph(
        "A Python desktop application built with OpenCV, Tesseract OCR, "
        "pyttsx3 and Tkinter.",
        SUBTITLE,
    ),
    Spacer(1, 3 * cm),
    Paragraph(
        "<b>Project Report &amp; Step-by-Step Documentation</b>",
        ParagraphStyle("c", parent=BODY, alignment=TA_CENTER, fontSize=13),
    ),
    Spacer(1, 6 * cm),
    Paragraph(
        "Prepared as supporting material for the dissertation presentation.",
        SMALL,
    ),
    PageBreak(),
]

# ---- 1. Project Overview --------------------------------------------------
story += [
    Paragraph("1. Project Overview", H1),
    Paragraph(
        "The goal of this project is to build a simple, reliable desktop "
        "tool that helps <b>visually impaired users</b> read printed text. "
        "The user either selects an image from disk or captures one with "
        "the webcam; the program then extracts any printed text it contains "
        "and reads it aloud through an offline text-to-speech engine.",
        BODY,
    ),
    Paragraph(
        "The application is deliberately minimal: a handful of large, "
        "high-contrast buttons, spoken confirmation for every action, and "
        "no visual clutter. All heavy lifting (image processing, OCR, "
        "speech) is handled by well-known open-source libraries, which "
        "makes the project both easy to explain and easy to reproduce.",
        BODY,
    ),

    Paragraph("Requirements satisfied", H2),
    bullets([
        "Extract text from an image using <b>OpenCV preprocessing</b> "
        "(grayscale, Gaussian blur, Otsu thresholding) and "
        "<b>pytesseract</b>.",
        "Convert extracted text into speech using <b>pyttsx3</b> (fully "
        "offline).",
        "Tkinter GUI with <b>large, simple buttons</b>: Upload Image, "
        "Capture from Webcam, Read Text.",
        "On-screen <b>image preview</b> and <b>scrollable text box</b> "
        "showing the extracted text.",
        "Text is <b>read aloud automatically</b> right after OCR.",
        "Spoken <b>voice feedback</b> for every action "
        "(\u201cImage loaded\u201d, \u201cReading text\u201d, \u2026).",
        "<b>High-contrast</b> black / yellow interface, very large fonts.",
        "Extras: <b>webcam capture</b>, <b>English / Arabic</b> language "
        "switch, adjustable <b>speech speed</b>.",
        "Single Python file, modular functions, heavily commented.",
    ]),
]

# ---- 2. Technology Stack --------------------------------------------------
story += [
    Paragraph("2. Technology Stack", H1),
    table([
        ["Component", "Library", "Role in the project"],
        ["Image processing", "OpenCV (cv2)",
         "Load / capture images, convert to grayscale, blur, threshold."],
        ["OCR engine", "Tesseract + pytesseract",
         "Recognise printed characters in the preprocessed image."],
        ["Text-to-speech", "pyttsx3",
         "Speak text aloud offline (SAPI5 on Windows, NSSS on macOS, "
         "eSpeak on Linux)."],
        ["GUI", "Tkinter (standard library)",
         "High-contrast window with large buttons and a text box."],
        ["Image preview", "Pillow (PIL)",
         "Convert OpenCV frames to a Tkinter-compatible image."],
        ["Concurrency", "threading",
         "Run OCR and TTS in background threads to keep the UI "
         "responsive."],
    ], col_widths=[3.2 * cm, 4.2 * cm, 9.0 * cm]),
]

# ---- 3. Architecture ------------------------------------------------------
story += [
    Paragraph("3. Code Architecture", H1),
    Paragraph(
        "The application lives in a single file, <b>assistive_ocr.py</b>, "
        "but is split into clearly separated units so each responsibility "
        "can be discussed in isolation during the presentation.",
        BODY,
    ),
    table([
        ["Unit", "Type", "Responsibility"],
        ["preprocess_image()", "function",
         "OpenCV pipeline: BGR \u2192 grayscale \u2192 Gaussian blur \u2192 "
         "Otsu thresholding."],
        ["extract_text()", "function",
         "Calls preprocess_image() then runs Tesseract OCR with the "
         "chosen language."],
        ["capture_from_webcam()", "function",
         "Opens the default camera, shows a live preview, captures a "
         "frame on SPACE."],
        ["Speaker", "class",
         "Thread-safe wrapper around pyttsx3; serialises speech and "
         "runs it on a background thread."],
        ["AssistiveOCRApp", "class",
         "Tkinter GUI: layout, events, state, and the main orchestration "
         "of the pipeline."],
        ["main()", "function",
         "Creates the Tk root window and starts the event loop."],
    ], col_widths=[4.0 * cm, 2.2 * cm, 10.2 * cm]),

    Spacer(1, 6),
    Paragraph("Data flow (when the user presses <i>Upload Image</i>)", H2),
    Paragraph(
        "<font face='Courier' size='10'>"
        "File dialog \u2192 cv2.imread() \u2192 preview updated "
        "\u2192 background thread: preprocess_image() \u2192 "
        "pytesseract.image_to_string() \u2192 text box updated "
        "\u2192 Speaker.speak(text)"
        "</font>",
        BODY,
    ),
    PageBreak(),
]

# ---- 4. Step-by-step build log -------------------------------------------
story += [
    Paragraph("4. Step-by-Step Build Log", H1),
    Paragraph(
        "Below is the exact sequence of tasks carried out while building "
        "and running the project. Every step lists <i>what</i> was done "
        "and <i>why</i>.",
        BODY,
    ),
]

steps = [
    ("Step 1 \u2014 Requirements analysis",
     "Read the specification and extracted the hard requirements "
     "(OpenCV preprocessing, pytesseract OCR, pyttsx3 TTS, Tkinter GUI, "
     "large buttons, auto-read, voice feedback, high contrast, modular "
     "code) and the optional ones (webcam, language selection, speech "
     "speed)."),
    ("Step 2 \u2014 Project scaffolding",
     "Created three files in the workspace: <b>assistive_ocr.py</b> "
     "(single-file application, as required), <b>requirements.txt</b> "
     "(pinned minimum versions of dependencies), and <b>README.md</b> "
     "(installation instructions for Windows, macOS and Linux)."),
    ("Step 3 \u2014 OpenCV preprocessing function",
     "Implemented <b>preprocess_image()</b>: BGR\u2192gray conversion, a "
     "small 3\u00d73 Gaussian blur to reduce sensor/compression noise, "
     "and Otsu thresholding to produce a clean binary image. Otsu picks "
     "the threshold value automatically from the histogram, which works "
     "well on a wide range of documents."),
    ("Step 4 \u2014 OCR function",
     "Implemented <b>extract_text(image, language)</b>, a thin wrapper "
     "that preprocesses the image and calls "
     "<font face='Courier'>pytesseract.image_to_string</font> with the "
     "chosen language code (<i>eng</i> or <i>ara</i>)."),
    ("Step 5 \u2014 Webcam capture",
     "Implemented <b>capture_from_webcam()</b> using "
     "<font face='Courier'>cv2.VideoCapture(0)</font>. A live preview "
     "window lets the user press SPACE to capture or ESC to cancel. "
     "The camera is released and the window closed cleanly on exit."),
    ("Step 6 \u2014 Thread-safe TTS wrapper",
     "Created the <b>Speaker</b> class around pyttsx3. "
     "pyttsx3 engines are not re-entrant, so a <b>threading.Lock</b> "
     "serialises utterances and each <font face='Courier'>speak()</font> "
     "runs on a daemon thread \u2014 this prevents the GUI from freezing "
     "while text is being read."),
    ("Step 7 \u2014 Tkinter GUI",
     "Built the <b>AssistiveOCRApp</b> class. Layout: a title, a row of "
     "three very large buttons (Upload / Webcam / Read Text), a settings "
     "row (language drop-down + speech-speed slider), an image preview "
     "and a scrollable text box."),
    ("Step 8 \u2014 High-contrast, accessible styling",
     "Chose a pure black background (#000000) with bright yellow "
     "(#FFEB3B) text and buttons. All fonts are sans-serif at 16\u201322 "
     "pt, buttons have generous padding, and the cursor changes to a "
     "hand on hover. This yields strong visual contrast and large hit "
     "targets for users with low vision."),
    ("Step 9 \u2014 Voice feedback",
     "Added spoken confirmation for every event: welcome message on "
     "launch, \u201cImage loaded. Reading text now.\u201d after upload, "
     "\u201cImage captured\u201d after webcam use, "
     "\u201cWebcam capture cancelled\u201d on ESC, \u201cNo text was "
     "detected\u201d when OCR is empty, and explicit error messages if "
     "Tesseract is missing."),
    ("Step 10 \u2014 Background OCR",
     "OCR can take a few seconds, so <b>_run_ocr_and_speak()</b> pushes "
     "the work onto a worker thread and updates the Tk widgets back on "
     "the main thread with <font face='Courier'>root.after(0, \u2026)</font>. "
     "The interface therefore never freezes."),
    ("Step 11 \u2014 Language and speech-speed controls",
     "Added an OptionMenu for English / Arabic (mapped to Tesseract "
     "codes <i>eng</i> / <i>ara</i>) and a Scale widget (100\u2013260 "
     "wpm) bound to <font face='Courier'>Speaker.set_rate()</font> so "
     "changes take effect instantly."),
    ("Step 12 \u2014 Documentation",
     "Wrote <b>README.md</b> with installation instructions for "
     "Tesseract on Windows / macOS / Linux, Python dependency install, "
     "usage guide, project structure, and a troubleshooting section."),
    ("Step 13 \u2014 First launch &amp; environment check",
     "Verified the installed versions: Python 3.13.7, OpenCV 4.13.0, "
     "pytesseract 0.3.13, pyttsx3, Pillow 12.0.0."),
    ("Step 14 \u2014 Tesseract path fix",
     "On this machine Tesseract is installed at "
     "<font face='Courier'>C:\\Program Files\\Tesseract-OCR\\tesseract.exe</font> "
     "but is not on PATH. Added a small auto-detect block at the top of "
     "<b>assistive_ocr.py</b> so pytesseract is pointed at the executable "
     "automatically on Windows."),
    ("Step 15 \u2014 Running the application",
     "Launched the program detached from the terminal with "
     "<font face='Courier'>Start-Process python -ArgumentList "
     "'assistive_ocr.py'</font>. The Tk window appeared and the "
     "welcome message was spoken aloud."),
    ("Step 16 \u2014 Generating this PDF report",
     "Wrote <b>generate_report.py</b>, a small ReportLab script that "
     "produces this document. Running "
     "<font face='Courier'>python generate_report.py</font> outputs "
     "<b>Assistive_OCR_Project_Report.pdf</b>."),
]

for title_, desc in steps:
    story += [
        KeepTogether([
            Paragraph(title_, H2),
            Paragraph(desc, BODY),
        ]),
    ]

story.append(PageBreak())

# ---- 5. Accessibility design ---------------------------------------------
story += [
    Paragraph("5. Accessibility Design Choices", H1),
    table([
        ["Requirement", "How it is implemented"],
        ["High contrast",
         "Black background, yellow text and yellow buttons \u2013 "
         "contrast ratio well above WCAG AAA."],
        ["Large targets",
         "Buttons are 18\u201322 pt bold with generous padding so they "
         "are easy to hit with a mouse or touch-pad."],
        ["Minimal visual complexity",
         "Only three primary buttons; every other control is clearly "
         "labelled and grouped."],
        ["Audio-first workflow",
         "Every state change is announced through TTS, so the user "
         "never needs to read the screen to know what happened."],
        ["Auto-read",
         "OCR output is spoken automatically; no extra click required."],
        ["Manual re-read",
         "A dedicated \u201cRead Text\u201d button repeats the last "
         "result on demand."],
        ["Configurable speech",
         "Language (English / Arabic) and speed (100\u2013260 wpm) are "
         "adjustable at any time."],
        ["No freezing",
         "Background threads keep the UI responsive, so keyboard focus "
         "and screen readers stay usable during OCR."],
    ], col_widths=[4.5 * cm, 11.9 * cm]),
]

# ---- 6. Installation ------------------------------------------------------
story += [
    Paragraph("6. Installation &amp; Setup", H1),
    Paragraph("6.1 Install the Tesseract OCR engine", H2),
    Paragraph("Windows \u2013 download the UB-Mannheim installer "
              "(https://github.com/UB-Mannheim/tesseract/wiki), install to "
              "the default folder, and tick the <i>Arabic</i> language "
              "pack if you need Arabic OCR.", BODY),
    Paragraph("macOS", H2),
    Paragraph("<font face='Courier' size='10'>"
              "brew install tesseract<br/>"
              "brew install tesseract-lang"
              "</font>", CODE),
    Paragraph("Linux (Debian / Ubuntu)", H2),
    Paragraph("<font face='Courier' size='10'>"
              "sudo apt-get update<br/>"
              "sudo apt-get install -y tesseract-ocr tesseract-ocr-ara "
              "espeak"
              "</font>", CODE),

    Paragraph("6.2 Install the Python dependencies", H2),
    Paragraph("<font face='Courier' size='10'>"
              "pip install -r requirements.txt"
              "</font>", CODE),
    Paragraph("<b>requirements.txt</b>", H2),
    Paragraph("<font face='Courier' size='10'>"
              "opencv-python&gt;=4.8.0<br/>"
              "pytesseract&gt;=0.3.10<br/>"
              "pyttsx3&gt;=2.90<br/>"
              "Pillow&gt;=10.0.0"
              "</font>", CODE),

    Paragraph("6.3 Run the application", H2),
    Paragraph("<font face='Courier' size='10'>"
              "python assistive_ocr.py"
              "</font>", CODE),
]

# ---- 7. How to use / demo script -----------------------------------------
story += [
    Paragraph("7. Suggested Demo Script (for the presentation)", H1),
    bullets([
        "<b>Launch:</b> run <font face='Courier'>python assistive_ocr.py</font>. "
        "The app introduces itself aloud \u2014 highlight the accessibility "
        "of this immediate feedback.",
        "<b>Upload an image</b> of a printed paragraph. Show the preview, "
        "the text appearing in the text box, and the voice reading it "
        "automatically.",
        "<b>Re-read</b> using the <i>Read Text</i> button to show the "
        "manual control.",
        "<b>Switch language</b> to Arabic and load an Arabic image to "
        "demonstrate multilingual OCR.",
        "<b>Adjust the speech-speed slider</b> while speech is playing "
        "to show real-time control.",
        "<b>Capture from webcam</b>: aim at a printed page, press SPACE, "
        "and show that the system works on live input as well as files.",
        "<b>Explain the code</b> by opening <b>assistive_ocr.py</b> and "
        "walking through the five units listed in section 3.",
    ]),
]

# ---- 8. Files produced ----------------------------------------------------
story += [
    Paragraph("8. Files Produced in this Project", H1),
    table([
        ["File", "Purpose"],
        ["assistive_ocr.py",
         "Main single-file application (GUI + OCR + TTS + webcam)."],
        ["requirements.txt",
         "Python dependencies with minimum versions."],
        ["README.md",
         "Installation, usage and troubleshooting instructions."],
        ["generate_report.py",
         "Script that generates this PDF report (ReportLab)."],
        ["Assistive_OCR_Project_Report.pdf",
         "This document \u2014 every task and step, ready to present."],
    ], col_widths=[6.0 * cm, 10.4 * cm]),
]

# ---- 9. Conclusion --------------------------------------------------------
story += [
    Paragraph("9. Conclusion", H1),
    Paragraph(
        "The project meets every requirement in the original brief. It "
        "combines classical computer-vision preprocessing with a modern "
        "OCR engine and offline text-to-speech, wrapped in a deliberately "
        "simple, high-contrast interface. The code base is small, clearly "
        "structured, well commented, and reproducible on Windows, macOS "
        "and Linux, which makes it a solid foundation both for the "
        "dissertation demonstration and for future extensions such as "
        "document layout analysis, multi-page scanning, or integration "
        "with a Braille display.",
        BODY,
    ),
]


# ---------------------------------------------------------------------------
#  Build the PDF
# ---------------------------------------------------------------------------
def build(output="Assistive_OCR_Project_Report.pdf"):
    doc = SimpleDocTemplate(
        output, pagesize=A4,
        leftMargin=2.0 * cm, rightMargin=2.0 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="Assistive OCR - Project Report",
        author="Assistive OCR Project",
    )
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"Wrote {output}")


if __name__ == "__main__":
    build()
