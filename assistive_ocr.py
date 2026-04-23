"""
Assistive OCR System for Visually Impaired Users
=================================================

A simple, high-contrast desktop application that:
  1. Loads an image (from disk or webcam).
  2. Preprocesses it with OpenCV (grayscale + thresholding).
  3. Extracts text using Tesseract OCR (via pytesseract).
  4. Reads the extracted text aloud using an offline TTS engine (pyttsx3).

The application is designed for accessibility:
  - Large, high-contrast buttons.
  - Voice feedback for every user action.
  - Minimal visual complexity.
  - Optional webcam capture, language switching (English / Arabic),
    and adjustable speech rate.

Author : <Your Name>
Course : <Your Course / Dissertation Project>
"""

# ---------------------------------------------------------------------------
# Standard library imports
# ---------------------------------------------------------------------------
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

# ---------------------------------------------------------------------------
# Third-party imports
# ---------------------------------------------------------------------------
# OpenCV is used for image loading, webcam capture, and preprocessing.
import cv2

# Pillow is used to convert OpenCV images (NumPy arrays) to a Tkinter-
# compatible format for the on-screen preview.
from PIL import Image, ImageTk

# pytesseract is a thin Python wrapper around the Tesseract OCR engine.
import pytesseract

# pyttsx3 is a fully offline text-to-speech library (SAPI5 on Windows,
# NSSpeechSynthesizer on macOS, eSpeak on Linux).
import pyttsx3


# ---------------------------------------------------------------------------
# OPTIONAL: Tesseract executable path
# ---------------------------------------------------------------------------
# On Windows, Tesseract is usually NOT on the system PATH. The line below
# points pytesseract at the standard installation location. Adjust the
# path if Tesseract is installed elsewhere on your machine.
_TESS_WIN = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.name == "nt" and os.path.exists(_TESS_WIN):
    pytesseract.pytesseract.tesseract_cmd = _TESS_WIN


# ===========================================================================
#                           CORE PROCESSING FUNCTIONS
# ===========================================================================
# Each task (preprocessing, OCR, TTS, webcam) is isolated in its own
# function so that the logic can be unit-tested, reused, and explained
# clearly in the dissertation.
# ===========================================================================


def preprocess_image(image):
    """
    Apply classic OCR-oriented preprocessing to an OpenCV image.

    Steps
    -----
    1. Convert from BGR colour to single-channel grayscale. Tesseract
       works best on binary / grayscale images and grayscale removes
       colour noise.
    2. Apply a light Gaussian blur to suppress sensor / compression
       noise that would otherwise be amplified by thresholding.
    3. Use Otsu's thresholding, which automatically chooses the optimal
       threshold value by analysing the image histogram. This turns the
       image into a clean black-on-white (or white-on-black) version
       that Tesseract can read reliably.

    Parameters
    ----------
    image : numpy.ndarray
        A BGR image as loaded by cv2.imread or captured from a webcam.

    Returns
    -------
    numpy.ndarray
        A binarised grayscale image ready for OCR.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh = cv2.threshold(
        blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return thresh


def extract_text(image, language="eng"):
    """
    Run Tesseract OCR on the given (already loaded) image.

    Parameters
    ----------
    image : numpy.ndarray
        Original BGR image. Preprocessing is applied inside this
        function so that callers only need to supply a raw image.
    language : str
        Tesseract language code ("eng" for English, "ara" for Arabic,
        or combinations such as "eng+ara").

    Returns
    -------
    str
        The extracted text, stripped of leading / trailing whitespace.
    """
    processed = preprocess_image(image)
    text = pytesseract.image_to_string(processed, lang=language)
    return text.strip()


def capture_from_webcam():
    """
    Capture a single frame from the default webcam (device index 0).

    A small preview window is shown; the user presses SPACE to capture
    or ESC to cancel.

    Returns
    -------
    numpy.ndarray or None
        The captured BGR frame, or None if the user cancelled / the
        webcam could not be opened.
    """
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
        if key == 27:  # ESC
            break
        if key == 32:  # SPACE
            captured_frame = frame.copy()
            break

    cap.release()
    cv2.destroyWindow(window_name)
    return captured_frame


# ===========================================================================
#                         TEXT-TO-SPEECH (TTS) HELPER
# ===========================================================================
# pyttsx3 engines are not thread-safe: a single engine instance must be
# driven from a single thread at a time. We therefore encapsulate it in
# a small class that serialises all speak requests and runs them on a
# background thread so the GUI never freezes.
# ===========================================================================


class Speaker:
    """Thread-safe wrapper around a pyttsx3 TTS engine."""

    def __init__(self, rate=170, volume=1.0):
        self._engine = pyttsx3.init()
        self._engine.setProperty("rate", rate)
        self._engine.setProperty("volume", volume)
        self._lock = threading.Lock()

    def set_rate(self, rate):
        """Update the words-per-minute speech rate."""
        self._engine.setProperty("rate", int(rate))

    def speak(self, text):
        """
        Speak `text` asynchronously so the GUI remains responsive.
        If a previous utterance is still playing it is stopped first.
        """
        if not text:
            return

        def _run():
            # The lock ensures that only one utterance is driven
            # through the engine at any given moment.
            with self._lock:
                try:
                    self._engine.stop()
                    self._engine.say(text)
                    self._engine.runAndWait()
                except RuntimeError:
                    # runAndWait can raise if called re-entrantly on
                    # some platforms; we silently ignore that case.
                    pass

        threading.Thread(target=_run, daemon=True).start()


# ===========================================================================
#                                GUI LAYER
# ===========================================================================
# A deliberately minimal Tkinter interface:
#   - Black background, bright yellow text  -> very high contrast.
#   - A few very large buttons with clear labels.
#   - A scrollable text area for the OCR result.
#   - A small image preview (optional, helpful for sighted helpers /
#     demonstrations).
# ===========================================================================


# Colour palette (high-contrast, easy to read).
BG_COLOR = "#000000"    # Pure black background.
FG_COLOR = "#FFEB3B"    # Bright yellow text.
BTN_COLOR = "#FFEB3B"   # Yellow button face.
BTN_FG = "#000000"      # Black button label.
ACCENT = "#FFFFFF"      # White for secondary text.

# Typography: very large, sans-serif, easy to read.
FONT_TITLE = ("Arial", 22, "bold")
FONT_BTN = ("Arial", 18, "bold")
FONT_TEXT = ("Arial", 16)
FONT_LABEL = ("Arial", 14, "bold")


class AssistiveOCRApp:
    """Main Tkinter application window."""

    def __init__(self, root):
        self.root = root
        self.root.title("Assistive OCR - Read Text Aloud")
        self.root.configure(bg=BG_COLOR)
        self.root.geometry("900x780")
        self.root.minsize(800, 700)

        # State --------------------------------------------------------
        self.current_image = None        # OpenCV BGR image (numpy array).
        self.current_preview = None      # PhotoImage kept alive for Tk.
        self.language_var = tk.StringVar(value="English")
        self.speech_rate = tk.IntVar(value=170)

        # TTS ----------------------------------------------------------
        self.speaker = Speaker(rate=self.speech_rate.get())

        # Build UI -----------------------------------------------------
        self._build_ui()

        # Friendly spoken welcome.
        self.speaker.speak(
            "Assistive O C R is ready. "
            "Press Upload Image or Capture from Webcam to begin."
        )

    # ---------------------------------------------------------------
    # UI construction
    # ---------------------------------------------------------------
    def _build_ui(self):
        # ---- Title -------------------------------------------------
        title = tk.Label(
            self.root,
            text="Assistive OCR Reader",
            font=FONT_TITLE,
            bg=BG_COLOR,
            fg=FG_COLOR,
        )
        title.pack(pady=(18, 10))

        # ---- Top button row ---------------------------------------
        btn_frame = tk.Frame(self.root, bg=BG_COLOR)
        btn_frame.pack(pady=10, fill="x", padx=20)

        self._make_button(
            btn_frame, "Upload Image", self.on_upload
        ).pack(side="left", expand=True, fill="x", padx=6, ipady=12)

        self._make_button(
            btn_frame, "Capture from Webcam", self.on_capture
        ).pack(side="left", expand=True, fill="x", padx=6, ipady=12)

        self._make_button(
            btn_frame, "Read Text", self.on_read_text
        ).pack(side="left", expand=True, fill="x", padx=6, ipady=12)

        # ---- Settings row (language + speech rate) ----------------
        settings_frame = tk.Frame(self.root, bg=BG_COLOR)
        settings_frame.pack(pady=8, fill="x", padx=20)

        tk.Label(
            settings_frame, text="Language:",
            font=FONT_LABEL, bg=BG_COLOR, fg=FG_COLOR,
        ).pack(side="left", padx=(0, 6))

        lang_menu = tk.OptionMenu(
            settings_frame, self.language_var, "English", "Arabic",
        )
        lang_menu.config(
            font=FONT_LABEL, bg=BTN_COLOR, fg=BTN_FG,
            activebackground=ACCENT, activeforeground=BTN_FG,
            highlightthickness=0, width=10,
        )
        lang_menu["menu"].config(font=FONT_LABEL, bg=BTN_COLOR, fg=BTN_FG)
        lang_menu.pack(side="left", padx=(0, 20))

        tk.Label(
            settings_frame, text="Speech speed:",
            font=FONT_LABEL, bg=BG_COLOR, fg=FG_COLOR,
        ).pack(side="left", padx=(0, 6))

        rate_slider = tk.Scale(
            settings_frame,
            from_=100, to=260,
            orient="horizontal",
            variable=self.speech_rate,
            command=self._on_rate_change,
            bg=BG_COLOR, fg=FG_COLOR,
            troughcolor=ACCENT, highlightthickness=0,
            font=FONT_LABEL, length=220,
        )
        rate_slider.pack(side="left", fill="x", expand=True)

        # ---- Image preview ----------------------------------------
        self.preview_label = tk.Label(
            self.root,
            text="(no image loaded)",
            bg=BG_COLOR, fg=ACCENT,
            font=FONT_LABEL,
            width=60, height=10,
            bd=2, relief="groove",
        )
        self.preview_label.pack(pady=12, padx=20)

        # ---- Extracted text display -------------------------------
        tk.Label(
            self.root, text="Extracted Text:",
            font=FONT_LABEL, bg=BG_COLOR, fg=FG_COLOR,
        ).pack(anchor="w", padx=22)

        self.text_box = scrolledtext.ScrolledText(
            self.root,
            wrap="word",
            font=FONT_TEXT,
            bg="#111111", fg=ACCENT,
            insertbackground=ACCENT,
            height=8,
        )
        self.text_box.pack(padx=20, pady=(4, 20), fill="both", expand=True)

    def _make_button(self, parent, text, command):
        """Create a uniformly-styled, large, accessible button."""
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=FONT_BTN,
            bg=BTN_COLOR, fg=BTN_FG,
            activebackground=ACCENT, activeforeground=BTN_FG,
            bd=0, padx=10, pady=10,
            cursor="hand2",
        )

    # ---------------------------------------------------------------
    # UI event callbacks
    # ---------------------------------------------------------------
    def _on_rate_change(self, value):
        self.speaker.set_rate(int(float(value)))

    def on_upload(self):
        """Ask for an image file, load it, and run OCR."""
        filetypes = [
            ("Image files", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"),
            ("All files", "*.*"),
        ]
        path = filedialog.askopenfilename(
            title="Select an image", filetypes=filetypes
        )
        if not path:
            return

        image = cv2.imread(path)
        if image is None:
            messagebox.showerror(
                "Error", f"Could not open image:\n{path}"
            )
            self.speaker.speak("Could not open the selected image.")
            return

        self._set_current_image(image, source_name=os.path.basename(path))
        self.speaker.speak("Image loaded. Reading text now.")
        self._run_ocr_and_speak()

    def on_capture(self):
        """Capture a frame from the webcam and run OCR."""
        self.speaker.speak(
            "Opening webcam. Press space to capture, escape to cancel."
        )
        frame = capture_from_webcam()
        if frame is None:
            self.speaker.speak("Webcam capture cancelled.")
            return

        self._set_current_image(frame, source_name="webcam capture")
        self.speaker.speak("Image captured. Reading text now.")
        self._run_ocr_and_speak()

    def on_read_text(self):
        """Re-read whatever is currently in the text box."""
        text = self.text_box.get("1.0", "end").strip()
        if not text:
            self.speaker.speak(
                "There is no text to read. Please load an image first."
            )
            return
        self.speaker.speak("Reading text.")
        self.speaker.speak(text)

    # ---------------------------------------------------------------
    # Helpers
    # ---------------------------------------------------------------
    def _set_current_image(self, image, source_name=""):
        """Store the image and update the on-screen preview."""
        self.current_image = image
        self._update_preview(image)
        if source_name:
            self.root.title(f"Assistive OCR - {source_name}")

    def _update_preview(self, image):
        """Resize and show the image in the preview label."""
        # Resize so the preview fits nicely in the window.
        max_w, max_h = 640, 280
        h, w = image.shape[:2]
        scale = min(max_w / w, max_h / h, 1.0)
        new_size = (max(1, int(w * scale)), max(1, int(h * scale)))

        resized = cv2.resize(image, new_size, interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)
        photo = ImageTk.PhotoImage(pil_img)

        # Keep a reference to prevent garbage collection.
        self.current_preview = photo
        self.preview_label.configure(image=photo, text="", width=new_size[0])

    def _language_code(self):
        """Map the human-readable language name to a Tesseract code."""
        mapping = {"English": "eng", "Arabic": "ara"}
        return mapping.get(self.language_var.get(), "eng")

    def _run_ocr_and_speak(self):
        """Run OCR on the current image and speak the result."""
        if self.current_image is None:
            return

        lang = self._language_code()

        # OCR can take a few seconds on large images, so run it on
        # a background thread to keep the UI responsive.
        def _worker():
            try:
                text = extract_text(self.current_image, language=lang)
            except pytesseract.TesseractNotFoundError:
                self.root.after(
                    0,
                    lambda: messagebox.showerror(
                        "Tesseract not found",
                        "Tesseract OCR is not installed or not on PATH.\n"
                        "Please install it and/or set "
                        "pytesseract.pytesseract.tesseract_cmd at the top "
                        "of this file.",
                    ),
                )
                self.speaker.speak("Tesseract is not installed.")
                return
            except Exception as exc:  # pragma: no cover - defensive
                self.root.after(
                    0,
                    lambda: messagebox.showerror("OCR error", str(exc)),
                )
                self.speaker.speak("An error occurred during O C R.")
                return

            # Update the GUI from the main thread.
            self.root.after(0, lambda: self._show_text_and_speak(text))

        threading.Thread(target=_worker, daemon=True).start()

    def _show_text_and_speak(self, text):
        """Place text in the text box and speak it (auto-read)."""
        self.text_box.delete("1.0", "end")
        if text:
            self.text_box.insert("1.0", text)
            self.speaker.speak(text)
        else:
            msg = "No text was detected in the image."
            self.text_box.insert("1.0", msg)
            self.speaker.speak(msg)


# ===========================================================================
#                               ENTRY POINT
# ===========================================================================

def main():
    root = tk.Tk()
    AssistiveOCRApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
