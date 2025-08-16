"""
Comprehensive language configuration for the multilingual PDF comparison tool.
Supports 50+ languages with proper OCR, font, and script handling.
"""

# 🌍 COMPREHENSIVE LANGUAGE CONFIG
LANGUAGE_PACKS = {
    # ===== PRIORITY LANGUAGES =====
    "ar": {"ocr": "ara", "font": "NotoArabic", "rtl": True, "flag": "🇸🇦", "name": "Arabic"},
    "hi": {"ocr": "hin", "font": "NotoDevanagari", "rtl": False, "flag": "🇮🇳", "name": "Hindi"},
    
    # ===== MIDDLE EASTERN =====
    "fa": {"ocr": "fas", "font": "NotoNaskhArabic", "rtl": True, "flag": "🇮🇷", "name": "Persian"},
    "he": {"ocr": "heb", "font": "NotoHebrew", "rtl": True, "flag": "🇮🇱", "name": "Hebrew"},
    "ur": {"ocr": "urd", "font": "NotoNastaliq", "rtl": True, "flag": "🇵🇰", "name": "Urdu"},
    
    # ===== SOUTH ASIAN =====
    "bn": {"ocr": "ben", "font": "NotoBengali", "rtl": False, "flag": "🇧🇩", "name": "Bengali"},
    "ta": {"ocr": "tam", "font": "NotoTamil", "rtl": False, "flag": "🇱🇰", "name": "Tamil"},
    "te": {"ocr": "tel", "font": "NotoTelugu", "rtl": False, "flag": "🇮🇳", "name": "Telugu"},
    "mr": {"ocr": "mar", "font": "NotoDevanagari", "rtl": False, "flag": "🇮🇳", "name": "Marathi"},
    "gu": {"ocr": "guj", "font": "NotoGujarati", "rtl": False, "flag": "🇮🇳", "name": "Gujarati"},
    "pa": {"ocr": "pan", "font": "NotoGurmukhi", "rtl": False, "flag": "🇮🇳", "name": "Punjabi"},
    "kn": {"ocr": "kan", "font": "NotoKannada", "rtl": False, "flag": "🇮🇳", "name": "Kannada"},
    "ml": {"ocr": "mal", "font": "NotoMalayalam", "rtl": False, "flag": "🇮🇳", "name": "Malayalam"},
    "or": {"ocr": "ori", "font": "NotoOriya", "rtl": False, "flag": "🇮🇳", "name": "Oriya"},
    "as": {"ocr": "asm", "font": "NotoBengali", "rtl": False, "flag": "🇮🇳", "name": "Assamese"},
    "ne": {"ocr": "nep", "font": "NotoDevanagari", "rtl": False, "flag": "🇳🇵", "name": "Nepali"},
    "si": {"ocr": "sin", "font": "NotoSinhala", "rtl": False, "flag": "🇱🇰", "name": "Sinhala"},
    
    # ===== EAST ASIAN =====
    "zh": {"ocr": "chi_sim+chi_tra", "font": "NotoSansCJK", "rtl": False, "flag": "🇨🇳", "name": "Chinese"},
    "ja": {"ocr": "jpn", "font": "NotoSansCJK", "rtl": False, "flag": "🇯🇵", "name": "Japanese"},
    "ko": {"ocr": "kor", "font": "NotoSansCJK", "rtl": False, "flag": "🇰🇷", "name": "Korean"},
    
    # ===== SOUTHEAST ASIAN =====
    "th": {"ocr": "tha", "font": "NotoThai", "rtl": False, "flag": "🇹🇭", "name": "Thai"},
    "vi": {"ocr": "vie", "font": "NotoSans", "rtl": False, "flag": "🇻🇳", "name": "Vietnamese"},
    "id": {"ocr": "ind", "font": "NotoSans", "rtl": False, "flag": "🇮🇩", "name": "Indonesian"},
    "ms": {"ocr": "msa", "font": "NotoSans", "rtl": False, "flag": "🇲🇾", "name": "Malay"},
    "tl": {"ocr": "fil", "font": "NotoSans", "rtl": False, "flag": "🇵🇭", "name": "Filipino"},
    "my": {"ocr": "mya", "font": "NotoMyanmar", "rtl": False, "flag": "🇲🇲", "name": "Myanmar"},
    "km": {"ocr": "khm", "font": "NotoKhmer", "rtl": False, "flag": "🇰🇭", "name": "Khmer"},
    "lo": {"ocr": "lao", "font": "NotoLao", "rtl": False, "flag": "🇱🇦", "name": "Lao"},
    
    # ===== AFRICAN =====
    "sw": {"ocr": "swa", "font": "NotoSans", "rtl": False, "flag": "🇹🇿", "name": "Swahili"},
    "am": {"ocr": "amh", "font": "NotoEthiopic", "rtl": False, "flag": "🇪🇹", "name": "Amharic"},
    "yo": {"ocr": "yor", "font": "NotoSans", "rtl": False, "flag": "🇳🇬", "name": "Yoruba"},
    "ig": {"ocr": "ibo", "font": "NotoSans", "rtl": False, "flag": "🇳🇬", "name": "Igbo"},
    "ha": {"ocr": "hau", "font": "NotoSans", "rtl": False, "flag": "🇳🇬", "name": "Hausa"},
    "zu": {"ocr": "zul", "font": "NotoSans", "rtl": False, "flag": "🇿🇦", "name": "Zulu"},
    "xh": {"ocr": "xho", "font": "NotoSans", "rtl": False, "flag": "🇿🇦", "name": "Xhosa"},
    "af": {"ocr": "afr", "font": "NotoSans", "rtl": False, "flag": "🇿🇦", "name": "Afrikaans"},
    
    # ===== EUROPEAN =====
    "en": {"ocr": "eng", "font": "NotoSans", "rtl": False, "flag": "🇺🇸", "name": "English"},
    "es": {"ocr": "spa", "font": "NotoSans", "rtl": False, "flag": "🇪🇸", "name": "Spanish"},
    "fr": {"ocr": "fra", "font": "NotoSans", "rtl": False, "flag": "🇫🇷", "name": "French"},
    "de": {"ocr": "deu", "font": "NotoSans", "rtl": False, "flag": "🇩🇪", "name": "German"},
    "it": {"ocr": "ita", "font": "NotoSans", "rtl": False, "flag": "🇮🇹", "name": "Italian"},
    "pt": {"ocr": "por", "font": "NotoSans", "rtl": False, "flag": "🇵🇹", "name": "Portuguese"},
    "ru": {"ocr": "rus", "font": "NotoSans", "rtl": False, "flag": "🇷🇺", "name": "Russian"},
    "pl": {"ocr": "pol", "font": "NotoSans", "rtl": False, "flag": "🇵🇱", "name": "Polish"},
    "nl": {"ocr": "nld", "font": "NotoSans", "rtl": False, "flag": "🇳🇱", "name": "Dutch"},
    "sv": {"ocr": "swe", "font": "NotoSans", "rtl": False, "flag": "🇸🇪", "name": "Swedish"},
    "no": {"ocr": "nor", "font": "NotoSans", "rtl": False, "flag": "🇳🇴", "name": "Norwegian"},
    "da": {"ocr": "dan", "font": "NotoSans", "rtl": False, "flag": "🇩🇰", "name": "Danish"},
    "fi": {"ocr": "fin", "font": "NotoSans", "rtl": False, "flag": "🇫🇮", "name": "Finnish"},
    "cs": {"ocr": "ces", "font": "NotoSans", "rtl": False, "flag": "🇨🇿", "name": "Czech"},
    "sk": {"ocr": "slk", "font": "NotoSans", "rtl": False, "flag": "🇸🇰", "name": "Slovak"},
    "hu": {"ocr": "hun", "font": "NotoSans", "rtl": False, "flag": "🇭🇺", "name": "Hungarian"},
    "ro": {"ocr": "ron", "font": "NotoSans", "rtl": False, "flag": "🇷🇴", "name": "Romanian"},
    "bg": {"ocr": "bul", "font": "NotoSans", "rtl": False, "flag": "🇧🇬", "name": "Bulgarian"},
    "hr": {"ocr": "hrv", "font": "NotoSans", "rtl": False, "flag": "🇭🇷", "name": "Croatian"},
    "sr": {"ocr": "srp", "font": "NotoSans", "rtl": False, "flag": "🇷🇸", "name": "Serbian"},
    "bs": {"ocr": "bos", "font": "NotoSans", "rtl": False, "flag": "🇧🇦", "name": "Bosnian"},
    "mk": {"ocr": "mkd", "font": "NotoSans", "rtl": False, "flag": "🇲🇰", "name": "Macedonian"},
    "sq": {"ocr": "sqi", "font": "NotoSans", "rtl": False, "flag": "🇦🇱", "name": "Albanian"},
    "el": {"ocr": "ell", "font": "NotoGreek", "rtl": False, "flag": "🇬🇷", "name": "Greek"},
    "tr": {"ocr": "tur", "font": "NotoSans", "rtl": False, "flag": "🇹🇷", "name": "Turkish"},
    
    # ===== ADDITIONAL LANGUAGES =====
    "eu": {"ocr": "eus", "font": "NotoSans", "rtl": False, "flag": "🏴", "name": "Basque"},
    "ca": {"ocr": "cat", "font": "NotoSans", "rtl": False, "flag": "🏴", "name": "Catalan"},
    "gl": {"ocr": "glg", "font": "NotoSans", "rtl": False, "flag": "🏴", "name": "Galician"},
    "cy": {"ocr": "cym", "font": "NotoSans", "rtl": False, "flag": "🏴󠁧󠁢󠁷󠁬󠁳󠁿", "name": "Welsh"},
    "ga": {"ocr": "gle", "font": "NotoSans", "rtl": False, "flag": "🇮🇪", "name": "Irish"},
    "mt": {"ocr": "mlt", "font": "NotoSans", "rtl": False, "flag": "🇲🇹", "name": "Maltese"},
}

# Character ranges for fallback detection
SCRIPT_RANGES = {
    'arabic': (0x0600, 0x06FF),
    'devanagari': (0x0900, 0x097F),
    'bengali': (0x0980, 0x09FF),
    'gurmukhi': (0x0A00, 0x0A7F),
    'gujarati': (0x0A80, 0x0AFF),
    'oriya': (0x0B00, 0x0B7F),
    'tamil': (0x0B80, 0x0BFF),
    'telugu': (0x0C00, 0x0C7F),
    'kannada': (0x0C80, 0x0CFF),
    'malayalam': (0x0D00, 0x0D7F),
    'sinhala': (0x0D80, 0x0DFF),
    'thai': (0x0E00, 0x0E7F),
    'lao': (0x0E80, 0x0EFF),
    'tibetan': (0x0F00, 0x0FFF),
    'myanmar': (0x1000, 0x109F),
    'georgian': (0x10A0, 0x10FF),
    'hangul': (0xAC00, 0xD7AF),
    'ethiopic': (0x1200, 0x137F),
    'cherokee': (0x13A0, 0x13FF),
    'unified_canadian': (0x1400, 0x167F),
    'ogham': (0x1680, 0x169F),
    'runic': (0x16A0, 0x16FF),
    'khmer': (0x1780, 0x17FF),
    'mongolian': (0x1800, 0x18AF),
    'latin_extended_additional': (0x1E00, 0x1EFF),
    'greek_extended': (0x1F00, 0x1FFF),
    'general_punctuation': (0x2000, 0x206F),
    'superscripts_subscripts': (0x2070, 0x209F),
    'currency_symbols': (0x20A0, 0x20CF),
    'combining_diacriticals_symbols': (0x20D0, 0x20FF),
    'letterlike_symbols': (0x2100, 0x214F),
    'number_forms': (0x2150, 0x218F),
    'arrows': (0x2190, 0x21FF),
    'mathematical_operators': (0x2200, 0x22FF),
    'miscellaneous_technical': (0x2300, 0x23FF),
    'control_pictures': (0x2400, 0x243F),
    'optical_character_recognition': (0x2440, 0x245F),
    'enclosed_alphanumerics': (0x2460, 0x24FF),
    'box_drawing': (0x2500, 0x257F),
    'block_elements': (0x2580, 0x259F),
    'geometric_shapes': (0x25A0, 0x25FF),
    'miscellaneous_symbols': (0x2600, 0x26FF),
    'dingbats': (0x2700, 0x27BF),
    'miscellaneous_mathematical_symbols_a': (0x27C0, 0x27EF),
    'supplemental_arrows_a': (0x27F0, 0x27FF),
    'braille_patterns': (0x2800, 0x28FF),
    'supplemental_arrows_b': (0x2900, 0x297F),
    'miscellaneous_mathematical_symbols_b': (0x2980, 0x29FF),
    'supplemental_mathematical_operators': (0x2A00, 0x2AFF),
    'miscellaneous_symbols_and_arrows': (0x2B00, 0x2BFF),
    'cjk_radicals_supplement': (0x2E80, 0x2EFF),
    'kangxi_radicals': (0x2F00, 0x2FDF),
    'ideographic_description_characters': (0x2FF0, 0x2FFF),
    'cjk_symbols_and_punctuation': (0x3000, 0x303F),
    'hiragana': (0x3040, 0x309F),
    'katakana': (0x30A0, 0x30FF),
    'bopomofo': (0x3100, 0x312F),
    'hangul_compatibility_jamo': (0x3130, 0x318F),
    'kanbun': (0x3190, 0x319F),
    'bopomofo_extended': (0x31A0, 0x31BF),
    'cjk_strokes': (0x31C0, 0x31EF),
    'katakana_phonetic_extensions': (0x31F0, 0x31FF),
    'enclosed_cjk_letters_and_months': (0x3200, 0x32FF),
    'cjk_compatibility': (0x3300, 0x33FF),
    'cjk_unified_ideographs_extension_a': (0x3400, 0x4DBF),
    'yijing_hexagram_symbols': (0x4DC0, 0x4DFF),
    'cjk_unified_ideographs': (0x4E00, 0x9FFF),
    'yi_syllables': (0xA000, 0xA48F),
    'yi_radicals': (0xA490, 0xA4CF),
    'hangul_syllables': (0xAC00, 0xD7AF),
    'high_surrogates': (0xD800, 0xDB7F),
    'high_private_use_surrogates': (0xDB80, 0xDBFF),
    'low_surrogates': (0xDC00, 0xDFFF),
    'private_use_area': (0xE000, 0xF8FF),
    'cjk_compatibility_ideographs': (0xF900, 0xFAFF),
    'alphabetic_presentation_forms': (0xFB00, 0xFB4F),
    'arabic_presentation_forms_a': (0xFB50, 0xFDFF),
    'variation_selectors': (0xFE00, 0xFE0F),
    'vertical_forms': (0xFE10, 0xFE1F),
    'combining_half_marks': (0xFE20, 0xFE2F),
    'cjk_compatibility_forms': (0xFE30, 0xFE4F),
    'small_form_variants': (0xFE50, 0xFE6F),
    'arabic_presentation_forms_b': (0xFE70, 0xFEFF),
    'halfwidth_and_fullwidth_forms': (0xFF00, 0xFFEF),
    'specials': (0xFFF0, 0xFFFF)
}

def get_supported_languages():
    """Return list of all supported languages with their metadata."""
    return [(code, config["name"], config["flag"]) for code, config in LANGUAGE_PACKS.items()]

def is_rtl_language(lang_code):
    """Check if a language uses right-to-left script."""
    return LANGUAGE_PACKS.get(lang_code, {}).get("rtl", False)

def get_ocr_language(lang_code):
    """Get the Tesseract OCR language code for a given language."""
    return LANGUAGE_PACKS.get(lang_code, {}).get("ocr", "eng")

def get_font_family(lang_code):
    """Get the appropriate font family for a language."""
    return LANGUAGE_PACKS.get(lang_code, {}).get("font", "NotoSans")
