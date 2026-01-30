"""
Language Manager - Google Translate
Supports English, Arabic, Urdu
"""

from deep_translator import GoogleTranslator
from langdetect import detect

class LanguageManager:
    def __init__(self):
        self.supported_languages = {
            'en': 'English',
            'ar': 'Arabic',
            'ur': 'Urdu'
        }
    
    def detect_language(self, text):
        """Detect language of text"""
        try:
            return detect(text)
        except:
            return 'en'
    
    def translate_to_english(self, text, source_lang):
        """Translate text to English"""
        if source_lang == 'en' or not text:
            return text
        try:
            translator = GoogleTranslator(source=source_lang, target='en')
            return translator.translate(text)
        except:
            return text
    
    def translate_from_english(self, text, target_lang):
        """Translate text from English to target language"""
        if target_lang == 'en' or not text:
            return text
        try:
            translator = GoogleTranslator(source='en', target=target_lang)
            translated = translator.translate(text)
            return self._convert_numbers(translated, target_lang)
        except:
            return text
    
    def translate(self, text, source, target):
        """Translate text between languages"""
        if source == target or not text:
            return text
        try:
            translator = GoogleTranslator(source=source, target=target)
            translated = translator.translate(text)
            return self._convert_numbers(translated, target)
        except:
            return text
    
    def _convert_numbers(self, text, lang):
        """Convert English numbers to language-specific numerals"""
        if lang == 'ar':
            number_map = {'0': '٠', '1': '١', '2': '٢', '3': '٣', '4': '٤', '5': '٥', '6': '٦', '7': '٧', '8': '٨', '9': '٩'}
        elif lang == 'ur':
            number_map = {'0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴', '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹'}
        else:
            return text
        
        for eng, local in number_map.items():
            text = text.replace(eng, local)
        return text
