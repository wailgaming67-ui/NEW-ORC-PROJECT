# Assistive OCR System

A simple Python desktop application that helps **visually impaired users** read
printed text. The app loads an image (from disk or a webcam), extracts its
text with **OpenCV + Tesseract OCR**, and reads it aloud using the offline
**pyttsx3** engine.

The interface is deliberately minimal and high-contrast, with large buttons
and spoken feedback for every action.

---

## Features

- Upload an image from disk (`PNG`, `JPG`, `BMP`, `TIFF`…).
- Capture an image directly from the **webcam**.
- **OpenCV preprocessing**: grayscale + Gaussian blur + Otsu thresholding.
- **Tesseract OCR** via `pytesseract`.
- **Offline text-to-speech** with `pyttsx3`.
- **Automatic reading** after OCR, plus a dedicated *Read Text* button.
- **Language selection**: English (`eng`) or Arabic (`ara`).
- **Adjustable speech speed** (slider, 100–260 wpm).
- **Voice feedback** (“Image loaded”, “Reading text”, etc.).
- **High-contrast** black/yellow theme, very large fonts and buttons.

---

## 1. Install Tesseract OCR

`pytesseract` is only a Python wrapper — you also need the Tesseract engine.

### Windows
1. Download the installer from
   <https://github.com/UB-Mannheim/tesseract/wiki>.
2. Install it (default path: `C:\Program Files\Tesseract-OCR`).
3. During installation, tick the **Arabic** language pack if you want Arabic
   OCR.
4. Either add `C:\Program Files\Tesseract-OCR` to your system `PATH`, **or**
   open `assistive_ocr.py` and uncomment this line, adjusting the path:
   ```python
   pytesseract.pytesseract.tesseract_cmd = (
       r"C:\Program Files\Tesseract-OCR\tesseract.exe"
   )
   ```

### macOS
```bash
brew install tesseract
brew install tesseract-lang     # extra languages incl. Arabic
```

### Linux (Debian / Ubuntu)
```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr tesseract-ocr-ara
```

---

## 2. Install Python dependencies

Python **3.9 or newer** is recommended.

```bash
pip install -r requirements.txt
```

> **Note (Linux):** `pyttsx3` uses `espeak` as a backend. If speech does not
> work, install it with `sudo apt-get install espeak`.

---

## 3. Run the application

```bash
python assistive_ocr.py
```

### How to use
1. Press **Upload Image** and choose a picture **or** press
   **Capture from Webcam** (SPACE = capture, ESC = cancel).
2. The extracted text appears in the text box and is read aloud automatically.
3. Press **Read Text** to re-read the text at any time.
4. Pick the **Language** (English / Arabic) and adjust **Speech speed** as
   needed.

---

## Project structure

```
.
├── assistive_ocr.py    # Main application (single-file, as required)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

The code is split into clearly separated functions:

| Function / class        | Responsibility                              |
|-------------------------|---------------------------------------------|
| `preprocess_image`      | OpenCV preprocessing (grayscale + Otsu).    |
| `extract_text`          | Runs Tesseract OCR on a preprocessed image. |
| `capture_from_webcam`   | Grabs a single frame from the webcam.       |
| `Speaker`               | Thread-safe `pyttsx3` wrapper for TTS.      |
| `AssistiveOCRApp`       | Tkinter GUI and event handling.             |

This modular layout makes the project easy to explain, test, and extend for
a dissertation presentation.

---

## Troubleshooting

- **`TesseractNotFoundError`** – Tesseract is not installed or not on `PATH`.
  Follow *Step 1* above.
- **No sound / TTS error on Linux** – install `espeak`
  (`sudo apt-get install espeak`).
- **Arabic text not recognised** – make sure the Arabic traineddata
  (`ara.traineddata`) is installed with Tesseract.
- **Webcam window does not open** – check that no other application is using
  the camera, and that OpenCV has permission to access it.
