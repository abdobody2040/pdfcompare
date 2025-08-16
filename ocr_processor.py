"""
OCR processing module with Tesseract integration for multilingual text extraction.
Supports 50+ languages with special handling for RTL and Indic scripts.
"""

import os
import tempfile
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import pdf2image
from typing import List, Dict, Tuple, Optional
import numpy as np
import cv2
from language_config import LANGUAGE_PACKS, get_ocr_language, is_rtl_language

class OCRProcessor:
    def __init__(self):
        """Initialize OCR processor with Tesseract configuration."""
        # Set Tesseract path if needed (usually not required on Linux)
        if os.name == 'nt':  # Windows
            pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # Test Tesseract installation
        try:
            pytesseract.get_tesseract_version()
            print("Tesseract OCR initialized successfully")
        except Exception as e:
            print(f"Tesseract initialization error: {e}")
            raise
    
    def extract_text_from_pdf(self, pdf_path: str, language: str = "en") -> List[Dict]:
        """
        Extract text from PDF using OCR.
        Returns list of dictionaries with page number, text, and metadata.
        """
        try:
            # Try to convert PDF to images with error handling
            try:
                images = pdf2image.convert_from_path(pdf_path, dpi=300)
            except Exception as e:
                print(f"PDF to image conversion failed (poppler issue): {e}")
                # Fallback to text extraction only
                return self._extract_text_fallback(pdf_path, language)
            
            results = []
            
            ocr_lang = get_ocr_language(language)
            is_rtl = is_rtl_language(language)
            
            for page_num, image in enumerate(images, 1):
                # Preprocess image for better OCR
                processed_image = self._preprocess_image(image)
                
                # Configure OCR parameters
                config = self._get_tesseract_config(language, is_rtl)
                
                # Extract text
                try:
                    text = pytesseract.image_to_string(
                        processed_image,
                        lang=ocr_lang,
                        config=config
                    )
                    
                    # Get detailed OCR data (bounding boxes, confidence)
                    data = pytesseract.image_to_data(
                        processed_image,
                        lang=ocr_lang,
                        config=config,
                        output_type=pytesseract.Output.DICT
                    )
                    
                    # Post-process text for specific languages
                    text = self._postprocess_text(text, language)
                    
                    results.append({
                        'page': page_num,
                        'text': text,
                        'language': language,
                        'is_rtl': is_rtl,
                        'confidence': self._calculate_average_confidence(data),
                        'word_count': len(text.split()) if text else 0,
                        'bbox_data': data
                    })
                    
                except Exception as e:
                    print(f"OCR failed for page {page_num}: {e}")
                    results.append({
                        'page': page_num,
                        'text': '',
                        'language': language,
                        'is_rtl': is_rtl,
                        'confidence': 0.0,
                        'word_count': 0,
                        'error': str(e)
                    })
            
            return results
            
        except Exception as e:
            print(f"PDF processing failed: {e}")
            # Try fallback method
            try:
                return self._extract_text_fallback(pdf_path, language)
            except Exception as fallback_error:
                print(f"Fallback extraction also failed: {fallback_error}")
                raise e
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image to improve OCR accuracy.
        """
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert PIL to OpenCV format
        cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # Apply image processing techniques
        # 1. Noise reduction
        cv_image = cv2.medianBlur(cv_image, 3)
        
        # 2. Convert to grayscale
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        
        # 3. Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # 4. Morphological operations to clean up
        kernel = np.ones((1, 1), np.uint8)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        
        # Convert back to PIL Image
        processed_image = Image.fromarray(thresh)
        
        # Additional PIL enhancements
        processed_image = processed_image.filter(ImageFilter.MedianFilter())
        enhancer = ImageEnhance.Contrast(processed_image)
        processed_image = enhancer.enhance(1.2)
        
        return processed_image
    
    def _get_tesseract_config(self, language: str, is_rtl: bool) -> str:
        """
        Get Tesseract configuration string for specific language.
        """
        config = '--oem 3 --psm 6'  # Use LSTM OCR Engine Mode, assume uniform block of text
        
        # Special configurations for different script types
        if is_rtl:
            # For RTL languages
            config += ' -c preserve_interword_spaces=1'
        
        if language in ['ar', 'fa', 'ur']:
            # Arabic script specific settings
            config += ' -c textord_heavy_nr=1'
        elif language in ['hi', 'bn', 'ta', 'te', 'mr', 'gu', 'pa', 'kn', 'ml', 'or', 'as', 'ne', 'si']:
            # Indic script specific settings
            config += ' -c textord_heavy_nr=1'
        elif language in ['zh', 'ja', 'ko']:
            # CJK specific settings
            config += ' -c textord_heavy_nr=1 -c chop_enable=1'
        elif language in ['th', 'my', 'km', 'lo']:
            # Southeast Asian scripts
            config += ' -c textord_heavy_nr=1'
        
        return config
    
    def _postprocess_text(self, text: str, language: str) -> str:
        """
        Post-process extracted text for specific languages.
        """
        if not text:
            return text
        
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Language-specific post-processing
        if language == 'ar':
            # Arabic text processing
            text = self._process_arabic_text(text)
        elif language == 'hi':
            # Hindi text processing
            text = self._process_hindi_text(text)
        elif language in ['zh', 'ja', 'ko']:
            # CJK text processing
            text = self._process_cjk_text(text)
        
        return text
    
    def _process_arabic_text(self, text: str) -> str:
        """Process Arabic text with diacritic handling."""
        try:
            # Remove or normalize Arabic diacritics if needed
            import unicodedata
            
            # Normalize Arabic text
            text = unicodedata.normalize('NFKC', text)
            
            # Fix common OCR errors in Arabic
            replacements = {
                'ة': 'ه',  # Common confusion
                'ي': 'ى',  # Alif maqsura confusion
            }
            
            for old, new in replacements.items():
                text = text.replace(old, new)
            
            return text
        except Exception as e:
            print(f"Arabic text processing failed: {e}")
            return text
    
    def _process_hindi_text(self, text: str) -> str:
        """Process Hindi text with Devanagari script handling."""
        try:
            import unicodedata
            
            # Normalize Devanagari text
            text = unicodedata.normalize('NFKC', text)
            
            # Fix common OCR errors in Hindi
            # Add specific corrections based on common Tesseract errors
            
            return text
        except Exception as e:
            print(f"Hindi text processing failed: {e}")
            return text
    
    def _process_cjk_text(self, text: str) -> str:
        """Process CJK (Chinese, Japanese, Korean) text."""
        try:
            import unicodedata
            
            # Normalize CJK text
            text = unicodedata.normalize('NFKC', text)
            
            # Remove spaces between CJK characters (they don't use spaces)
            import re
            # Remove spaces between CJK characters
            text = re.sub(r'(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])', '', text)
            text = re.sub(r'(?<=[\u3040-\u309f])\s+(?=[\u3040-\u309f])', '', text)
            text = re.sub(r'(?<=[\u30a0-\u30ff])\s+(?=[\u30a0-\u30ff])', '', text)
            text = re.sub(r'(?<=[\uac00-\ud7af])\s+(?=[\uac00-\ud7af])', '', text)
            
            return text
        except Exception as e:
            print(f"CJK text processing failed: {e}")
            return text
    
    def _calculate_average_confidence(self, ocr_data: Dict) -> float:
        """Calculate average confidence from OCR data."""
        try:
            confidences = [conf for conf in ocr_data.get('conf', []) if conf > 0]
            return sum(confidences) / len(confidences) if confidences else 0.0
        except Exception:
            return 0.0
    
    def extract_text_from_image(self, image_path: str, language: str = "en") -> Dict:
        """
        Extract text from a single image file.
        """
        try:
            image = Image.open(image_path)
            processed_image = self._preprocess_image(image)
            
            ocr_lang = get_ocr_language(language)
            is_rtl = is_rtl_language(language)
            config = self._get_tesseract_config(language, is_rtl)
            
            text = pytesseract.image_to_string(
                processed_image,
                lang=ocr_lang,
                config=config
            )
            
            data = pytesseract.image_to_data(
                processed_image,
                lang=ocr_lang,
                config=config,
                output_type=pytesseract.Output.DICT
            )
            
            text = self._postprocess_text(text, language)
            
            return {
                'text': text,
                'language': language,
                'is_rtl': is_rtl,
                'confidence': self._calculate_average_confidence(data),
                'word_count': len(text.split()) if text else 0,
                'bbox_data': data
            }
            
        except Exception as e:
            print(f"Image OCR failed: {e}")
            return {
                'text': '',
                'language': language,
                'is_rtl': False,
                'confidence': 0.0,
                'word_count': 0,
                'error': str(e)
            }
    
    def _extract_text_fallback(self, pdf_path: str, language: str) -> List[Dict]:
        """
        Fallback text extraction method when pdf2image/poppler is not available.
        Uses direct PDF text extraction instead of OCR.
        """
        try:
            import PyPDF2
            import pdfplumber
            
            results = []
            
            # Try pdfplumber first (better for complex PDFs)
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    for page_num, page in enumerate(pdf.pages, 1):
                        text = page.extract_text() or ""
                        
                        # Extract tables if any
                        tables = page.extract_tables()
                        table_text = ""
                        if tables:
                            for table in tables:
                                for row in table:
                                    if row:
                                        table_text += " | ".join([cell or "" for cell in row]) + "\n"
                        
                        # Combine text and table text
                        combined_text = text
                        if table_text:
                            combined_text += "\n\nTables:\n" + table_text
                        
                        results.append({
                            'page': page_num,
                            'text': combined_text,
                            'language': language,
                            'is_rtl': is_rtl_language(language),
                            'confidence': 0.9,  # High confidence for direct text extraction
                            'word_count': len(combined_text.split()) if combined_text else 0,
                            'bbox_data': None,
                            'extraction_method': 'text_fallback'
                        })
                
                print(f"Successfully extracted text from {len(results)} pages using fallback method")
                return results
                
            except Exception as pdfplumber_error:
                print(f"pdfplumber failed: {pdfplumber_error}, trying PyPDF2")
                
                # Fallback to PyPDF2
                with open(pdf_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    
                    for page_num, page in enumerate(reader.pages, 1):
                        try:
                            text = page.extract_text() or ""
                            
                            results.append({
                                'page': page_num,
                                'text': text,
                                'language': language,
                                'is_rtl': is_rtl_language(language),
                                'confidence': 0.8,  # Lower confidence for PyPDF2
                                'word_count': len(text.split()) if text else 0,
                                'bbox_data': None,
                                'extraction_method': 'pypdf2_fallback'
                            })
                        except Exception as page_error:
                            print(f"Failed to extract text from page {page_num}: {page_error}")
                            results.append({
                                'page': page_num,
                                'text': '',
                                'language': language,
                                'is_rtl': is_rtl_language(language),
                                'confidence': 0.0,
                                'word_count': 0,
                                'error': str(page_error),
                                'extraction_method': 'failed'
                            })
                
                print(f"Extracted text from {len(results)} pages using PyPDF2 fallback")
                return results
                
        except Exception as e:
            print(f"All fallback methods failed: {e}")
            raise
    
    def get_available_languages(self) -> List[str]:
        """Get list of available Tesseract languages."""
        try:
            return pytesseract.get_languages()
        except Exception as e:
            print(f"Failed to get available languages: {e}")
            return ['eng']

# Global instance
ocr_processor = OCRProcessor()
