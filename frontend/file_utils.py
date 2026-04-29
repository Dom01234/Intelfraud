import pdfplumber
import io
from PIL import Image
# Optional: import pytesseract if available
try:
    import pytesseract
except ImportError:
    pytesseract = None

def extract_text_from_pdf(file_bytes):
    """Extracts text from a PDF file using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        return f"Error extracting PDF text: {str(e)}"
    return text

def extract_text_from_image(file_bytes):
    """Extracts text from an image using pytesseract OCR."""
    if not pytesseract:
        return "OCR Error: Tesseract engine not found. To enable image scanning, install Tesseract-OCR on your system and the 'pytesseract' library."
    
    try:
        img = Image.open(io.BytesIO(file_bytes))
        text = pytesseract.image_to_string(img)
        return text.strip()
    except Exception as e:
        return f"Error extracting image text: {str(e)}"

def process_uploaded_file(uploaded_file):
    """Router to process different file types."""
    # Read file content
    file_bytes = uploaded_file.getvalue()
    content_type = uploaded_file.type
    
    if content_type == "application/pdf":
        extracted_text = extract_text_from_pdf(file_bytes)
    elif content_type in ["image/png", "image/jpeg", "image/jpg"] or content_type is None:
        # st.camera_input might not have a type set, so we check content
        extracted_text = extract_text_from_image(file_bytes)
    elif content_type == "text/plain":
        extracted_text = str(file_bytes, "utf-8")
    else:
        # Try to read as text if unknown
        try:
            extracted_text = str(file_bytes, "utf-8")
        except:
            extracted_text = "Unsupported file type or encoding."
        
    return extracted_text
