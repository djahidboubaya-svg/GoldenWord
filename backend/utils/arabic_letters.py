# ثوابت الحروف العربية
import random

ARABIC_ALPHABET_ORDER = {
    'أ': 1, 'ب': 2, 'ت': 3, 'ث': 4, 'ج': 5, 'ح': 6, 'خ': 7,
    'د': 8, 'ذ': 9, 'ر': 10, 'ز': 11, 'س': 12, 'ش': 13,
    'ص': 14, 'ض': 15, 'ط': 16, 'ظ': 17, 'ع': 18, 'غ': 19,
    'ف': 20, 'ق': 21, 'ك': 22, 'ل': 23, 'م': 24, 'ن': 25,
    'ه': 26, 'و': 27, 'ي': 28
}

ARABIC_LETTER_NAMES = {
    'أ': 'alif', 'ب': 'ba', 'ت': 'ta', 'ث': 'tha',
    'ج': 'jeem', 'ح': 'ha', 'خ': 'kha', 'د': 'dal',
    'ذ': 'dhal', 'ر': 'ra', 'ز': 'zay', 'س': 'seen',
    'ش': 'sheen', 'ص': 'sad', 'ض': 'dad', 'ط': 'ta',
    'ظ': 'dha', 'ع': 'ayn', 'غ': 'ghayn', 'ف': 'fa',
    'ق': 'qaf', 'ك': 'kaf', 'ل': 'lam', 'م': 'meem',
    'ن': 'noon', 'ه': 'ha', 'و': 'waw', 'ي': 'ya'
}


def scramble_word(word):
    letters = list(word)
    random.shuffle(letters)
    return ''.join(letters)


def calculate_word_price(word, language):
    if language == 'ar':
        alphabet_order = ARABIC_ALPHABET_ORDER
    else:
        alphabet_order = {chr(i): i - 96 for i in range(97, 123)}  # a-z

    total = 0
    for idx, char in enumerate(word, start=1):
        letter_pos = alphabet_order.get(char, 0)
        total += letter_pos * idx
    return total