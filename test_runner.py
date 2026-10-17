#!/usr/bin/env python3
"""
مشغل الاختبارات الشامل لمشروع الكلمة الذهبية - Golden One
Comprehensive Test Runner
يقوم باكتشاف وتنفيذ كافة الاختبارات لوحدات اللعبة، المنطق الرياضي، ونظام الـ APIs والتوثيق
"""

import sys
import unittest
import time
from pathlib import Path

# إضافة مسار المشروع إلى sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def run_all_tests():
    print("=" * 70)
    print(" 🌟 مسابقة الكلمة الذهبية — مشغل الاختبارات الآلية الشاملة")
    print(" 🌟 Golden One Game Show — Automated Test Suite")
    print("=" * 70)

    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(PROJECT_ROOT / "tests"), pattern="test_*.py")

    start_time = time.time()
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    elapsed = time.time() - start_time

    print("\n" + "=" * 70)
    print(f"📊 ملخص نتائج الاختبارات (Test Summary):")
    print(f"⏱️  الزمن المستغرق: {elapsed:.2f} ثانية")
    print(f"🧪 إجمالي الاختبارات: {result.testsRun}")
    print(f"✅ الاختبارات الناجحة: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"❌ الإخفاقات (Failures): {len(result.failures)}")
    print(f"⚠️ الأخطاء (Errors): {len(result.errors)}")
    print("=" * 70)

    if result.wasSuccessful():
        print("🎉 جميع الاختبارات اجتازت بنجاح كامل! النظام جاهز للبث والاستخدام.")
        return 0
    else:
        print("❌ هناك اختبارات بحاجة إلى المراجعة.")
        return 1


if __name__ == '__main__':
    exit_code = run_all_tests()
    sys.exit(exit_code)
