"""
اختبارات منطق اللعبة والحسابات الأبجدية الرياضية
Game Logic & Arabic Pricing Tests
"""

import unittest
from backend.game_logic import (
    ARABIC_ALPHABET_ORDER,
    normalize_arabic_text,
    scramble_word,
    calculate_word_price,
    get_letter_order,
    get_letter_images,
    generate_unique_room_code,
    evaluate_submission
)


class TestGameLogic(unittest.TestCase):

    def test_arabic_alphabet_values(self):
        """التحقق من صحة قيم الحروف الأبجدية المحددة في قواعد اللعبة"""
        self.assertEqual(ARABIC_ALPHABET_ORDER['ا'], 1)
        self.assertEqual(ARABIC_ALPHABET_ORDER['ب'], 2)
        self.assertEqual(ARABIC_ALPHABET_ORDER['ي'], 28)
        self.assertEqual(ARABIC_ALPHABET_ORDER['آ'], 36)
        self.assertEqual(len(ARABIC_ALPHABET_ORDER), 36)

    def test_normalize_arabic_text_removes_diacritics(self):
        """فحص تجريد التشكيل والزوائد الصوتية من الكلمة العربية"""
        # كلمة "ذَهَبٌ" مع الفتحة والضمة
        text_with_tashkeel = "ذَهَبٌ"
        normalized = normalize_arabic_text(text_with_tashkeel)
        self.assertEqual(normalized, "ذهب")

        # كلمة "الكَلِمَةُ الذَّهَبِيَّةُ"
        sentence = "الكَلِمَةُ الذَّهَبِيَّةُ"
        clean = normalize_arabic_text(sentence)
        self.assertEqual(clean, "الكلمة الذهبية")

    def test_calculate_word_price_arabic(self):
        """
        فحص حساب سعر الكلمة العربية:
        سعر الكلمة = مجموع (قيمة الحرف * موضعه 1-indexed)
        مثال كلمة "ذهب":
        ذ = 9  * 1 = 9
        ه = 26 * 2 = 52
        ب = 2  * 3 = 6
        المجموع = 9 + 52 + 6 = 67
        """
        price = calculate_word_price("ذهب", language='ar')
        self.assertEqual(price, 67)

        # فحص مع التشكيل (يجب ألا يتأثر السعر بالتشكيل)
        price_with_tashkeel = calculate_word_price("ذَهَبٌ", language='ar')
        self.assertEqual(price_with_tashkeel, 67)

    def test_calculate_word_price_latin(self):
        """
        فحص حساب سعر الكلمة باللغات اللاتينية (إنجليزية/فرنسية):
        a=1, b=2, c=3...
        مثال: 'abc'
        a = 1 * 1 = 1
        b = 2 * 2 = 4
        c = 3 * 3 = 9
        المجموع = 1 + 4 + 9 = 14
        """
        price = calculate_word_price("abc", language='en')
        self.assertEqual(price, 14)

    def test_scramble_word(self):
        """التحقق من خلط حروف الكلمة مع الحفاظ على نفس الحروف"""
        word = "المعرفة"
        scrambled = scramble_word(word)
        self.assertEqual(len(scrambled), len(word))
        self.assertEqual(sorted(list(scrambled)), sorted(list(word)))

    def test_scramble_single_letter_or_empty(self):
        """فحص خلط حرف واحد أو كلمة فارغة"""
        self.assertEqual(scramble_word(""), "")
        self.assertEqual(scramble_word("أ"), "أ")

    def test_get_letter_order(self):
        """التحقق من استخراج ترتيب الحروف للكلمة"""
        letters = "ذهب"
        order_dict = get_letter_order(letters, language='ar')
        self.assertEqual(order_dict['ذ'], 9)
        self.assertEqual(order_dict['ه'], 26)
        self.assertEqual(order_dict['ب'], 2)

    def test_get_letter_images(self):
        """التحقق من مسارات صور الحروف للواجهة"""
        images = get_letter_images("اب", language='ar')
        self.assertEqual(len(images), 2)
        self.assertIn("/static/letters/lettre_ar_alif.png", images[0])
        self.assertIn("/static/letters/lettre_ar_ba.png", images[1])

    def test_generate_unique_room_code(self):
        """التحقق من توليد كود غرفة فريد ومكون من 4 أرقام على الأقل"""
        existing = {"1111", "2222", "3333"}
        code = generate_unique_room_code(existing)
        self.assertNotIn(code, existing)
        self.assertTrue(code.isdigit())
        self.assertGreaterEqual(len(code), 4)

    def test_evaluate_submission_perfect(self):
        """فحص تقييم الإجابة المثالية: تطابق الكلمة وصحة السعر"""
        result = evaluate_submission(
            submitted_word="ذهب",
            target_word="ذهب",
            suggested_price=67,
            language='ar'
        )
        self.assertTrue(result['is_word_accepted'])
        self.assertTrue(result['is_price_correct'])
        self.assertEqual(result['final_score'], 67)

    def test_evaluate_submission_word_only(self):
        """فحص تقييم الإجابة عند صحة الكلمة وخطأ السعر المقترح -> نصف النقاط"""
        result = evaluate_submission(
            submitted_word="ذهب",
            target_word="ذهب",
            suggested_price=100,  # خاطئ
            language='ar'
        )
        self.assertTrue(result['is_word_accepted'])
        self.assertFalse(result['is_price_correct'])
        self.assertEqual(result['final_score'], 67 // 2)

    def test_evaluate_submission_wrong(self):
        """فحص تقييم الإجابة الخاطئة تماماً -> صفر نقاط"""
        result = evaluate_submission(
            submitted_word="نحاس",
            target_word="ذهب",
            suggested_price=999,
            language='ar'
        )
        self.assertFalse(result['is_word_accepted'])
        self.assertFalse(result['is_price_correct'])
        self.assertEqual(result['final_score'], 0)


if __name__ == '__main__':
    unittest.main()
