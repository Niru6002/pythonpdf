import os
import tiktoken
from PyPDF2 import PdfReader
import google.generativeai as genai
import re
import time
try:
    import pytesseract
    from pdf2image import convert_from_path
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("OCR libraries not available. Install with: pip install pytesseract pdf2image")

genai.configure(api_key="API Key here")

max_length = 15000

def get_new_filename_from_gemini(pdf_content):
    prompt = (
        "You are a helpful assistant designed to output a filename. "
        "Please reply with a filename that consists only of English characters, numbers, and underscores, "
        "and is no longer than 50 characters. Do not include characters outside of these, as the system may crash. "
        "Do not reply in JSON format, just reply with text."
    )
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    time.sleep(2) 
    
    try:
        response = model.generate_content(f"{prompt}\n\nPDF Content: {pdf_content}")
        initial_filename = response.text.strip()
        filename = validate_and_trim_filename(initial_filename)
        return filename
    except Exception as e:
        print(f"Error generating filename with Gemini: {e}")
        timestamp = time.strftime('%Y%m%d%H%M%S', time.gmtime())
        return f'pdf_file_{timestamp}'

def extract_text_with_ocr(filepath):
    if not OCR_AVAILABLE:
        print("OCR not available, falling back to timestamp filename")
        return None
    
    try:
        images = convert_from_path(filepath, first_page=1, last_page=1)
        if not images:
            return None
            
        text = pytesseract.image_to_string(images[0])
        return text.strip()
    except Exception as e:
        if "poppler" in str(e).lower():
            print("Poppler not found. Please download and install from: https://github.com/oschwartz10612/poppler-windows/releases/")
            print("Extract to C:\\poppler and add C:\\poppler\\bin to your PATH environment variable")
        else:
            print(f"OCR failed: {e}")
        return None

def validate_and_trim_filename(initial_filename):
    allowed_chars = r'[a-zA-Z0-9_]'
    
    if not initial_filename:
        timestamp = time.strftime('%Y%m%d%H%M%S', time.gmtime())
        return f'empty_file_{timestamp}'
    
    if re.match("^[A-Za-z0-9_]$", initial_filename):
        return initial_filename if len(initial_filename) <= 100 else initial_filename[:100]
    else:
        cleaned_filename = re.sub("^[A-Za-z0-9_]$", '', initial_filename)
        return cleaned_filename if len(cleaned_filename) <= 100 else cleaned_filename[:100]

def rename_pdfs_in_directory(directory):
    pdf_contents = []
    files = [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
    files.sort(key=lambda x: os.path.getmtime(os.path.join(directory, x)), reverse=True)
    for filename in files:
        if filename.endswith(".pdf"):
            filepath = os.path.join(directory, filename)
            print(f"Reading file {filepath}")
            pdf_content = pdfs_to_text_string(filepath)
            
            if pdf_content == "IMAGE_BASED_PDF":
                print(f"Detected image-based PDF: {filename}")
                base_name = os.path.splitext(filename)[0]
                new_file_name = f"image_pdf_{base_name}"[:50]
                new_file_name = re.sub(r'[^a-zA-Z0-9_]', '_', new_file_name)
            else:
                new_file_name = get_new_filename_from_gemini(pdf_content)
            
            existing_files = [f[:-4] for f in os.listdir(directory) if f.endswith(".pdf")]
            original_name = new_file_name
            counter = 1
            while new_file_name in existing_files:
                new_file_name = f"{original_name}_{counter:02d}"
                counter += 1
                print(f"Filename collision detected, trying: {new_file_name}")

            new_filepath = os.path.join(directory, new_file_name + ".pdf")
            try:
                os.rename(filepath, new_filepath)
                print(f"File renamed to {new_filepath}")
            except Exception as e:
                print(f"An error occurred while renaming the file: {e}")

def pdfs_to_text_string(filepath):
    with open(filepath, 'rb') as file:
        reader = PdfReader(file)
        content = reader.pages[0].extract_text()
        
        meaningful_content = content.strip()
        if len(meaningful_content) < 50:  # probably an image-based PDF
            print("Detected image-based PDF, attempting OCR...")
            ocr_content = extract_text_with_ocr(filepath)
            if ocr_content and len(ocr_content.strip()) > 20:
                content = ocr_content
                print(f"OCR extracted {len(content)} characters")
            else:
                return "IMAGE_BASED_PDF"
            
        encoding = tiktoken.get_encoding("cl100k_base")
        num_tokens = len(encoding.encode(content))
        if num_tokens > max_length:
            content = content_token_cut(content, num_tokens, max_length)
        return content

def content_token_cut(content, num_tokens, max_length):
    content_length = len(content)
    while num_tokens > max_length:
        ratio = num_tokens / max_length
        new_length = int(content_length * num_tokens * (90 / 100))
        content = content[:new_length]
        num_tokens = len(tiktoken.get_encoding("cl100k_base").encode(content))
    return content

def main():
    directory = r'C:\Users\niran\Downloads\Sem_III_CSE_2022Batch_QPs_compre'
    if directory == '':
      directory = input("Please input your path:")
    rename_pdfs_in_directory(directory)

if __name__ == "__main__":
    main()