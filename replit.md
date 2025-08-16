# Polyglot PDF Diff

## Overview

Polyglot PDF Diff is a multilingual PDF comparison tool built with Streamlit that supports 50+ languages including Arabic, Hindi, Chinese, Japanese, and many others. The application uses OCR (Optical Character Recognition) to extract text from PDF documents and provides detailed comparison results with proper handling of right-to-left (RTL) scripts and complex writing systems. It's designed to work efficiently on Replit with integrated database caching for improved performance.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application with responsive design
- **Multilingual UI**: Custom CSS with language-specific font loading (Noto fonts family)
- **Mobile Support**: Responsive design with viewport optimization for mobile devices
- **RTL Support**: Built-in handling for right-to-left languages like Arabic, Hebrew, Persian, and Urdu

### Backend Architecture
- **Modular Design**: Separated into specialized modules for different functionalities
- **Language Detection**: FastText-based automatic language detection with character range fallbacks
- **OCR Processing**: Tesseract OCR integration with language-specific configurations
- **Comparison Engine**: Difflib-based text comparison with multilingual support
- **PDF Handling**: PyPDF2 and pdfplumber for PDF processing and metadata extraction

### Data Storage Solutions
- **Primary Cache**: Replit DB for storing OCR results and comparison data
- **Fallback Storage**: Local dictionary-based storage when Replit DB is unavailable
- **Cache Strategy**: Intelligent caching with configurable expiration times (OCR: 7 days, comparisons: 3 days)
- **Performance Optimization**: Hash-based cache keys for efficient retrieval

### Authentication and Authorization
- No authentication system implemented - designed as a public tool
- File processing is session-based with temporary storage

### Language Support Architecture
- **Language Packs**: Comprehensive configuration for 50+ languages with OCR codes, font specifications, and RTL flags
- **Script Handling**: Special support for complex scripts including Devanagari, Arabic, Chinese, Japanese, Korean, and various Indic scripts
- **Font Loading**: Google Fonts integration for proper rendering of multilingual text
- **Character Detection**: Unicode range-based script detection for automatic language identification

## External Dependencies

### OCR and Image Processing
- **Tesseract OCR**: Core OCR engine with language pack support
- **pytesseract**: Python wrapper for Tesseract
- **pdf2image**: PDF to image conversion for OCR processing
- **PIL (Pillow)**: Image processing and enhancement
- **OpenCV**: Advanced image preprocessing for better OCR accuracy

### PDF Processing
- **PyPDF2**: Basic PDF reading and metadata extraction
- **pdfplumber**: Advanced PDF text extraction and analysis

### Language Detection
- **FastText**: Facebook's language identification model
- **Unicode databases**: Character range detection for script identification

### Web Framework and UI
- **Streamlit**: Main web application framework
- **Google Fonts**: Noto font family for multilingual text rendering

### Database and Caching
- **Replit DB**: Primary storage for caching OCR results and comparisons
- **Pickle**: Data serialization for cache storage
- **Base64**: Encoding for storing binary data in text-based cache

### Development Environment
- **Nix**: Package management for Tesseract and system dependencies
- **Python**: Core runtime environment
- **Replit**: Cloud-based development and hosting platform

The architecture prioritizes performance through intelligent caching, supports complex multilingual text processing, and maintains a clean separation of concerns across different processing modules.