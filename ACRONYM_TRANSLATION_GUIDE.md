# Acronym Translation Feature

## Overview
The chatbot now automatically translates banking and technical acronyms when translating to Arabic or Urdu.

## Supported Acronyms

### Banking & Finance
| Acronym | Arabic Translation | Urdu Translation |
|---------|-------------------|------------------|
| KYC | اعرف عميلك | اپنے گاہک کو جانیں |
| OTP | كلمة المرور لمرة واحدة | ایک بار کا پاس ورڈ |
| PIN | الرقم السري | خفیہ نمبر |
| ATM | الصراف الآلي | اے ٹی ایم |
| POS | نقطة البيع | فروخت کا مقام |
| CVV | رمز التحقق من البطاقة | سی وی وی کوڈ |
| IBAN | رقم الحساب المصرفي الدولي | بین الاقوامی بینک اکاؤنٹ نمبر |
| SWIFT | سويفت | سوفٹ |
| PAN | رقم حساب دائم | مستقل اکاؤنٹ نمبر |
| SAR | ريال سعودي | سعودی ریال |
| VAT | ضريبة القيمة المضافة | ویلیو ایڈڈ ٹیکس |

### Security & Authentication
| Acronym | Arabic Translation | Urdu Translation |
|---------|-------------------|------------------|
| MFA | المصادقة متعددة العوامل | کثیر عنصر کی تصدیق |
| 2FA | المصادقة الثنائية | دو عنصری تصدیق |
| SMS | رسالة نصية | ٹیکسٹ میسج |
| QR | رمز الاستجابة السريعة | کیو آر کوڈ |
| NFC | الاتصال قريب المدى | قریبی رابطہ |
| API | واجهة برمجة التطبيقات | اے پی آئی |

### Identity & Documents
| Acronym | Arabic Translation | Urdu Translation |
|---------|-------------------|------------------|
| ID | الهوية | شناختی کارڈ |
| NID | بطاقة الهوية الوطنية | قومی شناختی کارڈ |
| eNID | الهوية الرقمية | ڈیجیٹل شناختی کارڈ |
| DOB | تاريخ الميلاد | تاریخ پیدائش |
| POA | إثبات العنوان | پتے کا ثبوت |
| POI | إثبات الهوية | شناخت کا ثبوت |

### Compliance & Regulations
| Acronym | Arabic Translation | Urdu Translation |
|---------|-------------------|------------------|
| PEP | شخص مكشوف سياسياً | سیاسی طور پر بے نقاب شخص |
| AML | مكافحة غسل الأموال | منی لانڈرنگ کے خلاف |
| KYB | اعرف عملك | اپنے کاروبار کو جانیں |

### Technical & General
| Acronym | Arabic Translation | Urdu Translation |
|---------|-------------------|------------------|
| FAQ | الأسئلة الشائعة | عام سوالات |
| URL | رابط الموقع | ویب لنک |
| PDF | ملف بي دي إف | پی ڈی ایف فائل |
| APP | التطبيق | ایپ |
| GPS | نظام تحديد المواقع | جی پی ایس |
| ETA | الوقت المتوقع للوصول | متوقع وقت |

## How It Works

### 1. Pre-Processing
Before translation, the system identifies and replaces acronyms with their full translations:

```python
# Example
Original: "Please complete your KYC verification"
After acronym replacement: "Please complete your اعرف عميلك verification"
After full translation: "يرجى إكمال عملية التحقق من اعرف عميلك"
```

### 2. Word Boundary Matching
The system uses regex word boundaries to ensure only complete acronyms are replaced:

```python
# ✅ Correct: "KYC" → "اعرف عميلك"
# ❌ Won't replace: "KYCA" or "AKYC" (not exact match)
```

### 3. Case-Sensitive Matching
Acronyms are matched case-sensitively to avoid false positives:

```python
# ✅ "KYC" → Translated
# ❌ "kyc" → Not translated (lowercase)
```

## Usage Examples

### Example 1: KYC Verification
```
English: "Please complete your KYC verification and upload your NID"
Arabic: "يرجى إكمال عملية التحقق من اعرف عميلك وتحميل بطاقة الهوية الوطنية"
Urdu: "براہ کرم اپنے گاہک کو جانیں کی تصدیق مکمل کریں اور قومی شناختی کارڈ اپ لوڈ کریں"
```

### Example 2: OTP Entry
```
English: "Enter the OTP sent to your mobile"
Arabic: "أدخل كلمة المرور لمرة واحدة المرسلة إلى هاتفك المحمول"
Urdu: "اپنے موبائل پر بھیجے گئے ایک بار کا پاس ورڈ درج کریں"
```

### Example 3: Security Setup
```
English: "Set a 4-digit PIN and enable MFA for better security"
Arabic: "قم بتعيين الرقم السري المكون من 4 أرقام وتمكين المصادقة متعددة العوامل لتحسين الأمان"
Urdu: "4 ہندسوں کا خفیہ نمبر سیٹ کریں اور بہتر سیکیورٹی کے لیے کثیر عنصر کی تصدیق فعال کریں"
```

## Testing

Run the test script to verify acronym translation:

```bash
python test_acronym_translation.py
```

## Adding New Acronyms

To add new acronyms, edit `translator.py`:

```python
self.acronym_translations = {
    'ar': {
        'NEW_ACRONYM': 'Arabic Translation',
        # ... more acronyms
    },
    'ur': {
        'NEW_ACRONYM': 'Urdu Translation',
        # ... more acronyms
    }
}
```

## Benefits

1. ✅ **Better User Experience**: Users see familiar terms in their language
2. ✅ **Improved Clarity**: Technical terms are properly explained
3. ✅ **Regulatory Compliance**: Banking terms are accurately translated
4. ✅ **Consistent Terminology**: Same acronym always translates the same way
5. ✅ **Offline Support**: Works without internet connection

## Technical Implementation

### File: `translator.py`

```python
def _replace_acronyms(self, text, dest):
    """Replace acronyms with their translations"""
    if dest not in self.acronym_translations:
        return text
    
    acronyms = self.acronym_translations[dest]
    result = text
    
    import re
    for acronym, translation in acronyms.items():
        pattern = r'\b' + re.escape(acronym) + r'\b'
        result = re.sub(pattern, translation, result)
    
    return result
```

### Integration Flow

```
User Message (English with acronyms)
    ↓
Acronym Replacement
    ↓
Offline Translation (if available)
    ↓
Online Translation (if needed)
    ↓
Number Conversion (Arabic/Urdu numerals)
    ↓
Final Translated Message
```

## Limitations

1. Only translates uppercase acronyms (e.g., "KYC" not "kyc")
2. Requires exact word boundary match
3. Currently supports Arabic and Urdu only
4. New acronyms must be manually added

## Future Enhancements

- [ ] Add more banking acronyms
- [ ] Support lowercase acronyms
- [ ] Add context-aware translations
- [ ] Support more languages
- [ ] Auto-detect and suggest new acronyms

---

**Last Updated**: 2024
**Version**: 1.0
**Status**: ✅ Production Ready
