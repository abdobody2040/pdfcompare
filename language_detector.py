"""
Language detection module with FastText and fallback character range detection.
Supports automatic detection of 50+ languages including RTL and Indic scripts.
"""

import os
import unicodedata
from typing import Optional, Dict, Tuple, List
from language_config import LANGUAGE_PACKS, SCRIPT_RANGES

class LanguageDetector:
    def __init__(self):
        self.fasttext_model = None
        self._load_fasttext_model()
    
    def _load_fasttext_model(self):
        """Load FastText language identification model."""
        try:
            import fasttext
            # Try to download the model if it doesn't exist
            model_path = 'lid.176.ftz'
            if not os.path.exists(model_path):
                import urllib.request
                print("Downloading FastText language detection model...")
                urllib.request.urlretrieve(
                    'https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.ftz',
                    model_path
                )
            self.fasttext_model = fasttext.load_model(model_path)
            print("FastText model loaded successfully")
        except Exception as e:
            print(f"FastText model loading failed: {e}")
            self.fasttext_model = None
    
    def detect_language(self, text: str) -> Tuple[str, float]:
        """
        Detect language of the given text.
        Returns (language_code, confidence_score).
        """
        if not text or not text.strip():
            return "en", 0.0
        
        # Clean text for detection
        cleaned_text = self._clean_text_for_detection(text)
        
        # Try FastText first
        if self.fasttext_model:
            try:
                prediction = self.fasttext_model.predict(cleaned_text, k=1)
                lang_code = prediction[0][0].replace('__label__', '')
                confidence = prediction[1][0]
                
                # Map FastText codes to our language codes if needed
                mapped_code = self._map_fasttext_code(lang_code)
                if mapped_code in LANGUAGE_PACKS:
                    return mapped_code, confidence
            except Exception as e:
                print(f"FastText detection failed: {e}")
                # Continue to fallback method
        
        # Fallback to character range detection
        return self._detect_by_character_range(cleaned_text)
    
    def _clean_text_for_detection(self, text: str) -> str:
        """Clean text for better language detection."""
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Remove common punctuation that doesn't help with detection
        punctuation_to_remove = '.,!?;:()[]{}"\'-'
        for punct in punctuation_to_remove:
            text = text.replace(punct, ' ')
        
        # Keep only first 1000 characters for efficiency
        return text[:1000].strip()
    
    def _map_fasttext_code(self, fasttext_code: str) -> str:
        """Map FastText language codes to our language codes."""
        # Common mappings
        fasttext_mapping = {
            'zh': 'zh',  # Chinese
            'ja': 'ja',  # Japanese
            'ko': 'ko',  # Korean
            'ar': 'ar',  # Arabic
            'hi': 'hi',  # Hindi
            'bn': 'bn',  # Bengali
            'ta': 'ta',  # Tamil
            'te': 'te',  # Telugu
            'mr': 'mr',  # Marathi
            'gu': 'gu',  # Gujarati
            'pa': 'pa',  # Punjabi
            'kn': 'kn',  # Kannada
            'ml': 'ml',  # Malayalam
            'or': 'or',  # Oriya
            'as': 'as',  # Assamese
            'ne': 'ne',  # Nepali
            'si': 'si',  # Sinhala
            'th': 'th',  # Thai
            'vi': 'vi',  # Vietnamese
            'id': 'id',  # Indonesian
            'ms': 'ms',  # Malay
            'tl': 'tl',  # Filipino
            'my': 'my',  # Myanmar
            'km': 'km',  # Khmer
            'lo': 'lo',  # Lao
            'sw': 'sw',  # Swahili
            'am': 'am',  # Amharic
            'yo': 'yo',  # Yoruba
            'ig': 'ig',  # Igbo
            'ha': 'ha',  # Hausa
            'zu': 'zu',  # Zulu
            'xh': 'xh',  # Xhosa
            'af': 'af',  # Afrikaans
            'en': 'en',  # English
            'es': 'es',  # Spanish
            'fr': 'fr',  # French
            'de': 'de',  # German
            'it': 'it',  # Italian
            'pt': 'pt',  # Portuguese
            'ru': 'ru',  # Russian
            'pl': 'pl',  # Polish
            'nl': 'nl',  # Dutch
            'sv': 'sv',  # Swedish
            'no': 'no',  # Norwegian
            'da': 'da',  # Danish
            'fi': 'fi',  # Finnish
            'cs': 'cs',  # Czech
            'sk': 'sk',  # Slovak
            'hu': 'hu',  # Hungarian
            'ro': 'ro',  # Romanian
            'bg': 'bg',  # Bulgarian
            'hr': 'hr',  # Croatian
            'sr': 'sr',  # Serbian
            'bs': 'bs',  # Bosnian
            'mk': 'mk',  # Macedonian
            'sq': 'sq',  # Albanian
            'el': 'el',  # Greek
            'tr': 'tr',  # Turkish
            'fa': 'fa',  # Persian
            'he': 'he',  # Hebrew
            'ur': 'ur',  # Urdu
        }
        
        return fasttext_mapping.get(fasttext_code, fasttext_code)
    
    def _detect_by_character_range(self, text: str) -> Tuple[str, float]:
        """
        Detect language by analyzing Unicode character ranges.
        Returns (language_code, confidence_score).
        """
        if not text:
            return "en", 0.0
        
        # Count characters in different script ranges
        script_counts = {}
        total_chars = 0
        
        for char in text:
            if char.isalpha():
                total_chars += 1
                char_code = ord(char)
                
                # Check which script this character belongs to
                for script_name, (start, end) in SCRIPT_RANGES.items():
                    if start <= char_code <= end:
                        script_counts[script_name] = script_counts.get(script_name, 0) + 1
                        break
        
        if total_chars == 0:
            return "en", 0.0
        
        # Find the dominant script
        if script_counts:
            dominant_script = max(script_counts, key=script_counts.get)
            confidence = script_counts[dominant_script] / total_chars
            
            # Map script to language
            script_to_language = {
                'arabic': 'ar',
                'devanagari': 'hi',
                'bengali': 'bn',
                'gurmukhi': 'pa',
                'gujarati': 'gu',
                'oriya': 'or',
                'tamil': 'ta',
                'telugu': 'te',
                'kannada': 'kn',
                'malayalam': 'ml',
                'sinhala': 'si',
                'thai': 'th',
                'lao': 'lo',
                'myanmar': 'my',
                'khmer': 'km',
                'hangul': 'ko',
                'hiragana': 'ja',
                'katakana': 'ja',
                'cjk_unified_ideographs': 'zh',
                'ethiopic': 'am',
            }
            
            detected_lang = script_to_language.get(dominant_script, 'en')
            return detected_lang, confidence
        
        # If no specific script detected, default to English
        return "en", 0.3
    
    def get_text_direction(self, text: str) -> str:
        """
        Determine text direction (LTR or RTL) based on content.
        """
        if not text:
            return "ltr"
        
        rtl_chars = 0
        ltr_chars = 0
        
        for char in text:
            direction = unicodedata.bidirectional(char)
            if direction in ['R', 'AL']:  # Right-to-left or Arabic Letter
                rtl_chars += 1
            elif direction == 'L':  # Left-to-right
                ltr_chars += 1
        
        if rtl_chars > ltr_chars:
            return "rtl"
        else:
            return "ltr"
    
    def detect_multiple_languages(self, text: str, min_confidence: float = 0.3) -> List[Tuple[str, float]]:
        """
        Detect multiple languages in text and return them with confidence scores.
        Enhanced to better handle mixed-language documents like Arabic+English.
        """
        if not text or not text.strip():
            return [('en', 0.0)]
        
        # Split text into sentences/paragraphs and also analyze by character blocks
        sentences = self._split_text(text)
        
        # Also split by script changes for better mixed-language detection
        script_blocks = self._split_by_script_changes(text)
        
        language_counts = {}
        total_blocks = len(sentences) + len(script_blocks)
        
        # Analyze sentences
        for sentence in sentences:
            if sentence.strip() and len(sentence.strip()) > 10:  # Only analyze substantial text
                lang, confidence = self.detect_language(sentence)
                if confidence > min_confidence:
                    language_counts[lang] = language_counts.get(lang, 0) + 1
        
        # Analyze script-based blocks
        for block in script_blocks:
            if block.strip() and len(block.strip()) > 5:
                lang, confidence = self.detect_language(block)
                if confidence > min_confidence:
                    language_counts[lang] = language_counts.get(lang, 0) + 0.5  # Weight script blocks less
        
        # Convert counts to percentages and sort by frequency
        result = []
        for lang, count in language_counts.items():
            percentage = count / total_blocks if total_blocks > 0 else 0
            result.append((lang, percentage))
        
        # Sort by percentage (descending)
        result.sort(key=lambda x: x[1], reverse=True)
        
        # Filter out very low confidence results and ensure we have at least one language
        filtered_result = [(lang, conf) for lang, conf in result if conf > 0.05]
        
        if not filtered_result:
            # Fallback to single language detection
            primary_lang, primary_conf = self.detect_language(text)
            return [(primary_lang, primary_conf)]
        
        return filtered_result
    
    def _split_text(self, text: str) -> List[str]:
        """Split text into sentences for multi-language detection."""
        import re
        
        # Split on sentence endings, but preserve them
        sentences = re.split(r'([.!?]\s+)', text)
        
        # Recombine sentences with their endings
        result = []
        for i in range(0, len(sentences) - 1, 2):
            sentence = sentences[i]
            if i + 1 < len(sentences):
                sentence += sentences[i + 1]
            if sentence.strip():
                result.append(sentence.strip())
        
        return result if result else [text]
    
    def _split_by_script_changes(self, text: str) -> List[str]:
        """
        Split text when script changes (e.g., Latin to Arabic, Arabic to Latin).
        This helps detect mixed-language documents better.
        """
        if not text:
            return []
        
        blocks = []
        current_block = ""
        current_script = None
        
        for char in text:
            if char.isalpha():
                char_script = self._get_character_script(char)
                
                if current_script is None:
                    current_script = char_script
                    current_block += char
                elif current_script == char_script:
                    current_block += char
                else:
                    # Script changed, save current block and start new one
                    if current_block.strip():
                        blocks.append(current_block.strip())
                    current_block = char
                    current_script = char_script
            else:
                current_block += char
        
        # Add the last block
        if current_block.strip():
            blocks.append(current_block.strip())
        
        return blocks
    
    def _get_character_script(self, char: str) -> str:
        """
        Determine the script of a character.
        """
        char_code = ord(char)
        
        # Check major script ranges
        for script_name, (start, end) in SCRIPT_RANGES.items():
            if start <= char_code <= end:
                return script_name
        
        # Default to latin for unidentified scripts
        return 'latin'

    def get_mixed_language_ocr_config(self, languages: List[str]) -> str:
        """
        Get OCR configuration for mixed-language documents.
        """
        if not languages:
            return "eng"
        
        # Combine OCR language codes
        ocr_codes = []
        for lang in languages:
            ocr_code = get_ocr_language(lang)
            if ocr_code not in ocr_codes:
                ocr_codes.append(ocr_code)
        
        return "+".join(ocr_codes)

# Global instance
language_detector = LanguageDetector()
