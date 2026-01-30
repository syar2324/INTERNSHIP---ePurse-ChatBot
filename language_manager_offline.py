"""
Offline Language Manager with deep-translator (with caching)
Handles translation, UI text, and digit conversion for EN/AR/UR
"""

from deep_translator import GoogleTranslator

class LanguageManagerOffline:
    def __init__(self):
        self.current_lang = "en"
        self.cache = {}  # Translation cache
        
        # UI text dictionary - all static strings
        self.ui_texts = {
            "en": {
                "registration": "📝 Registration",
                "bills": "💳 Bills",
                "listen": "🔊 Listen to this",
                "tickets": "🎫 My Tickets",
                "placeholder": "Ask me anything about ePurse…",
                "welcome_title": "Welcome to ePurse Banking Assistant",
                "welcome_msg": "I'm your 24/7 offline banking assistant. I can help you with transactions, bills, account management, and more!",
                "features": "✨ What I Can Help With",
                "quick_actions": "⚡ Quick Actions",
                "language": "🌍 Language",
                "send_money": "💸 Send Money",
                "receive_money": "💰 Receive Money",
                "bill_payment": "💳 Bill Payment",
                "transaction_history": "📊 Transaction History",
                "security": "🔐 Security & PIN",
                "mobile_recharge": "📱 Mobile Recharge",
                "complaints": "🎫 Complaints",
                "send": "Send",
                "clear": "Clear History",
                "type_message": "Type your message here...",
                "voice_input": "🎤 Voice Input",
                "processing": "Processing...",
                "error": "Error occurred",
            },
            "ar": {
                "registration": "📝 التسجيل",
                "bills": "💳 الفواتير",
                "listen": "🔊 استمع لهذا",
                "tickets": "🎫 تذاكري",
                "placeholder": "اسألني أي شيء عن ePurse…",
                "welcome_title": "مرحباً بك في مساعد ePurse المصرفي",
                "welcome_msg": "أنا مساعدك المصرفي على مدار الساعة. يمكنني مساعدتك في المعاملات والفواتير وإدارة الحساب والمزيد!",
                "features": "✨ كيف يمكنني المساعدة",
                "quick_actions": "⚡ إجراءات سريعة",
                "language": "🌍 اللغة",
                "send_money": "💸 إرسال الأموال",
                "receive_money": "💰 استلام الأموال",
                "bill_payment": "💳 دفع الفواتير",
                "transaction_history": "📊 سجل المعاملات",
                "security": "🔐 الأمان ورقم التعريف",
                "mobile_recharge": "📱 شحن الجوال",
                "complaints": "🎫 الشكاوى",
                "send": "إرسال",
                "clear": "مسح السجل",
                "type_message": "اكتب رسالتك هنا...",
                "voice_input": "🎤 إدخال صوتي",
                "processing": "جاري المعالجة...",
                "error": "حدث خطأ",
            },
            "ur": {
                "registration": "📝 رجسٹریشن",
                "bills": "💳 بل",
                "listen": "🔊 اسے سنیں",
                "tickets": "🎫 میری ٹکٹیں",
                "placeholder": "ePurse کے بارے میں کچھ بھی پوچھیں…",
                "welcome_title": "ePurse بینکنگ اسسٹنٹ میں خوش آمدید",
                "welcome_msg": "میں آپ کا 24/7 آف لائن بینکنگ اسسٹنٹ ہوں۔ میں لین دین، بل، اکاؤنٹ مینجمنٹ اور مزید میں مدد کر سکتا ہوں!",
                "features": "✨ میں کیسے مدد کر سکتا ہوں",
                "quick_actions": "⚡ فوری کارروائیاں",
                "language": "🌍 زبان",
                "send_money": "💸 رقم بھیجیں",
                "receive_money": "💰 رقم وصول کریں",
                "bill_payment": "💳 بل ادائیگی",
                "transaction_history": "📊 لین دین کی تاریخ",
                "security": "🔐 سیکیورٹی اور پن",
                "mobile_recharge": "📱 موبائل ریچارج",
                "complaints": "🎫 شکایات",
                "send": "بھیجیں",
                "clear": "تاریخ صاف کریں",
                "type_message": "یہاں اپنا پیغام ٹائپ کریں...",
                "voice_input": "🎤 آواز ان پٹ",
                "processing": "پروسیسنگ...",
                "error": "خرابی واقع ہوئی",
            }
        }
        
        # Digit conversion maps
        self.arabic_digits = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
        self.urdu_digits = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
    
    def set_language(self, lang_code):
        """Set current language (en/ar/ur)"""
        if lang_code in ["en", "ar", "ur"]:
            self.current_lang = lang_code
    
    def ui_text(self, key):
        """Get UI text in current language"""
        return self.ui_texts.get(self.current_lang, {}).get(key, key)
    
    def translate(self, text, target_lang=None):
        """Translate text to target language (or current language)"""
        if not text or not text.strip():
            return text
        
        target = target_lang or self.current_lang
        
        # No translation needed
        if target == "en":
            return text
        
        # Check cache
        cache_key = f"{text}_{target}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            translated = GoogleTranslator(source='en', target=target).translate(text)
            self.cache[cache_key] = translated
            return self.convert_digits(translated, target)
        except:
            return text
    
    def translate_from_user(self, text, source_lang=None):
        """Translate user input to English for bot processing"""
        source = source_lang or self.current_lang
        
        if source == "en":
            return text
        
        # Check cache
        cache_key = f"{text}_{source}_en"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            translated = GoogleTranslator(source=source, target='en').translate(text)
            self.cache[cache_key] = translated
            return translated
        except:
            return text
    
    def convert_digits(self, text, lang=None):
        """Convert Western digits to Arabic-Indic or Urdu digits"""
        lang = lang or self.current_lang
        
        if lang == "ar":
            return text.translate(self.arabic_digits)
        elif lang == "ur":
            return text.translate(self.urdu_digits)
        return text
    
    def format_response(self, text):
        """Format bot response with digit conversion"""
        return self.convert_digits(text, self.current_lang)


# Singleton instance
_language_manager = None

def get_language_manager():
    """Get or create language manager instance"""
    global _language_manager
    if _language_manager is None:
        _language_manager = LanguageManagerOffline()
    return _language_manager
