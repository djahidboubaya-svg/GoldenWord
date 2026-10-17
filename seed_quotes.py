import sqlite3
from datetime import datetime
from pathlib import Path


def create_database_structure(db_path):
    """إنشاء هيكل قاعدة البيانات إذا لم يكن موجوداً"""
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    # إنشاء جدول quotes إذا لم يكن موجوداً
    c.execute('''CREATE TABLE IF NOT EXISTS quote (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                author TEXT,
                age_group TEXT,
                category TEXT CHECK(category IN ('child', 'adult')),
                language TEXT CHECK(language IN ('ar', 'en', 'fr')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
              )''')

    conn.commit()
    conn.close()


def seed_quotes():
    # تحديد مسار قاعدة البيانات
    db_path = Path('backend/instance/game.db')
    conn = None

    # إنشاء مجلد instance إذا لم يكن موجوداً
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # البيانات الكاملة (10 مقولات لكل فئة في كل لغة)
    quote_data = [
        # مقولات الأطفال - العربية (10)
        {'text': 'الصدق منجاة', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},
        {'text': 'العلم في الصغر كالنقش على الحجر', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},
        {'text': 'من جد وجد ومن زرع حصد', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},
        {'text': 'الكتاب خير جليس', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},
        {'text': 'الوقت كالسيف إن لم تقطعه قطعك', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},
        {'text': 'اليد الواحدة لا تصفق', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},
        {'text': 'العدل أساس الملك', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},
        {'text': 'لا تؤجل عمل اليوم إلى الغد', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},
        {'text': 'الرفق ما خاب من استعان به', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},
        {'text': 'خير الكلام ما قل ودل', 'author': 'مثل عربي', 'category': 'child', 'language': 'ar'},

        # مقولات البالغين - العربية (10)
        {'text': 'إنما الأمم الأخلاق ما بقيت، فإن هم ذهبت أخلاقهم ذهبوا', 'author': 'أحمد شوقي', 'category': 'adult',
         'language': 'ar'},
        {'text': 'من يقرأ يمتلك العالم', 'author': 'نجيب محفوظ', 'category': 'adult', 'language': 'ar'},
        {'text': 'ليس هناك وصف للقائد أعظم من أنه يساعد رجاله على التدريب على القوة والفاعلية والتأثير',
         'author': 'ابن خلدون', 'category': 'adult', 'language': 'ar'},
        {'text': 'إذا أردت أن تحكم العالم، فاحكم نفسك أولاً', 'author': 'مثل عربي', 'category': 'adult',
         'language': 'ar'},
        {'text': 'النجاح هو الانتقال من فشل إلى فشل دون فقدان الحماس', 'author': 'ونستون تشرشل', 'category': 'adult',
         'language': 'ar'},
        {'text': 'الحياة رحلة، إما أن تجعلها رحلة ممتعة أو رحلة مملة، الخيار لك', 'author': 'مثل عربي',
         'category': 'adult', 'language': 'ar'},
        {'text': 'لا تيأس من الحياة، فاليأس هو بداية النهاية', 'author': 'جبران خليل جبران', 'category': 'adult',
         'language': 'ar'},
        {'text': 'التعليم هو أقوى سلاح يمكنك استخدامه لتغيير العالم', 'author': 'نيلسون مانديلا', 'category': 'adult',
         'language': 'ar'},
        {'text': 'الخوف من الموت هو الخوف من الحياة نفسها', 'author': 'مثل عربي', 'category': 'adult',
         'language': 'ar'},
        {'text': 'الحكمة ضالة المؤمن، أنى وجدها فهو أحق الناس بها', 'author': 'حديث نبوي', 'category': 'adult',
         'language': 'ar'},

        # Children quotes - English (10)
        {'text': 'Be yourself; everyone else is already taken.', 'author': 'Oscar Wilde', 'category': 'child',
         'language': 'en'},
        {'text': 'You are braver than you believe, stronger than you seem, and smarter than you think.',
         'author': 'A.A. Milne', 'category': 'child', 'language': 'en'},
        {'text': 'The more that you read, the more things you will know.', 'author': 'Dr. Seuss', 'category': 'child',
         'language': 'en'},
        {'text': 'No act of kindness, no matter how small, is ever wasted.', 'author': 'Aesop', 'category': 'child',
         'language': 'en'},
        {'text': "It's not what happens to you, but how you react to it that matters.", 'author': 'Epictetus',
         'category': 'child', 'language': 'en'},
        {'text': 'Today is your day! Your mountain is waiting. So get on your way!', 'author': 'Dr. Seuss',
         'category': 'child', 'language': 'en'},
        {'text': 'Why fit in when you were born to stand out?', 'author': 'Dr. Seuss', 'category': 'child',
         'language': 'en'},
        {'text': 'Never let the fear of striking out keep you from playing the game.', 'author': 'Babe Ruth',
         'category': 'child', 'language': 'en'},
        {'text': 'The only way to have a friend is to be one.', 'author': 'Ralph Waldo Emerson', 'category': 'child',
         'language': 'en'},
        {'text': "You're off to great places! Today is your day!", 'author': 'Dr. Seuss', 'category': 'child',
         'language': 'en'},

        # Adult quotes - English (10)
        {'text': 'The only way to do great work is to love what you do.', 'author': 'Steve Jobs', 'category': 'adult',
         'language': 'en'},
        {'text': 'In the middle of difficulty lies opportunity.', 'author': 'Albert Einstein', 'category': 'adult',
         'language': 'en'},
        {'text': 'Success is not final, failure is not fatal: It is the courage to continue that counts.',
         'author': 'Winston Churchill', 'category': 'adult', 'language': 'en'},
        {'text': 'The future belongs to those who believe in the beauty of their dreams.',
         'author': 'Eleanor Roosevelt', 'category': 'adult', 'language': 'en'},
        {'text': "Life is what happens when you're busy making other plans.", 'author': 'John Lennon',
         'category': 'adult', 'language': 'en'},
        {'text': 'Do not watch the clock. Do what it does. Keep going.', 'author': 'Sam Levenson', 'category': 'adult',
         'language': 'en'},
        {'text': 'The only limit to our realization of tomorrow is our doubts of today.',
         'author': 'Franklin D. Roosevelt', 'category': 'adult', 'language': 'en'},
        {'text': 'It does not matter how slowly you go as long as you do not stop.', 'author': 'Confucius',
         'category': 'adult', 'language': 'en'},
        {'text': 'The best way to predict the future is to invent it.', 'author': 'Alan Kay', 'category': 'adult',
         'language': 'en'},
        {'text': 'Life is 10% what happens to you and 90% how you react to it.', 'author': 'Charles R. Swindoll',
         'category': 'adult', 'language': 'en'},

        # مقولات الأطفال - الفرنسية (10)
        {'text': 'La vérité est comme le soleil, elle fait tout voir.', 'author': 'Proverbe français',
         'category': 'child', 'language': 'fr'},
        {'text': 'Petit à petit, l\'oiseau fait son nid.', 'author': 'Proverbe français', 'category': 'child',
         'language': 'fr'},
        {'text': 'Qui vole un œuf vole un bœuf.', 'author': 'Proverbe français', 'category': 'child', 'language': 'fr'},
        {'text': 'Avec de la patience, on arrive à tout.', 'author': 'Proverbe français', 'category': 'child',
         'language': 'fr'},
        {'text': 'La politesse ouvre toutes les portes.', 'author': 'Proverbe français', 'category': 'child',
         'language': 'fr'},
        {'text': 'Mieux vaut prévenir que guérir.', 'author': 'Proverbe français', 'category': 'child',
         'language': 'fr'},
        {'text': 'Rien ne sert de courir, il faut partir à point.', 'author': 'Jean de la Fontaine',
         'category': 'child', 'language': 'fr'},
        {'text': 'Qui vivra verra.', 'author': 'Proverbe français', 'category': 'child', 'language': 'fr'},
        {'text': 'L\'union fait la force.', 'author': 'Proverbe français', 'category': 'child', 'language': 'fr'},
        {'text': 'Chaque jour suffit sa peine.', 'author': 'Proverbe français', 'category': 'child', 'language': 'fr'},

        # مقولات البالغين - الفرنسية (10)
        {'text': 'La vie est un sommeil, l\'amour en est le rêve.', 'author': 'Alfred de Musset', 'category': 'adult',
         'language': 'fr'},
        {'text': 'Chacun voit midi à sa porte.', 'author': 'Proverbe français', 'category': 'adult', 'language': 'fr'},
        {'text': 'L\'espoir fait vivre.', 'author': 'Proverbe français', 'category': 'adult', 'language': 'fr'},
        {'text': 'La liberté consiste à pouvoir faire tout ce qui ne nuit pas à autrui.',
         'author': 'Déclaration des droits de l\'homme', 'category': 'adult', 'language': 'fr'},
        {'text': 'Le travail éloigne de nous trois grands maux : l\'ennui, le vice et le besoin.', 'author': 'Voltaire',
         'category': 'adult', 'language': 'fr'},
        {'text': 'On ne voit bien qu\'avec le cœur. L\'essentiel est invisible pour les yeux.',
         'author': 'Antoine de Saint-Exupéry', 'category': 'adult', 'language': 'fr'},
        {'text': 'Il faut cultiver notre jardin.', 'author': 'Voltaire', 'category': 'adult', 'language': 'fr'},
        {'text': 'La simplicité est la sophistication suprême.', 'author': 'Léonard de Vinci', 'category': 'adult',
         'language': 'fr'},
        {'text': 'Le doute est le commencement de la sagesse.', 'author': 'Aristote', 'category': 'adult',
         'language': 'fr'},
        {'text': 'La vraie générosité envers l\'avenir consiste à tout donner au présent.', 'author': 'Albert Camus',
         'category': 'adult', 'language': 'fr'},
    ]

    try:
        # 1. إنشاء هيكل قاعدة البيانات
        create_database_structure(db_path)

        # 2. الاتصال بقاعدة البيانات
        conn = sqlite3.connect(db_path)
        c = conn.cursor()

        # 3. تفريغ الجدول أولاً (اختياري)
        c.execute("DELETE FROM quote")

        # 4. إدراج البيانات
        for quote in quote_data:
            c.execute('''INSERT INTO quote (text, author, category, language, created_at)
                         VALUES (?, ?, ?, ?, ?)''',
                      (quote['text'], quote['author'], quote['category'], quote['language'], datetime.now()))

        conn.commit()
        print(f"تمت إضافة {len(quote_data)} مقولة بنجاح (10 للأطفال و10 للبالغين في كل لغة: عربي/إنجليزي/فرنسي)")

    except sqlite3.Error as e:
        print(f"حدث خطأ في قاعدة البيانات: {str(e)}")
    except Exception as e:
        print(f"حدث خطأ عام: {str(e)}")
    finally:
        if conn:
            conn.close()


if __name__ == '__main__':
    seed_quotes()