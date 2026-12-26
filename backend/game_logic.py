import random
import re
import unicodedata
from collections import Counter

# ترتيب الحروف الأبجدية العربية وقيمها (مpreserved بالضبط من الكود الأصلي)
ARABIC_ALPHABET_ORDER = {
    'ا': 1, 'ب': 2, 'ت': 3, 'ث': 4, 'ج': 5, 'ح': 6, 'خ': 7, 'د': 8, 'ذ': 9, 'ر': 10,
    'ز': 11, 'س': 12, 'ش': 13, 'ص': 14, 'ض': 15, 'ط': 16, 'ظ': 17, 'ع': 18, 'غ': 19,
    'ف': 20, 'ق': 21, 'ك': 22, 'ل': 23, 'م': 24, 'ن': 25, 'ه': 26, 'و': 27, 'ي': 28,
    'ء': 29, 'ة': 30, 'ى': 31, 'ئ': 32, 'ؤ': 33, 'إ': 34, 'أ': 35, 'آ': 36
}

ARABIC_LETTER_NAMES = {
    'ا': 'alif', 'ب': 'ba', 'ت': 'ta', 'ث': 'tha', 'ج': 'jim', 'ح': 'haa', 'خ': 'kha',
    'د': 'dal', 'ذ': 'dhal', 'ر': 'ra', 'ز': 'zay', 'س': 'sin', 'ش': 'shin', 'ص': 'sad',
    'ض': 'dad', 'ط': 'tah', 'ظ': 'thaa', 'ع': 'ayn', 'غ': 'ghayn', 'ف': 'fa', 'ق': 'qaf',
    'ك': 'kaf', 'ل': 'lam', 'م': 'mim', 'ن': 'nun', 'ه': 'ha', 'و': 'waw', 'ي': 'ya',
    'ء': 'hamza', 'ة': 'ta_marbuta', 'ى': 'alif_maqsura', 'ئ': 'ya_hamza', 'ؤ': 'waw_hamza',
    'إ': 'alif_hamza_below', 'أ': 'alif_hamza_above', 'آ': 'alif_madda'
}

# علامات التشكيل العربية لإزالتها عند فحص الكلمات
ARABIC_DIACRITICS = re.compile(r'[\u064B-\u0652\u0670]')


def normalize_arabic_text(text: str, remove_diacritics: bool = True) -> str:
    """تنظيف النص العربي وإزالة التشكيل والمسافات الزائدة"""
    if not text:
        return ""
    cleaned = text.strip()
    if remove_diacritics:
        cleaned = ARABIC_DIACRITICS.sub('', cleaned)
    return cleaned


def normalize_latin_text(text: str, uppercase: bool = True) -> str:
    """Normalise un mot français/latin (suppression des accents et ligatures œ/æ) pour le moteur de jeu."""
    if not text:
        return ""
    cleaned = text.strip()
    cleaned = (
        cleaned.replace('œ', 'oe').replace('Œ', 'OE')
               .replace('æ', 'ae').replace('Æ', 'AE')
    )
    decomposed = unicodedata.normalize('NFKD', cleaned)
    ascii_letters = ''.join(
        ch for ch in decomposed
        if not unicodedata.combining(ch) and ('a' <= ch.lower() <= 'z')
    )
    return ascii_letters.upper() if uppercase else ascii_letters.lower()


def check_letters_match(submitted_word: str, scrambled_letters: str, language: str = 'ar') -> bool:
    """Vérifie que le mot soumis utilise uniquement les lettres disponibles (insensible à la casse et aux accents en FR/EN)."""
    if not scrambled_letters:
        return True
    lang = (language or 'ar').lower().strip()
    if lang == 'ar':
        sub_clean = normalize_arabic_text(submitted_word).replace(" ", "")
        scr_clean = normalize_arabic_text(scrambled_letters).replace(" ", "")
        if not sub_clean:
            return False
        return all(c in scr_clean for c in sub_clean)
    sub_clean = normalize_latin_text(submitted_word, uppercase=True)
    scr_clean = normalize_latin_text(scrambled_letters, uppercase=True)
    if not sub_clean:
        return False
    sub_counts = Counter(sub_clean)
    scr_counts = Counter(scr_clean)
    return all(sub_counts[ch] <= scr_counts[ch] for ch in sub_counts)


def scramble_word(word: str, language: str = 'ar') -> str:
    """خلط حروف الكلمة عشوائياً"""
    if not word:
        return ""
    lang = (language or 'ar').lower().strip()
    if lang != 'ar':
        normalized = normalize_latin_text(word, uppercase=True)
        letters = list(normalized) if normalized else list(word.replace(" ", "").upper())
    else:
        letters = list(word.replace(" ", ""))
    if len(letters) <= 1:
        return ''.join(letters)

    target_compare = ''.join(letters)
    # التأكد من أن الترتيب المخلوط يختلف عن الكلمة الأصلية إن أمكن
    for _ in range(10):
        random.shuffle(letters)
        scrambled = ''.join(letters)
        if scrambled != target_compare:
            return scrambled

    return ''.join(letters)


def calculate_word_price(word: str, language: str = 'ar') -> int:
    """
    حساب سعر الكلمة الرياضي:
    السعر = مجموع (قيمة الحرف الأبجدية × رقم موضع الحرف في الكلمة 1-indexed)
    """
    if not word or not language:
        return 0

    lang = language.lower().strip()
    total = 0
    if lang == 'ar':
        clean_word = normalize_arabic_text(word).replace(" ", "")
        for idx, char in enumerate(clean_word, start=1):
            total += ARABIC_ALPHABET_ORDER.get(char, 0) * idx
    else:
        clean_word = normalize_latin_text(word, uppercase=False)
        alphabet = 'abcdefghijklmnopqrstuvwxyz'
        for idx, char in enumerate(clean_word, start=1):
            if char in alphabet:
                total += (alphabet.index(char) + 1) * idx

    return total


def get_letter_order(letters: str, language: str = 'ar') -> dict:
    """إرجاع قاموس بقيمة وترتيب كل حرف"""
    if not letters:
        return {}

    lang = (language or 'ar').lower().strip()
    if lang == 'ar':
        return {letter: ARABIC_ALPHABET_ORDER.get(letter, 0) for letter in letters if letter != ' '}

    clean_letters = normalize_latin_text(letters, uppercase=True)
    alphabet = 'abcdefghijklmnopqrstuvwxyz'
    return {
        letter: alphabet.index(letter.lower()) + 1
        for letter in clean_letters if letter.lower() in alphabet
    }


def get_letter_images(letters: str, language: str = 'ar') -> list:
    """توليد مسارات صور الحروف للواجهة"""
    if not letters:
        return []

    lang = (language or 'ar').lower().strip()
    base_url = "/static/letters"
    images = []
    if lang == 'ar':
        for letter in letters:
            if letter == ' ':
                continue
            name = ARABIC_LETTER_NAMES.get(letter, letter)
            filename = f"lettre_ar_{name}.png"
            images.append(f"{base_url}/{filename}")
    else:
        clean_letters = normalize_latin_text(letters, uppercase=False)
        for letter in clean_letters:
            if 'a' <= letter <= 'z':
                images.append(f"{base_url}/lettre_fr_{letter}.png")

    return images


def generate_unique_room_code(existing_codes: set = None) -> str:
    """توليد كود غرفة مكون من 4 إلى 6 خانات سهل الحفظ والقراءة للمتسابقين"""
    for _ in range(100):
        code = str(random.randint(1000, 9999))
        if not existing_codes or code not in existing_codes:
            return code
    return str(random.randint(10000, 99999))


def evaluate_submission(submitted_word: str, target_word: str, suggested_price: int, language: str = 'ar') -> dict:
    """
    تقييم إجابة المتسابق وحساب النقاط:
    - السعر المحسوب
    - صحة الحروف المستخدمة
    - صحة السعر المقترح
    - النتيجة النهائية المستحقة
    """
    lang = (language or 'ar').lower().strip()
    calculated_price = calculate_word_price(submitted_word, lang)
    is_price_correct = (calculated_price == suggested_price) and (suggested_price > 0)

    # التحقق من أن الكلمة مطابقة أو مقبولة
    if lang == 'ar':
        clean_submitted = normalize_arabic_text(submitted_word).replace(" ", "")
        clean_target = normalize_arabic_text(target_word).replace(" ", "")
    else:
        clean_submitted = normalize_latin_text(submitted_word, uppercase=True)
        clean_target = normalize_latin_text(target_word, uppercase=True)

    is_word_accepted = (clean_submitted == clean_target) if target_word else True

    # حساب النتيجة:
    # 1. إذا كانت الكلمة صحيحة والسعر صحيح -> النقاط كاملة = السعر المحسوب
    # 2. إذا كانت الكلمة صحيحة أو السعر صحيح فقط -> نصف النقاط
    final_score = 0
    if is_word_accepted and is_price_correct:
        final_score = calculated_price
    elif is_word_accepted or is_price_correct:
        final_score = calculated_price // 2

    return {
        'submitted_word': submitted_word,
        'calculated_price': calculated_price,
        'suggested_price': suggested_price,
        'is_price_correct': is_price_correct,
        'is_word_accepted': is_word_accepted,
        'final_score': final_score
    }
