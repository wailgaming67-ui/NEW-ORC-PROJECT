"""
Generate a detailed PDF that shows every function / class in
assistive_ocr.py together with a plain-English explanation.

Run:
    python generate_code_explanation.py

Output:
    Assistive_OCR_Code_Explanation.pdf
"""

from html import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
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
    textColor=colors.HexColor("#0B3D91"), spaceBefore=14, spaceAfter=8,
)
H2 = ParagraphStyle(
    "H2", parent=styles["Heading2"],
    fontName="Helvetica-Bold", fontSize=13.5, leading=18,
    textColor=colors.HexColor("#1F4E79"), spaceBefore=10, spaceAfter=4,
)
H3 = ParagraphStyle(
    "H3", parent=styles["Heading3"],
    fontName="Helvetica-Bold", fontSize=11.5, leading=15,
    textColor=colors.HexColor("#333333"), spaceBefore=6, spaceAfter=2,
)
BODY = ParagraphStyle(
    "Body", parent=styles["BodyText"],
    fontName="Helvetica", fontSize=11, leading=15,
    alignment=TA_JUSTIFY, spaceAfter=5, textColor=colors.HexColor("#222222"),
)
BULLET = ParagraphStyle(
    "Bullet", parent=BODY, leftIndent=14, bulletIndent=2, spaceAfter=1,
)
CODE = ParagraphStyle(
    "Code", parent=styles["Code"],
    fontName="Courier", fontSize=8.8, leading=11.5,
    backColor=colors.HexColor("#F4F6F8"),
    borderColor=colors.HexColor("#D0D7DE"), borderWidth=0.5,
    borderPadding=6, leftIndent=2, rightIndent=2,
    textColor=colors.HexColor("#0B3D91"), spaceBefore=4, spaceAfter=8,
)


# ---------------------------------------------------------------------------
#  Helpers
# ---------------------------------------------------------------------------
def bullets(items):
    return ListFlowable(
        [ListItem(Paragraph(t, BULLET), leftIndent=10, value="bullet")
         for t in items],
        bulletType="bullet", start="\u2022", leftIndent=14,
    )


def code_block(code: str):
    """Render a block of Python code preserving indentation."""
    code = code.rstrip("\n")
    escaped = escape(code)
    lines = []
    for line in escaped.split("\n"):
        stripped = line.lstrip(" ")
        leading = len(line) - len(stripped)
        lines.append("&nbsp;" * leading + (stripped if stripped else "&nbsp;"))
    return Paragraph("<br/>".join(lines), CODE)


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#888888"))
    canvas.drawCentredString(
        A4[0] / 2, 1.0 * cm,
        f"Assistive OCR - Code Explanation   |   Page {doc.page}",
    )
    canvas.restoreState()


def section(title, desc_paragraphs, code, extra_after=None):
    """Assemble a standard function / class section."""
    flow = [Paragraph(title, H2)]
    for p in desc_paragraphs:
        if isinstance(p, str):
            flow.append(Paragraph(p, BODY))
        else:
            flow.append(p)
    flow.append(Paragraph("Source code", H3))
    flow.append(code_block(code))
    if extra_after:
        for p in extra_after:
            if isinstance(p, str):
                flow.append(Paragraph(p, BODY))
            else:
                flow.append(p)
    flow.append(Spacer(1, 4))
    return flow


# ---------------------------------------------------------------------------
#  Story
# ---------------------------------------------------------------------------
story = []

# ===============================  Title  ===================================
story += [
    Spacer(1, 4 * cm),
    Paragraph("Assistive OCR System", TITLE),
    Paragraph("Full Code Walk-Through", TITLE),
    Spacer(1, 0.4 * cm),
    Paragraph(
        "Every function and class of <b>assistive_ocr.py</b>, "
        "with its source code and a plain-English explanation.",
        SUBTITLE,
    ),
    Spacer(1, 10 * cm),
    Paragraph(
        "Companion document to the Project Report. "
        "Designed for a dissertation code walk-through.",
        ParagraphStyle("c", parent=BODY, alignment=TA_CENTER, fontSize=10,
                       textColor=colors.HexColor("#666666")),
    ),
    PageBreak(),
]

# ===========================  0. File overview  ============================
story += [
    Paragraph("0. File Overview", H1),
    Paragraph(
        "<b>assistive_ocr.py</b> is organised into four clearly separated "
        "layers, from the lowest-level image processing up to the user "
        "interface:",
        BODY,
    ),
    Table(
        [
            ["Layer", "Units", "Role"],
            ["Imports &amp; setup",
             "stdlib, cv2, PIL, pytesseract, pyttsx3",
             "Pull in dependencies and point pytesseract at the Tesseract "
             "executable on Windows."],
            ["Core processing",
             "preprocess_image, extract_text, capture_from_webcam",
             "Pure functions that do not know anything about the GUI."],
            ["Text-to-speech",
             "Speaker class",
             "Thread-safe wrapper around pyttsx3 so the GUI never freezes."],
            ["GUI layer",
             "AssistiveOCRApp class + main()",
             "Tkinter window, event callbacks, orchestration of the "
             "pipeline."],
        ],
        colWidths=[3.2 * cm, 5.3 * cm, 8.0 * cm],
        style=TableStyle([
            ("FONT", (0, 0), (-1, -1), "Helvetica", 10),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BFC7D1")),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B3D91")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 10.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F7F9FC")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]),
        hAlign="LEFT",
    ),
    Spacer(1, 10),
]

# ===========================  1. Imports  ==================================
story += [Paragraph("1. Imports and Tesseract Path Setup", H1)]
story += section(
    "1.1 Standard-library and third-party imports",
    [
        "The program uses four third-party libraries together with a few "
        "modules from the standard library. Each one has a single, clearly "
        "defined responsibility:",
        bullets([
            "<b>os</b> \u2013 detect Windows and check file paths.",
            "<b>threading</b> \u2013 run OCR and TTS in background threads "
            "so the UI stays responsive.",
            "<b>tkinter</b> (plus <i>filedialog</i>, <i>messagebox</i>, "
            "<i>scrolledtext</i>) \u2013 the GUI.",
            "<b>cv2</b> (OpenCV) \u2013 image loading, webcam capture, "
            "grayscale conversion, blurring, thresholding.",
            "<b>PIL</b> (Pillow) \u2013 convert an OpenCV NumPy array into "
            "a Tkinter-compatible image object.",
            "<b>pytesseract</b> \u2013 Python wrapper around the Tesseract "
            "OCR engine.",
            "<b>pyttsx3</b> \u2013 offline text-to-speech engine "
            "(SAPI5 / NSSpeechSynthesizer / eSpeak).",
        ]),
    ],
    '''import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

import cv2
from PIL import Image, ImageTk
import pytesseract
import pyttsx3''',
)

story += section(
    "1.2 Pointing pytesseract at the Tesseract executable (Windows)",
    [
        "On Windows, Tesseract is not usually added to the system "
        "<font face='Courier'>PATH</font>. "
        "<font face='Courier'>pytesseract</font> therefore cannot find it "
        "by itself. The block below checks whether we are running on "
        "Windows (<font face='Courier'>os.name == 'nt'</font>) and whether "
        "the standard installation path exists. If both are true, it tells "
        "pytesseract exactly where the executable is. On macOS / Linux "
        "this block is a no-op because the package managers put Tesseract "
        "on PATH automatically.",
    ],
    '''_TESS_WIN = r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
if os.name == "nt" and os.path.exists(_TESS_WIN):
    pytesseract.pytesseract.tesseract_cmd = _TESS_WIN''',
)

# ===========================  2. Core functions  ===========================
story += [PageBreak(), Paragraph("2. Core Processing Functions", H1)]

story += section(
    "2.1 preprocess_image(image)  \u2014  OpenCV preprocessing",
    [
        "<b>Purpose.</b> Turn a raw colour photograph into a clean "
        "binary image that Tesseract can read reliably.",
        "<b>Pipeline.</b>",
        bullets([
            "<b>BGR \u2192 Grayscale</b> with "
            "<font face='Courier'>cv2.cvtColor</font>. OpenCV loads images "
            "in BGR order; converting to a single-channel grayscale "
            "image removes colour and triples neither memory nor compute.",
            "<b>Gaussian blur</b> with a small 3\u00d73 kernel. This "
            "suppresses camera / compression noise that would otherwise "
            "be amplified by the threshold step.",
            "<b>Otsu thresholding</b> "
            "(<font face='Courier'>THRESH_BINARY + THRESH_OTSU</font>). "
            "Otsu automatically picks the best threshold value by "
            "analysing the pixel-intensity histogram, producing a clean "
            "black-and-white image \u2013 ideal input for Tesseract.",
        ]),
        "<b>Returns:</b> a binary (black / white) grayscale image.",
    ],
    '''def preprocess_image(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh = cv2.threshold(
        blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return thresh''',
)

story += section(
    "2.2 extract_text(image, language=\"eng\")  \u2014  run OCR",
    [
        "<b>Purpose.</b> A thin convenience wrapper: preprocess the image "
        "and hand it to Tesseract.",
        "<b>Parameters.</b> <i>image</i> is a raw BGR frame; <i>language</i> "
        "is a Tesseract language code "
        "(<font face='Courier'>'eng'</font>, "
        "<font face='Courier'>'ara'</font>, or combined like "
        "<font face='Courier'>'eng+ara'</font>).",
        "<b>Returns.</b> The recognised text with surrounding whitespace "
        "removed.",
    ],
    '''def extract_text(image, language="eng"):
    processed = preprocess_image(image)
    text = pytesseract.image_to_string(processed, lang=language)
    return text.strip()''',
)

story += section(
    "2.3 capture_from_webcam()  \u2014  grab a frame from the camera",
    [
        "<b>Purpose.</b> Open the default webcam (device 0), show a live "
        "preview, and let the user capture a single frame with SPACE or "
        "cancel with ESC.",
        "<b>Key steps.</b>",
        bullets([
            "<font face='Courier'>cv2.VideoCapture(0)</font> opens the "
            "camera; if it fails the function returns "
            "<font face='Courier'>None</font>.",
            "A loop reads frames and shows them with "
            "<font face='Courier'>cv2.imshow</font>. "
            "<font face='Courier'>cv2.waitKey(1) &amp; 0xFF</font> reads "
            "a single key press.",
            "Key code <b>27</b> is ESC (cancel) and <b>32</b> is SPACE "
            "(capture). When SPACE is pressed we copy the current frame "
            "and break out of the loop.",
            "The camera and window are always released, even if the user "
            "cancels, to avoid locking the hardware.",
        ]),
    ],
    '''def capture_from_webcam():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None

    captured_frame = None
    window_name = "Webcam  -  SPACE = capture,  ESC = cancel"

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        cv2.imshow(window_name, frame)
        key = cv2.waitKey(1) & 0xFF
        if key == 27:   # ESC
            break
        if key == 32:   # SPACE
            captured_frame = frame.copy()
            break

    cap.release()
    cv2.destroyWindow(window_name)
    return captured_frame''',
)

# ===========================  3. Speaker class  ============================
story += [PageBreak(), Paragraph("3. Speaker \u2014 Thread-Safe TTS Wrapper", H1)]
story += [
    Paragraph(
        "<b>pyttsx3</b> engines are <i>not</i> thread-safe: only one "
        "thread may drive a given engine at a time, and "
        "<font face='Courier'>runAndWait()</font> blocks until the "
        "utterance is finished. If we called it directly from the GUI "
        "thread, the whole Tkinter window would freeze while the text is "
        "being spoken. The <b>Speaker</b> class solves both problems:",
        BODY,
    ),
    bullets([
        "It holds a single engine instance and a "
        "<font face='Courier'>threading.Lock</font>.",
        "Each call to <font face='Courier'>speak()</font> spawns a "
        "short-lived daemon thread; the lock makes sure utterances never "
        "overlap.",
        "<font face='Courier'>set_rate()</font> adjusts the words-per-"
        "minute speed live.",
    ]),
]

story += section(
    "3.1 Speaker.__init__(rate, volume)",
    [
        "Creates the pyttsx3 engine, configures default rate "
        "(170 wpm) and volume (maximum), and allocates the lock.",
    ],
    '''class Speaker:
    def __init__(self, rate=170, volume=1.0):
        self._engine = pyttsx3.init()
        self._engine.setProperty("rate", rate)
        self._engine.setProperty("volume", volume)
        self._lock = threading.Lock()''',
)

story += section(
    "3.2 Speaker.set_rate(rate)",
    [
        "Updates the words-per-minute rate on the live engine. Called by "
        "the GUI slider whenever the user moves it.",
    ],
    '''    def set_rate(self, rate):
        self._engine.setProperty("rate", int(rate))''',
)

story += section(
    "3.3 Speaker.speak(text)",
    [
        "Speaks <i>text</i> on a background thread so the UI never "
        "freezes. If a previous utterance is still playing it is stopped "
        "first. The lock ensures that only one utterance drives the "
        "engine at a time. A defensive "
        "<font face='Courier'>try / except RuntimeError</font> swallows "
        "the re-entrancy errors that some platforms raise.",
    ],
    '''    def speak(self, text):
        if not text:
            return

        def _run():
            with self._lock:
                try:
                    self._engine.stop()
                    self._engine.say(text)
                    self._engine.runAndWait()
                except RuntimeError:
                    pass

        threading.Thread(target=_run, daemon=True).start()''',
)

# ===========================  4. GUI constants  ============================
story += [PageBreak(), Paragraph("4. GUI Layer", H1)]

story += section(
    "4.1 High-contrast colour palette and large fonts",
    [
        "These constants centralise the visual style so the whole "
        "interface stays consistent. A pure black background with bright "
        "yellow text gives a contrast ratio well above WCAG AAA, which is "
        "important for users with low vision. Fonts are large, bold, and "
        "sans-serif.",
    ],
    '''BG_COLOR  = "#000000"   # Pure black background.
FG_COLOR  = "#FFEB3B"   # Bright yellow text.
BTN_COLOR = "#FFEB3B"   # Yellow button face.
BTN_FG    = "#000000"   # Black button label.
ACCENT    = "#FFFFFF"   # White for secondary text.

FONT_TITLE = ("Arial", 22, "bold")
FONT_BTN   = ("Arial", 18, "bold")
FONT_TEXT  = ("Arial", 16)
FONT_LABEL = ("Arial", 14, "bold")''',
)

# ===========================  5. AssistiveOCRApp  ==========================
story += [Paragraph("5. AssistiveOCRApp \u2014 Tkinter Application", H1)]
story += [
    Paragraph(
        "The class is split into three groups of methods:",
        BODY,
    ),
    bullets([
        "<b>Setup</b> \u2014 <font face='Courier'>__init__</font>, "
        "<font face='Courier'>_build_ui</font>, "
        "<font face='Courier'>_make_button</font>.",
        "<b>Event callbacks</b> \u2014 "
        "<font face='Courier'>on_upload</font>, "
        "<font face='Courier'>on_capture</font>, "
        "<font face='Courier'>on_read_text</font>, "
        "<font face='Courier'>_on_rate_change</font>.",
        "<b>Helpers</b> \u2014 image preview, language mapping, and the "
        "background OCR worker.",
    ]),
]

story += section(
    "5.1 __init__(root)  \u2014  build the window",
    [
        "Configures the root window (title, background, size), sets up "
        "the internal state (current image, preview handle, language, "
        "speech rate), instantiates the <b>Speaker</b>, calls "
        "<font face='Courier'>_build_ui()</font>, and finally greets the "
        "user with a spoken welcome message.",
    ],
    '''def __init__(self, root):
    self.root = root
    self.root.title("Assistive OCR - Read Text Aloud")
    self.root.configure(bg=BG_COLOR)
    self.root.geometry("900x780")
    self.root.minsize(800, 700)

    self.current_image = None
    self.current_preview = None
    self.language_var = tk.StringVar(value="English")
    self.speech_rate = tk.IntVar(value=170)

    self.speaker = Speaker(rate=self.speech_rate.get())

    self._build_ui()

    self.speaker.speak(
        "Assistive O C R is ready. "
        "Press Upload Image or Capture from Webcam to begin."
    )''',
)

story += section(
    "5.2 _build_ui()  \u2014  lay out the widgets",
    [
        "Creates the visible interface in reading order:",
        bullets([
            "A large title label at the top.",
            "A row with the three primary actions: <b>Upload Image</b>, "
            "<b>Capture from Webcam</b>, <b>Read Text</b>. "
            "<font face='Courier'>ipady=12</font> makes the buttons "
            "physically taller.",
            "A settings row with the language drop-down "
            "(<font face='Courier'>OptionMenu</font>) and the speech-"
            "speed slider (<font face='Courier'>Scale</font>).",
            "An image-preview label (filled in later by "
            "<font face='Courier'>_update_preview</font>).",
            "A scrollable text area "
            "(<font face='Courier'>scrolledtext.ScrolledText</font>) for "
            "the OCR result, in a slightly lighter dark shade to separate "
            "it visually from the background.",
        ]),
    ],
    '''def _build_ui(self):
    # Title
    tk.Label(self.root, text="Assistive OCR Reader",
             font=FONT_TITLE, bg=BG_COLOR, fg=FG_COLOR
    ).pack(pady=(18, 10))

    # Top button row
    btn_frame = tk.Frame(self.root, bg=BG_COLOR)
    btn_frame.pack(pady=10, fill="x", padx=20)
    self._make_button(btn_frame, "Upload Image",        self.on_upload
        ).pack(side="left", expand=True, fill="x", padx=6, ipady=12)
    self._make_button(btn_frame, "Capture from Webcam", self.on_capture
        ).pack(side="left", expand=True, fill="x", padx=6, ipady=12)
    self._make_button(btn_frame, "Read Text",           self.on_read_text
        ).pack(side="left", expand=True, fill="x", padx=6, ipady=12)

    # Settings row: language + speech speed
    settings = tk.Frame(self.root, bg=BG_COLOR)
    settings.pack(pady=8, fill="x", padx=20)

    tk.Label(settings, text="Language:", font=FONT_LABEL,
             bg=BG_COLOR, fg=FG_COLOR).pack(side="left", padx=(0, 6))
    lang_menu = tk.OptionMenu(settings, self.language_var,
                              "English", "Arabic")
    lang_menu.config(font=FONT_LABEL, bg=BTN_COLOR, fg=BTN_FG, width=10)
    lang_menu.pack(side="left", padx=(0, 20))

    tk.Label(settings, text="Speech speed:", font=FONT_LABEL,
             bg=BG_COLOR, fg=FG_COLOR).pack(side="left", padx=(0, 6))
    tk.Scale(settings, from_=100, to=260, orient="horizontal",
             variable=self.speech_rate, command=self._on_rate_change,
             bg=BG_COLOR, fg=FG_COLOR, troughcolor=ACCENT,
             font=FONT_LABEL, length=220
    ).pack(side="left", fill="x", expand=True)

    # Image preview
    self.preview_label = tk.Label(self.root, text="(no image loaded)",
        bg=BG_COLOR, fg=ACCENT, font=FONT_LABEL,
        width=60, height=10, bd=2, relief="groove")
    self.preview_label.pack(pady=12, padx=20)

    # Extracted text area
    tk.Label(self.root, text="Extracted Text:", font=FONT_LABEL,
             bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", padx=22)
    self.text_box = scrolledtext.ScrolledText(self.root,
        wrap="word", font=FONT_TEXT,
        bg="#111111", fg=ACCENT, insertbackground=ACCENT, height=8)
    self.text_box.pack(padx=20, pady=(4, 20), fill="both", expand=True)''',
)

story += section(
    "5.3 _make_button(parent, text, command)",
    [
        "Factory method that returns a consistently styled, large, "
        "high-contrast button. Centralising the style keeps the three "
        "primary buttons identical.",
    ],
    '''def _make_button(self, parent, text, command):
    return tk.Button(
        parent, text=text, command=command,
        font=FONT_BTN,
        bg=BTN_COLOR, fg=BTN_FG,
        activebackground=ACCENT, activeforeground=BTN_FG,
        bd=0, padx=10, pady=10, cursor="hand2",
    )''',
)

# -----  Event callbacks  -----
story += [Paragraph("5.4 Event callbacks", H2)]

story += section(
    "_on_rate_change(value)",
    [
        "Called by the speech-speed slider. Tk passes the value as a "
        "string, so we cast via <font face='Courier'>float</font> then "
        "<font face='Courier'>int</font> before forwarding it to the "
        "Speaker.",
    ],
    '''def _on_rate_change(self, value):
    self.speaker.set_rate(int(float(value)))''',
)

story += section(
    "on_upload()",
    [
        "<b>Upload Image</b> button. Opens a file dialog, loads the "
        "picked image with <font face='Courier'>cv2.imread</font>, shows "
        "an error (with spoken feedback) if the file is unreadable, "
        "otherwise stores the image, announces \u201cImage loaded. "
        "Reading text now.\u201d and starts OCR.",
    ],
    '''def on_upload(self):
    filetypes = [
        ("Image files", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"),
        ("All files", "*.*"),
    ]
    path = filedialog.askopenfilename(
        title="Select an image", filetypes=filetypes)
    if not path:
        return

    image = cv2.imread(path)
    if image is None:
        messagebox.showerror("Error",
            f"Could not open image:\\n{path}")
        self.speaker.speak("Could not open the selected image.")
        return

    self._set_current_image(image,
                            source_name=os.path.basename(path))
    self.speaker.speak("Image loaded. Reading text now.")
    self._run_ocr_and_speak()''',
)

story += section(
    "on_capture()",
    [
        "<b>Capture from Webcam</b> button. Announces the shortcut keys, "
        "calls <font face='Courier'>capture_from_webcam()</font>, and "
        "then either reports a cancellation or runs OCR on the captured "
        "frame.",
    ],
    '''def on_capture(self):
    self.speaker.speak(
        "Opening webcam. Press space to capture, "
        "escape to cancel.")
    frame = capture_from_webcam()
    if frame is None:
        self.speaker.speak("Webcam capture cancelled.")
        return

    self._set_current_image(frame, source_name="webcam capture")
    self.speaker.speak("Image captured. Reading text now.")
    self._run_ocr_and_speak()''',
)

story += section(
    "on_read_text()",
    [
        "<b>Read Text</b> button. Re-reads the current contents of the "
        "text box. If it is empty, the user is told to load an image "
        "first.",
    ],
    '''def on_read_text(self):
    text = self.text_box.get("1.0", "end").strip()
    if not text:
        self.speaker.speak(
            "There is no text to read. "
            "Please load an image first.")
        return
    self.speaker.speak("Reading text.")
    self.speaker.speak(text)''',
)

# -----  Helpers  -----
story += [Paragraph("5.5 Helpers", H2)]

story += section(
    "_set_current_image(image, source_name)",
    [
        "Stores the newly-acquired image, refreshes the on-screen "
        "preview, and updates the window title to reflect the source "
        "(file name or \u201cwebcam capture\u201d).",
    ],
    '''def _set_current_image(self, image, source_name=""):
    self.current_image = image
    self._update_preview(image)
    if source_name:
        self.root.title(f"Assistive OCR - {source_name}")''',
)

story += section(
    "_update_preview(image)",
    [
        "Shows the image in the preview label. The function:",
        bullets([
            "Computes a scale factor so the image fits inside "
            "640\u00d7280 pixels (never enlarges).",
            "Resizes using <font face='Courier'>INTER_AREA</font>, which "
            "is the best interpolation for shrinking.",
            "Converts BGR\u2192RGB because Pillow expects RGB.",
            "Wraps the array in a "
            "<font face='Courier'>PIL.Image</font> and then an "
            "<font face='Courier'>ImageTk.PhotoImage</font>.",
            "Stores the <font face='Courier'>PhotoImage</font> on "
            "<font face='Courier'>self</font> so it is not garbage-"
            "collected (Tkinter only holds a weak reference).",
        ]),
    ],
    '''def _update_preview(self, image):
    max_w, max_h = 640, 280
    h, w = image.shape[:2]
    scale = min(max_w / w, max_h / h, 1.0)
    new_size = (max(1, int(w * scale)), max(1, int(h * scale)))

    resized = cv2.resize(image, new_size,
                         interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(rgb)
    photo = ImageTk.PhotoImage(pil_img)

    self.current_preview = photo
    self.preview_label.configure(image=photo, text="",
                                 width=new_size[0])''',
)

story += section(
    "_language_code()",
    [
        "Maps the human-readable language name from the drop-down to the "
        "Tesseract language code used by "
        "<font face='Courier'>image_to_string</font>.",
    ],
    '''def _language_code(self):
    mapping = {"English": "eng", "Arabic": "ara"}
    return mapping.get(self.language_var.get(), "eng")''',
)

story += section(
    "_run_ocr_and_speak()",
    [
        "The heart of the app. Because OCR can take several seconds on "
        "a large image, we run it on a background thread and push UI "
        "updates back to the main thread with "
        "<font face='Courier'>self.root.after(0, \u2026)</font> "
        "(Tkinter widgets can only be touched from the main thread).",
        "The inner <font face='Courier'>_worker</font> function catches "
        "two failure modes:",
        bullets([
            "<font face='Courier'>TesseractNotFoundError</font> \u2013 "
            "shows a helpful dialog and speaks \u201cTesseract is not "
            "installed.\u201d",
            "Any other exception \u2013 shown in an error dialog, with a "
            "spoken notification.",
        ]),
    ],
    '''def _run_ocr_and_speak(self):
    if self.current_image is None:
        return

    lang = self._language_code()

    def _worker():
        try:
            text = extract_text(self.current_image, language=lang)
        except pytesseract.TesseractNotFoundError:
            self.root.after(0, lambda: messagebox.showerror(
                "Tesseract not found",
                "Tesseract OCR is not installed or not on PATH.\\n"
                "Please install it and/or set "
                "pytesseract.pytesseract.tesseract_cmd "
                "at the top of this file."))
            self.speaker.speak("Tesseract is not installed.")
            return
        except Exception as exc:
            self.root.after(0, lambda: messagebox.showerror(
                "OCR error", str(exc)))
            self.speaker.speak("An error occurred during O C R.")
            return

        self.root.after(0,
            lambda: self._show_text_and_speak(text))

    threading.Thread(target=_worker, daemon=True).start()''',
)

story += section(
    "_show_text_and_speak(text)",
    [
        "Runs on the main thread (via "
        "<font face='Courier'>root.after</font>). It clears the text "
        "box, inserts the new text, and either speaks it aloud "
        "(<b>auto-read</b>) or announces \u201cNo text was detected in "
        "the image\u201d.",
    ],
    '''def _show_text_and_speak(self, text):
    self.text_box.delete("1.0", "end")
    if text:
        self.text_box.insert("1.0", text)
        self.speaker.speak(text)
    else:
        msg = "No text was detected in the image."
        self.text_box.insert("1.0", msg)
        self.speaker.speak(msg)''',
)

# ===========================  6. Entry point  ==============================
story += [Paragraph("6. Entry Point", H1)]
story += section(
    "main()  /  if __name__ == \"__main__\":",
    [
        "Creates the Tk root window, instantiates "
        "<b>AssistiveOCRApp</b>, and hands control to Tk\u2019s event "
        "loop with <font face='Courier'>mainloop()</font>. The "
        "<font face='Courier'>if __name__ == \"__main__\"</font> guard "
        "means the file can also be imported as a module (e.g. for unit "
        "tests) without launching the GUI.",
    ],
    '''def main():
    root = tk.Tk()
    AssistiveOCRApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()''',
)

# ===========================  7. End-to-end flow  ==========================
story += [
    Paragraph("7. End-to-End Flow (What Happens on a Click)", H1),
    Paragraph(
        "Putting the pieces together, here is what happens when the user "
        "presses <b>Upload Image</b>:",
        BODY,
    ),
    bullets([
        "<b>1.</b> <font face='Courier'>on_upload</font> opens a file "
        "dialog. The chosen file is read with "
        "<font face='Courier'>cv2.imread</font>.",
        "<b>2.</b> <font face='Courier'>_set_current_image</font> stores "
        "the image and refreshes the preview via "
        "<font face='Courier'>_update_preview</font> "
        "(resize + BGR\u2192RGB + PhotoImage).",
        "<b>3.</b> \u201cImage loaded. Reading text now.\u201d is spoken "
        "by <b>Speaker</b>.",
        "<b>4.</b> <font face='Courier'>_run_ocr_and_speak</font> starts "
        "a worker thread. Inside it:",
        "&nbsp;&nbsp;&nbsp;\u2022 <font face='Courier'>extract_text</font> "
        "is called, which in turn calls "
        "<font face='Courier'>preprocess_image</font> (gray + blur + "
        "Otsu) and then "
        "<font face='Courier'>pytesseract.image_to_string</font>.",
        "<b>5.</b> The recognised text is marshalled back to the main "
        "thread with <font face='Courier'>root.after(0, ...)</font>.",
        "<b>6.</b> <font face='Courier'>_show_text_and_speak</font> puts "
        "the text in the text box and tells <b>Speaker</b> to read it "
        "aloud.",
    ]),
    Spacer(1, 8),
    Paragraph(
        "The <b>Capture from Webcam</b> flow is identical except that "
        "step 1 is replaced by "
        "<font face='Courier'>capture_from_webcam()</font>, and the "
        "<b>Read Text</b> button simply re-speaks the text already in "
        "the box without touching OpenCV or Tesseract.",
        BODY,
    ),
]

# ===========================  8. Summary  ==================================
story += [
    Paragraph("8. Summary", H1),
    Paragraph(
        "The codebase is small but carefully layered:",
        BODY,
    ),
    bullets([
        "Three <b>pure functions</b> (preprocess, OCR, webcam) that have "
        "no knowledge of Tkinter and could be unit-tested or reused from "
        "a command-line script.",
        "A single <b>Speaker</b> class isolating all the thread-safety "
        "concerns of pyttsx3.",
        "One <b>AssistiveOCRApp</b> class that is purely an orchestrator "
        "\u2013 it wires the GUI to the pure functions and to the "
        "speaker.",
        "Every long-running task (OCR, TTS) runs on a daemon thread, so "
        "the interface never freezes.",
        "Every user action produces spoken feedback, which is the "
        "foundation of the accessibility design.",
    ]),
    Paragraph(
        "This structure makes the project easy to present in a "
        "dissertation: each layer can be introduced on its own, its "
        "inputs and outputs are well defined, and the end-to-end flow "
        "fits on a single slide.",
        BODY,
    ),
]


# ---------------------------------------------------------------------------
#  Build the PDF
# ---------------------------------------------------------------------------
def build(output="Assistive_OCR_Code_Explanation.pdf"):
    doc = SimpleDocTemplate(
        output, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="Assistive OCR - Code Explanation",
        author="Assistive OCR Project",
    )
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"Wrote {output}")


if __name__ == "__main__":
    build()
