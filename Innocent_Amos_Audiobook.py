"""
Inncent Amos Mchechesi
Audiobook Generator - Convert PDF to WAV Audio
================================================
Requirements:
    pip install PyPDF2 pyttsx3

Usage:
    python Innocent_Amos_Audiobook.py --input your_file.pdf --output audiobook.wav
    python Innocent_Amos_Audiobook.py --input your_file.pdf  # saves as <pdf_name>.wav by default
"""

import argparse
import os
import re
import sys

# ── 1. PDF Text Extraction ────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract and return all text from every page of the given PDF file.

    Args:
        pdf_path: Absolute or relative path to the .pdf file.

    Returns:
        A single string containing the concatenated text of all pages.

    Raises:
        FileNotFoundError: If the PDF file does not exist.
        ValueError:        If no readable text could be extracted.
    """
    try:
        import PyPDF2
    except ImportError:
        sys.exit("[ERROR] PyPDF2 is not installed. Run:  pip install PyPDF2")

    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    print(f"[INFO] Reading PDF: {pdf_path}")
    pages_text = []

    with open(pdf_path, "rb") as fh:
        reader = PyPDF2.PdfReader(fh)
        total_pages = len(reader.pages)
        print(f"[INFO] Total pages detected: {total_pages}")

        for page_num, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""
            pages_text.append(page_text)
            print(f"[INFO]   Page {page_num}/{total_pages} — {len(page_text)} characters extracted")

    full_text = "\n".join(pages_text)

    if not full_text.strip():
        raise ValueError(
            "No readable text found in the PDF. "
            "The file may be scanned/image-based and would require OCR."
        )

    print(f"[INFO] Extraction complete — {len(full_text)} characters total.\n")
    return full_text


# ── 2. Text Cleaning ──────────────────────────────────────────────────────────

def clean_text(raw_text: str) -> str:
    """
    Sanitise extracted PDF text to make it more natural for speech synthesis.

    Cleaning steps applied:
        • Collapse runs of whitespace / stray newlines into single spaces.
        • Remove non-printable / control characters.
        • Strip hyphenation artefacts from line-wrapped words (e.g. "syl-\nlable").
        • Normalise common ligatures (ﬁ → fi, ﬂ → fl, etc.).
        • Trim leading/trailing whitespace.

    Args:
        raw_text: The raw string returned by extract_text_from_pdf().

    Returns:
        A cleaned string ready for TTS conversion.
    """
    # Normalise common PDF ligature characters
    ligatures = {"ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl", "ﬀ": "ff", "ﬅ": "st"}
    for lig, replacement in ligatures.items():
        raw_text = raw_text.replace(lig, replacement)

    # Re-join hyphenated line-breaks  (word-\nnext → wordnext)
    text = re.sub(r"-\n", "", raw_text)

    # Replace remaining newlines / carriage-returns with a space
    text = text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")

    # Remove non-printable control characters (keep normal punctuation)
    text = re.sub(r"[^\x20-\x7E]", " ", text)

    # Collapse multiple spaces into one
    text = re.sub(r" {2,}", " ", text)

    cleaned = text.strip()
    print(f"[INFO] Text cleaning complete — {len(cleaned)} characters after cleaning.\n")
    return cleaned


# ── 3. Text-to-Speech Conversion ─────────────────────────────────────────────

def text_to_wav(text: str, output_path: str, rate: int = 150, volume: float = 1.0) -> None:
    """
    Convert a text string to speech and save it as a .wav file using pyttsx3.

    Args:
        text:        The cleaned text to be spoken.
        output_path: Destination path for the output .wav file.
        rate:        Words-per-minute speech rate (default 150).
        volume:      Volume level between 0.0 and 1.0 (default 1.0 = maximum).

    Raises:
        RuntimeError: If the TTS engine fails to initialise or save the file.
    """
    try:
        import pyttsx3
    except ImportError:
        sys.exit("[ERROR] pyttsx3 is not installed. Run:  pip install pyttsx3")

    print("[INFO] Initialising TTS engine (pyttsx3)…")
    engine = pyttsx3.init()

    # ── Configure voice properties ──
    engine.setProperty("rate", rate)       # speech speed (words per minute)
    engine.setProperty("volume", volume)   # 0.0 – 1.0

    # List available voices and pick the first English one if present
    voices = engine.getProperty("voices")
    for voice in voices:
        if "english" in voice.name.lower() or "en" in (voice.languages[0] if voice.languages else ""):
            engine.setProperty("voice", voice.id)
            print(f"[INFO] Voice selected: {voice.name}")
            break

    # ── Save to file ──
    print(f"[INFO] Converting text to speech and saving to: {output_path}")
    print("[INFO] This may take a while for long documents — please wait…")

    engine.save_to_file(text, output_path)
    engine.runAndWait()

    if os.path.isfile(output_path):
        size_kb = os.path.getsize(output_path) / 1024
        print(f"[INFO] Audio saved successfully — {size_kb:.1f} KB\n")
    else:
        raise RuntimeError(
            f"pyttsx3 finished but the output file was not created: {output_path}\n"
            "This can happen on headless Linux systems without a suitable audio driver.\n"
            "Try installing 'espeak':  sudo apt-get install espeak"
        )


# ── 4. Main Orchestration ─────────────────────────────────────────────────────

def convert_pdf_to_audiobook(
    pdf_path: str,
    output_path: str | None = None,
    rate: int = 150,
    volume: float = 1.0,
) -> str:
    """
    Full pipeline: PDF → extracted text → cleaned text → .wav audio file.

    Args:
        pdf_path:    Path to the source PDF file.
        output_path: Optional destination .wav path.
                     Defaults to <pdf_basename>.wav in the same directory.
        rate:        TTS speech rate in words per minute.
        volume:      TTS volume (0.0 – 1.0).

    Returns:
        The absolute path of the saved .wav file.
    """
    # Derive default output path
    if output_path is None:
        base = os.path.splitext(os.path.abspath(pdf_path))[0]
        output_path = base + ".wav"

    # Ensure the output directory exists
    out_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(out_dir, exist_ok=True)

    # Step 1 — Extract
    raw_text = extract_text_from_pdf(pdf_path)

    # (Optional) Preview first 300 characters
    preview = raw_text[:300].replace("\n", " ")
    print(f"[PREVIEW] First 300 characters of extracted text:\n  {preview}…\n")

    # Step 2 — Clean
    clean = clean_text(raw_text)

    # Step 3 — Convert & Save
    text_to_wav(clean, output_path, rate=rate, volume=volume)

    print(f"[DONE] Audiobook created: {os.path.abspath(output_path)}")
    return output_path


# ── CLI Entry Point ───────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a PDF file into a WAV audiobook using PyPDF2 + pyttsx3.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python Innocent_Amos_Audiobook.py --input book.pdf
  python Innocent_Amos_Audiobook.py --input book.pdf --output my_audiobook.wav
  python Innocent_Amos_Audiobook.py --input book.pdf --rate 130 --volume 0.9
        """,
    )
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Path to the source PDF file (required).",
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Path for the output .wav file. Defaults to <input_name>.wav.",
    )
    parser.add_argument(
        "--rate", "-r",
        type=int,
        default=150,
        help="Speech rate in words per minute (default: 150).",
    )
    parser.add_argument(
        "--volume", "-v",
        type=float,
        default=1.0,
        help="Volume level between 0.0 and 1.0 (default: 1.0).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    convert_pdf_to_audiobook(
        pdf_path=args.input,
        output_path=args.output,
        rate=args.rate,
        volume=args.volume,
    )
