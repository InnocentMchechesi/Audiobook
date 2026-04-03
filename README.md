# 📖 Audiobook Generator

Convert any PDF file into a spoken-word WAV audiobook using Python.

---

## Overview

**Audiobook Generator** is a lightweight command-line tool that extracts text from a PDF file, cleans it for natural speech, and converts it to a `.wav` audio file — all locally, with no API keys or internet connection required.

```
PDF file  →  Text Extraction  →  Text Cleaning  →  Speech Synthesis  →  WAV file
```

---

## Features

- 📄 Extracts text from single or multi-page PDFs
- 🧹 Cleans raw PDF output (hyphenation, ligatures, whitespace artefacts)
- 🔊 Converts text to speech and saves as a `.wav` file
- 🎛️ Configurable speech rate and volume
- 🖥️ Runs fully offline — no API keys needed

---

## Requirements

- Python 3.8+
- [PyPDF2](https://pypi.org/project/PyPDF2/) — PDF text extraction
- [pyttsx3](https://pypi.org/project/pyttsx3/) — offline text-to-speech engine

### System Dependencies

| OS | Requirement |
|---|---|
| **Windows** | No extras needed (uses SAPI5 built-in) |
| **macOS** | No extras needed (uses NSSpeechSynthesizer) |
| **Linux** | `espeak` — install with `sudo apt-get install espeak` |

---

## Installation

**1. Clone the repository**
```bash
git clone https://github.com/your-username/audiobook-generator.git
cd audiobook-generator
```

**2. (Optional) Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

**3. Install Python dependencies**
```bash
pip install PyPDF2 pyttsx3
```

---

## Usage

### Basic

```bash
python audiobook.py --input book.pdf
```

Saves the audio as `book.wav` in the same directory as the input file.

### Specify an output path

```bash
python audiobook.py --input book.pdf --output my_audiobook.wav
```

### Adjust speech rate and volume

```bash
python audiobook.py --input book.pdf --rate 130 --volume 0.9
```

---

## CLI Reference

| Flag | Shorthand | Default | Description |
|---|---|---|---|
| `--input` | `-i` | *(required)* | Path to the source `.pdf` file |
| `--output` | `-o` | `<input_name>.wav` | Destination path for the `.wav` file |
| `--rate` | `-r` | `150` | Speech rate in words per minute |
| `--volume` | `-v` | `1.0` | Volume level between `0.0` and `1.0` |

---

## Project Structure

```
audiobook-generator/
├── audiobook.py      # Main script
└── README.md         # This file
```

---

## How It Works

### 1. Text Extraction (`extract_text_from_pdf`)
Uses `PyPDF2.PdfReader` to iterate over every page in the PDF and concatenate all extracted text. Logs per-page character counts and total extraction size.

### 2. Text Cleaning (`clean_text`)
Prepares the raw PDF text for natural-sounding speech:
- Re-joins hyphenated line-breaks (e.g. `syl-\nlable` → `syllable`)
- Normalises PDF ligature characters (`ﬁ` → `fi`, `ﬂ` → `fl`, etc.)
- Strips non-printable control characters
- Collapses redundant whitespace

### 3. Speech Synthesis (`text_to_wav`)
Initialises a `pyttsx3` engine, auto-selects an English voice if one is available, then uses `save_to_file()` and `runAndWait()` to render and save the audio as a `.wav` file.

---

## Limitations

- **Scanned / image-based PDFs** contain no embedded text and cannot be processed without an OCR tool (e.g. `pytesseract`).
- **Complex layouts** (multi-column, tables, footnotes) may produce text in an unexpected reading order.
- Audio quality and available voices depend on the TTS engine installed on your operating system.

---

## Troubleshooting

**`No readable text found in the PDF`**
The PDF is likely scanned. You will need an OCR step before using this tool.

**`.wav` file is not created on Linux**
Ensure `espeak` is installed:
```bash
sudo apt-get install espeak
```

**`ModuleNotFoundError`**
Run the install step again inside your active virtual environment:
```bash
pip install PyPDF2 pyttsx3
```

---

## License

This project is licensed under the [MIT License](LICENSE).
