import pytesseract
import os
import sys

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config

def setup_tesseract():
    """Configures Tesseract path from settings."""
    path = config.get("tesseract_path")
    
    # Check if tesseract is in PATH first
    try:
        pytesseract.get_tesseract_version()
        return True
    except pytesseract.TesseractNotFoundError:
        pass
    except Exception:
        pass

    # Check config path
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        return True
    
    return False

def extract_text(image):
    """Extracts text from a PIL Image."""
    setup_tesseract()
    try:
        text = pytesseract.image_to_string(image)
        return text.strip()
    except Exception as e:
        print(f"OCR Error: {e}")
        return ""

def extract_text_and_metrics(image):
    """
    Extracts structured text and calculates average line height.
    Returns: (text, avg_line_height)
    """
    setup_tesseract()
    try:
        # Step 1: Get structured text (Preserves newlines/paragraphs)
        full_text = pytesseract.image_to_string(image)
        
        # Step 2: Get metrics for font sizing
        data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
        heights = []
        
        n_boxes = len(data['text'])
        for i in range(n_boxes):
            # specific confidence check to filter noise
            if int(data['conf'][i]) > 30 and data['text'][i].strip():
                heights.append(data['height'][i])
        
        avg_height = 0
        if heights:
            avg_height = sum(heights) / len(heights)
            
        return full_text.strip(), avg_height
    except Exception as e:
        print(f"OCR Error: {e}")
        return "", 0

