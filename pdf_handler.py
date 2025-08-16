"""
PDF handling module for processing and managing PDF files.
Includes utilities for PDF manipulation, page extraction, and metadata handling.
"""

import os
import tempfile
import hashlib
from typing import List, Dict, Optional, Tuple
import PyPDF2
import pdfplumber
from PIL import Image
import pdf2image
import io
import base64

class PDFHandler:
    def __init__(self):
        """Initialize PDF handler."""
        self.temp_dir = tempfile.gettempdir()
    
    def validate_pdf(self, file_path: str) -> bool:
        """
        Validate if the file is a valid PDF.
        """
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                return len(reader.pages) > 0
        except Exception as e:
            print(f"PDF validation failed: {e}")
            return False
    
    def get_pdf_metadata(self, file_path: str) -> Dict:
        """
        Extract metadata from PDF file.
        """
        try:
            metadata = {}
            
            # Using PyPDF2 for basic metadata
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                metadata.update({
                    'pages': len(reader.pages),
                    'encrypted': reader.is_encrypted,
                    'file_size': os.path.getsize(file_path)
                })
                
                if reader.metadata:
                    metadata.update({
                        'title': reader.metadata.get('/Title', ''),
                        'author': reader.metadata.get('/Author', ''),
                        'subject': reader.metadata.get('/Subject', ''),
                        'creator': reader.metadata.get('/Creator', ''),
                        'producer': reader.metadata.get('/Producer', ''),
                        'creation_date': reader.metadata.get('/CreationDate', ''),
                        'modification_date': reader.metadata.get('/ModDate', '')
                    })
            
            # Using pdfplumber for additional metadata
            with pdfplumber.open(file_path) as pdf:
                first_page = pdf.pages[0] if pdf.pages else None
                if first_page:
                    metadata.update({
                        'page_width': first_page.width,
                        'page_height': first_page.height,
                        'has_text': bool(first_page.extract_text()),
                        'has_images': len(first_page.images) > 0
                    })
            
            return metadata
            
        except Exception as e:
            print(f"Failed to extract PDF metadata: {e}")
            return {'error': str(e)}
    
    def extract_text_with_pdfplumber(self, file_path: str) -> List[Dict]:
        """
        Extract text from PDF using pdfplumber (good for text-based PDFs).
        """
        try:
            results = []
            
            with pdfplumber.open(file_path) as pdf:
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
                        'has_tables': len(tables) > 0,
                        'table_count': len(tables),
                        'word_count': len(combined_text.split()) if combined_text else 0,
                        'extraction_method': 'pdfplumber'
                    })
            
            return results
            
        except Exception as e:
            print(f"PDFplumber extraction failed: {e}")
            return []
    
    def convert_pdf_to_images(self, file_path: str, dpi: int = 300) -> List[Image.Image]:
        """
        Convert PDF pages to images for OCR processing.
        """
        try:
            images = pdf2image.convert_from_path(
                file_path,
                dpi=dpi,
                format='RGB',
                thread_count=2
            )
            return images
        except Exception as e:
            print(f"PDF to image conversion failed: {e}")
            return []
    
    def get_pdf_hash(self, file_path: str) -> str:
        """
        Generate a hash for the PDF file for caching purposes.
        """
        try:
            hash_obj = hashlib.sha256()
            with open(file_path, 'rb') as file:
                for chunk in iter(lambda: file.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except Exception as e:
            print(f"Failed to generate PDF hash: {e}")
            return ""
    
    def split_pdf_by_pages(self, file_path: str, page_ranges: List[Tuple[int, int]]) -> List[str]:
        """
        Split PDF into separate files by page ranges.
        Returns list of temporary file paths.
        """
        try:
            temp_files = []
            
            with open(file_path, 'rb') as input_file:
                reader = PyPDF2.PdfReader(input_file)
                
                for i, (start_page, end_page) in enumerate(page_ranges):
                    writer = PyPDF2.PdfWriter()
                    
                    # Add pages to writer (0-indexed)
                    for page_num in range(start_page - 1, min(end_page, len(reader.pages))):
                        if page_num >= 0 and page_num < len(reader.pages):
                            writer.add_page(reader.pages[page_num])
                    
                    # Save to temporary file
                    temp_file = os.path.join(
                        self.temp_dir,
                        f"split_pdf_{i}_{start_page}_{end_page}.pdf"
                    )
                    
                    with open(temp_file, 'wb') as output_file:
                        writer.write(output_file)
                    
                    temp_files.append(temp_file)
            
            return temp_files
            
        except Exception as e:
            print(f"PDF splitting failed: {e}")
            return []
    
    def merge_pdfs(self, file_paths: List[str], output_path: str) -> bool:
        """
        Merge multiple PDF files into one.
        """
        try:
            writer = PyPDF2.PdfWriter()
            
            for file_path in file_paths:
                with open(file_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    for page in reader.pages:
                        writer.add_page(page)
            
            with open(output_path, 'wb') as output_file:
                writer.write(output_file)
            
            return True
            
        except Exception as e:
            print(f"PDF merging failed: {e}")
            return False
    
    def extract_images_from_pdf(self, file_path: str) -> List[Dict]:
        """
        Extract embedded images from PDF.
        """
        try:
            images = []
            
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(reader.pages, 1):
                    if '/XObject' in page['/Resources']:
                        xobjects = page['/Resources']['/XObject'].get_object()
                        
                        for obj_name in xobjects:
                            obj = xobjects[obj_name]
                            
                            if obj['/Subtype'] == '/Image':
                                try:
                                    # Extract image data
                                    data = obj.get_data()
                                    
                                    # Create image info
                                    image_info = {
                                        'page': page_num,
                                        'name': obj_name,
                                        'width': obj['/Width'],
                                        'height': obj['/Height'],
                                        'size': len(data),
                                        'data': base64.b64encode(data).decode('utf-8')
                                    }
                                    
                                    images.append(image_info)
                                    
                                except Exception as e:
                                    print(f"Failed to extract image {obj_name}: {e}")
            
            return images
            
        except Exception as e:
            print(f"Image extraction failed: {e}")
            return []
    
    def is_text_based_pdf(self, file_path: str) -> bool:
        """
        Determine if PDF is text-based or image-based.
        """
        try:
            with pdfplumber.open(file_path) as pdf:
                total_text_length = 0
                pages_checked = min(3, len(pdf.pages))  # Check first 3 pages
                
                for i in range(pages_checked):
                    text = pdf.pages[i].extract_text() or ""
                    total_text_length += len(text.strip())
                
                # If there's substantial text, consider it text-based
                return total_text_length > 100
                
        except Exception as e:
            print(f"Failed to determine PDF type: {e}")
            return False
    
    def cleanup_temp_files(self, file_paths: List[str]):
        """
        Clean up temporary files.
        """
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                print(f"Failed to cleanup {file_path}: {e}")
    
    def save_uploaded_file(self, uploaded_file, filename: str) -> str:
        """
        Save uploaded file to temporary directory and return path.
        """
        try:
            temp_path = os.path.join(self.temp_dir, filename)
            
            with open(temp_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            
            return temp_path
            
        except Exception as e:
            print(f"Failed to save uploaded file: {e}")
            raise

# Global instance
pdf_handler = PDFHandler()
