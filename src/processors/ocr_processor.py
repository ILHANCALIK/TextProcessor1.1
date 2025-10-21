"""
Enhanced OCR processor for TextProcessor1.1
Handles image preprocessing and OCR with improved error handling.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image

from .base_processor import BaseProcessor
from ..config import config

try:
    import pytesseract
    import pdf2image
    OCR_AVAILABLE = True
    
    # Configure tesseract path if not in system PATH
    # Check common installation locations
    import os
    tesseract_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\u\Python\tesseract-main\tesseract.exe',
        r'C:\u\Python\tesseract-main\bin\tesseract.exe',
    ]
    for path in tesseract_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            break
except ImportError:
    OCR_AVAILABLE = False


class OCRProcessor(BaseProcessor):
    """
    Handles all OCR-related tasks including advanced image preprocessing.
    """
    
    def __init__(self, languages: Optional[List[str]] = None):
        """
        Initialize the OCR processor.
        
        Args:
            languages: List of language codes for OCR (e.g., ['tur', 'eng'])
                      'auto' is not a valid Tesseract language and will be filtered out
        """
        super().__init__()
        
        # Get languages, filtering out invalid codes like 'auto'
        input_languages = languages or config.get('ocr', 'default_languages', ['eng'])
        
        # Filter out 'auto' and other non-Tesseract language codes
        # 'auto' is for translation, not OCR
        valid_languages = [lang for lang in input_languages if lang not in ['auto', '']]
        
        # If all languages were filtered out, default to English
        self.languages = valid_languages if valid_languages else ['eng']
        
        if languages and len(valid_languages) < len(input_languages):
            filtered = set(input_languages) - set(valid_languages)
            self.log_warning(
                f"Filtered out invalid OCR language codes: {filtered}. "
                f"Using: {self.languages}"
            )
        self.preprocessing_enabled = config.get('ocr', 'preprocessing_enabled', True)
        self.tesseract_psm = config.get('ocr', 'tesseract_psm', 4)
        self.tesseract_oem = config.get('ocr', 'tesseract_oem', 3)
        self.fallback_psm = config.get('ocr', 'fallback_psm', 6)
        
        if not OCR_AVAILABLE:
            self.log_error(
                "OCR libraries not installed. OCR support disabled.\n"
                "Install with: pip install pytesseract pillow pdf2image\n"
                "Also install Tesseract OCR: https://github.com/tesseract-ocr/tesseract\n"
                "And Poppler for PDF: https://github.com/oschwartz10612/poppler-windows/releases"
            )
        
        try:
            import cv2
            self.cv2_available = True
        except ImportError:
            self.cv2_available = False
            self.log_warning(
                "OpenCV not installed. Advanced image preprocessing disabled.\n"
                "Install with: pip install opencv-python"
            )
    
    def process(self, image_path: str) -> str:
        """
        Process an image file with OCR.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text
        """
        try:
            image = Image.open(image_path)
            if self.preprocessing_enabled:
                image = self.preprocess_image_advanced(image)
            return self.run_ocr_with_fallback(image, '+'.join(self.languages))
        except Exception as e:
            self.log_error(f"Error processing image {image_path}: {e}", exc_info=True)
            return ""
    
    def _deskew(self, image: np.ndarray) -> np.ndarray:
        """
        Corrects the skew of an image.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Deskewed image
        """
        if not self.cv2_available:
            return image
        
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            gray = cv2.bitwise_not(gray)
            coords = np.column_stack(np.where(gray > 0))
            
            if len(coords) == 0:
                self.log_warning("No content found for deskewing")
                return image
            
            angle = cv2.minAreaRect(coords)[-1]
            if angle < -45:
                angle = -(90 + angle)
            else:
                angle = -angle
            
            (h, w) = image.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(
                image, M, (w, h),
                flags=cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REPLICATE
            )
            
            self.log_debug(f"Deskewed image by {angle:.2f} degrees")
            return rotated
        except Exception as e:
            self.log_error(f"Error during deskewing: {e}", exc_info=True)
            return image
    
    def preprocess_image_advanced(self, image: Image.Image) -> Image.Image:
        """
        Advanced image preprocessing for better OCR results.
        
        Args:
            image: PIL Image to preprocess
            
        Returns:
            Preprocessed PIL Image
        """
        if not self.cv2_available:
            self.log_warning("OpenCV not available. Skipping advanced preprocessing.")
            return image
        
        try:
            # Convert PIL to OpenCV format
            open_cv_image = np.array(image)
            
            # Convert to grayscale
            gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
            
            # Deskew the image
            deskewed_image = self._deskew(open_cv_image)
            gray = cv2.cvtColor(deskewed_image, cv2.COLOR_BGR2GRAY)
            
            # Apply adaptive thresholding
            processed_image = cv2.adaptiveThreshold(
                gray, 255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Denoising
            processed_image = cv2.fastNlMeansDenoising(processed_image, None, 10, 7, 21)
            
            self.log_debug("Applied advanced image preprocessing")
            return Image.fromarray(processed_image)
        except Exception as e:
            self.log_error(f"Error during image preprocessing: {e}", exc_info=True)
            return image
    
    def run_ocr(self, image: Image.Image, lang: str) -> str:
        """
        Run Tesseract OCR on a single image with optimized settings.
        
        Args:
            image: PIL Image to process
            lang: Language code(s) for OCR
            
        Returns:
            Extracted text
        """
        if not OCR_AVAILABLE:
            self.log_error("OCR not available")
            return ""
        
        try:
            # Use simpler config for better results
            custom_config = f'--oem {self.tesseract_oem} --psm {self.tesseract_psm}'
            text = pytesseract.image_to_string(image, lang=lang, config=custom_config)
            return text
        except Exception as e:
            self.log_error(f"OCR failed: {e}", exc_info=True)
            return ""
    
    def run_ocr_with_fallback(self, image: Image.Image, lang: str) -> str:
        """
        Run OCR with a primary PSM and fallback to another if needed.
        
        Args:
            image: PIL Image to process
            lang: Language code(s) for OCR
            
        Returns:
            Extracted text
        """
        if not OCR_AVAILABLE:
            return ""
        
        try:
            # Try with primary PSM first
            text = self.run_ocr(image, lang)
            
            # If result is very short or empty, try fallback PSM
            if len(text.strip()) < 20:
                self.log_info(f"OCR result short, trying fallback PSM {self.fallback_psm}")
                custom_config = f'-l {lang} --oem {self.tesseract_oem} --psm {self.fallback_psm}'
                fallback_text = pytesseract.image_to_string(image, config=custom_config)
                if len(fallback_text.strip()) > len(text.strip()):
                    self.log_debug("Fallback PSM produced better results")
                    return fallback_text
            
            return text
        except Exception as e:
            self.log_error(f"OCR with fallback failed: {e}", exc_info=True)
            return ""
    
    def ocr_pdf(
        self, 
        pdf_path: str, 
        use_preprocessing: Optional[bool] = None,
        low_memory: bool = False
    ) -> str:
        """
        Perform OCR on a PDF file, page by page.
        
        Args:
            pdf_path: Path to PDF file
            use_preprocessing: Whether to use advanced preprocessing (default: from config)
            low_memory: If True, process one page at a time to save memory (slower but uses less RAM)
            
        Returns:
            Extracted text from all pages
        """
        if not OCR_AVAILABLE:
            self.log_error("OCR is not available")
            return ""
        
        if use_preprocessing is None:
            use_preprocessing = self.preprocessing_enabled
        
        self.log_info(f"Starting OCR for {pdf_path} (low_memory={low_memory})")
        
        try:
            # Get page count first
            from pypdf import PdfReader
            try:
                with open(pdf_path, 'rb') as f:
                    reader = PdfReader(f)
                    page_count = len(reader.pages)
            except:
                # Fallback: convert all pages to get count
                images = pdf2image.convert_from_path(pdf_path)
                page_count = len(images)
                if not low_memory:
                    # Process all at once if already loaded
                    return self._ocr_images_batch(images, use_preprocessing)
                # Otherwise continue with page-by-page
                del images
            
            full_text = ""
            lang_str = '+'.join(self.languages)
            
            if low_memory:
                # Process one page at a time to minimize memory usage
                for page_num in range(1, page_count + 1):
                    self.log_info(f"Processing page {page_num}/{page_count}")
                    
                    # Convert only this page
                    images = pdf2image.convert_from_path(
                        pdf_path,
                        first_page=page_num,
                        last_page=page_num
                    )
                    
                    if images:
                        image = images[0]
                        
                        if use_preprocessing:
                            self.log_debug("Applying advanced image preprocessing")
                            processed_image = self.preprocess_image_advanced(image)
                        else:
                            processed_image = image
                        
                        text = self.run_ocr_with_fallback(processed_image, lang_str)
                        full_text += text + "\n\n"
                        
                        # Explicitly free memory
                        del image, processed_image, images
            else:
                # Load all pages at once (faster but uses more memory)
                images = pdf2image.convert_from_path(pdf_path)
                full_text = self._ocr_images_batch(images, use_preprocessing)
            
            self.log_info("OCR completed successfully")
            return full_text
        except Exception as e:
            self.log_error(f"Error during PDF OCR: {e}", exc_info=True)
            return ""
    
    def _ocr_images_batch(self, images: List, use_preprocessing: bool) -> str:
        """
        Process a list of images with OCR.
        
        Args:
            images: List of PIL images
            use_preprocessing: Whether to apply preprocessing
            
        Returns:
            Extracted text from all images
        """
        full_text = ""
        lang_str = '+'.join(self.languages)
        
        for i, image in enumerate(images):
            self.log_info(f"Processing page {i + 1}/{len(images)}")
            
            if use_preprocessing:
                self.log_debug("Applying advanced image preprocessing")
                processed_image = self.preprocess_image_advanced(image)
            else:
                processed_image = image
            
            text = self.run_ocr_with_fallback(processed_image, lang_str)
            full_text += text + "\n\n"
        
        return full_text
