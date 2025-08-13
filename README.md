
# PDF Auto Renamer (Gemini + OCR)

Automatically rename PDF files based on their first page textual content using Google Gemini. Falls back to OCR (Tesseract + pdf2image) for image-based PDFs, and uses a sanitized timestamp-based strategy when content extraction fails.

## Features
- Reads newest PDFs first and renames them in-place.
- Uses Gemini (`gemini-2.5-flash`) to suggest semantic filenames.
- Optional OCR for scanned/image-only PDFs (first page).
- Token length trimming with `tiktoken` to stay within model limits.
- Collision-safe renaming with incremental suffixes.
- Strict filename sanitization (alphanumeric + underscore).

## Project File
- Core script: [script.py](script.py)

## Key Functions
- [`get_new_filename_from_gemini`](script.py): Generates a semantic filename via Gemini.
- [`extract_text_with_ocr`](script.py): Extracts text from first page using Tesseract (if available).
- [`validate_and_trim_filename`](script.py): Sanitizes and truncates model output.
- [`rename_pdfs_in_directory`](script.py): Orchestrates reading and renaming of PDFs in a directory.
- [`pdfs_to_text_string`](script.py): Extracts (or OCRs) the first page text and trims token length.
- [`content_token_cut`](script.py): Iteratively trims content to fit `max_length` token budget.
- [`main`](script.py): Entry point; sets the target directory and kicks off renaming.

## Requirements
Python 3.9+

Mandatory:
```
pip install google-generativeai PyPDF2 tiktoken
```

Optional (for OCR of scanned PDFs):
```
pip install pytesseract pdf2image
```

### Windows Poppler (for pdf2image)
1. Download a Poppler build: https://github.com/oschwartz10612/poppler-windows/releases/
2. Extract to: C:\poppler
3. Add C:\poppler\bin to PATH.
4. Verify:
```
pdfinfo -v
```

### Tesseract
- Windows: Install from https://github.com/UB-Mannheim/tesseract/wiki
- Ensure `tesseract` is on PATH or set `pytesseract.pytesseract.tesseract_cmd`.

## Google Gemini API Key
Set your API key securely (do NOT hardcode in source):
```
setx GEMINI_API_KEY "your_key_here"        # Windows (new sessions)
export GEMINI_API_KEY="your_key_here"      # macOS/Linux
```
Then in code (replace current line):
```python
import os, google.generativeai as genai
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
```

## Setup (Recommended Virtual Env)
```
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt  # (create one or install manually)
```

Example `requirements.txt` (optional):
```
google-generativeai
PyPDF2
tiktoken
pytesseract
pdf2image
```

## Usage
1. Place PDFs in a target directory.
2. Edit the `directory` variable in [`main`](script.py) or leave empty to be prompted.
3. Run:
```
python script.py
```
4. Watch console output for:
   - Extraction status
   - OCR fallback
   - Gemini filename suggestion
   - Collision handling

## Example Output
```
Reading file C:\Path\sample.pdf
Detected image-based PDF, attempting OCR...
OCR extracted 312 characters
File renamed to C:\Path\operating_systems_intro.pdf
```

## How Filenames Are Chosen
1. Extract text from first page using `PyPDF2`.
2. If too short (< 50 chars), attempt OCR.
3. If still no usable text → prefix `image_pdf_<original>`.
4. Otherwise pass truncated content (token-limited) to Gemini.
5. Sanitize to `[A-Za-z0-9_]`, truncate to 50 chars (effective target).
6. Resolve collisions by appending `_01`, `_02`, etc.

## Adjusting Token Budget
Modify `max_length` in [script.py](script.py):
```python
max_length = 15000
```

## Safety / Notes
- Make backups before running (renames are destructive).
- Only the first page is inspected—extend logic in [`pdfs_to_text_string`](script.py) if needed.
- Regex in [`validate_and_trim_filename`](script.py) is conservative; adjust if you want dashes or spaces.
- Network/API failures fall back to timestamp-based names.

## Extending
Ideas:
- Process all pages for better context.
- Add CLI arguments (e.g., `argparse`).
- Support dry-run mode (print planned renames).
- Log to a file.

## Troubleshooting
| Issue | Fix |
|-------|-----|
| OCR libraries not available | Install optional deps + Poppler + Tesseract |
| API errors | Check key / network / quota |
| Filenames look empty | Improve prompt or lower token trim |
| Unicode in output | Sanitization replaces unsupported chars with `_` |

## Disclaimer
Use responsibly; ensure compliance with API usage policies and data privacy requirements.

## License
Add a license file if distributing.

---
Happy automated renaming!
