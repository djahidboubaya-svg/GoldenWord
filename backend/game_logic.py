import random
import re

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


def scramble_word(word: str) -> str:
    """خلط حروف الكلمة عشوائياً"""
    if not word:
        return ""
    letters = list(word.replace(" ", ""))
    if len(letters) <= 1:
        return word

    # التأكد من أن الترتيب المخلوط يختلف عن الكلمة الأصلية إن أمكن
    for _ in range(10):
        random.shuffle(letters)
        scrambled = ''.join(letters)
        if scrambled != word:
            return scrambled

    return ''.join(letters)


def calculate_word_price(word: str, language: str = 'ar') -> int:
    """
    حساب سعر الكلمة الرياضي:
    السعر = مجموع (قيمة الحرف الأبجدية × رقم موضع الحرف في الكلمة 1-indexed)
    """
    if not word or not language:
        return 0

    clean_word = normalize_arabic_text(word) if language == 'ar' else word.strip()
    clean_word = clean_word.replace(" ", "")

    total = 0
    if language == 'ar':
        for idx, char in enumerate(clean_word, start=1):
            total += ARABIC_ALPHABET_ORDER.get(char, 0) * idx
    else:
        alphabet = 'abcdefghijklmnopqrstuvwxyz'
        for idx, char in enumerate(clean_word, start=1):
            if char.lower() in alphabet:
                total += (alphabet.index(char.lower()) + 1) * idx

    return total


def get_letter_order(letters: str, language: str = 'ar') -> dict:
    """إرجاع قاموس بقيمة وترتيب كل حرف"""
    if not letters:
        return {}

    if language == 'ar':
        return {letter: ARABIC_ALPHABET_ORDER.get(letter, 0) for letter in letters if letter != ' '}

    alphabet = 'abcdefghijklmnopqrstuvwxyz'
    return {
        letter: alphabet.index(letter.lower()) + 1
        for letter in letters if letter.lower() in alphabet
    }


def get_letter_images(letters: str, language: str = 'ar') -> list:
    """توليد مسارات صور الحروف للواجهة"""
    if not letters:
        return []

    base_url = "/static/letters"
    images = []
    for letter in letters:
        if letter == ' ':
            continue
        if language == 'ar':
            name = ARABIC_LETTER_NAMES.get(letter, letter)
            filename = f"lettre_ar_{name}.png"
        else:
            filename = f"lettre_fr_{letter.lower()}.png"
        images.append(f"{base_url}/{filename}")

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
    calculated_price = calculate_word_price(submitted_word, language)
    is_price_correct = (calculated_price == suggested_price) and (suggested_price > 0)

    # التحقق من أن الكلمة مطابقة أو مقبولة
    clean_submitted = normalize_arabic_text(submitted_word).replace(" ", "")
    clean_target = normalize_arabic_text(target_word).replace(" ", "")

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
