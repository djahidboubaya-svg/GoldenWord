"""
مكتبة المقولات والحِكَم التربوية الطريفة والذكية ثلاثية اللغات
Golden One — الكلمة الذهبية
متوافقة مع المنهاج الدراسي الجزائري (التعليم المتوسط والابتدائي)
تضم 30 مقولة حصرية: 10 بالعربية، 10 بالفرنسية، و10 بالإنجليزية
"""

QUOTES_DATA = [
    # =========================================================================
    # 1. المقولات والحِكَم باللغة العربية (10 مقولات)
    # =========================================================================
    {
        'text': 'إذا سألك المعلم عن قيمة المجهول (س)، فتذكر أنك أنت المجهول الحقيقي إن لم تدرس جيداً!',
        'language': 'ar',
        'category': 'رياضيات ومنطق',
        'author': 'حكمة مدرسية طريفة',
        'age_group': 'teens',
        'educational_level': 'التعليم المتوسط (1AM - 4AM)',
        'is_active': True
    },
    {
        'text': 'الخلية النباتية تمتلك جداراً خلوياً متيناً يحميها من التغيرات... ليت حقيبتي المدرسية تمتلك الجدار نفسه لحماية دفاتري من التلف!',
        'language': 'ar',
        'category': 'علوم طبيعية',
        'author': 'طرفة علمية',
        'age_group': 'kids',
        'educational_level': 'التعليم الابتدائي والمتوسط',
        'is_active': True
    },
    {
        'text': 'احرص على أن تكون فاعلاً في الحياة دائماً، مرفوع الهامة بالإخلاص والاجتهاد، ولا تقبل أبداً أن تُبنى للمجهول!',
        'language': 'ar',
        'category': 'لغة عربية وبلاغة',
        'author': 'بلاغة نحوية وتربوية',
        'age_group': 'teens',
        'educational_level': 'التعليم المتوسط (1AM - 4AM)',
        'is_active': True
    },
    {
        'text': 'تاريخ الجزائر علّمنا أن القلاع لا تُبنى في يوم واحد، وأن الإرادة تصنع المعجزات؛ وكذلك معدل الفصل الدراسي تماماً!',
        'language': 'ar',
        'category': 'تاريخ وجغرافيا',
        'author': 'حكمة وطنية تربوية',
        'age_group': 'teens',
        'educational_level': 'التعليم الابتدائي والمتوسط',
        'is_active': True
    },
    {
        'text': 'تفاحة نيوتن سقطت فاكتشف الجاذبية، ونحن حين يسقط منا القلم تحت الطاولة نكتشف رياضة الغوص والبحث في القسم!',
        'language': 'ar',
        'category': 'فيزياء وتجارب',
        'author': 'فكاهة علمية هادفة',
        'age_group': 'kids',
        'educational_level': 'التعليم الابتدائي والمتوسط',
        'is_active': True
    },
    {
        'text': 'من قمم جرجرة والأوراس الشامخة إلى رمال الأهقار الذهبية: خريطة بلادك واسعة، فلتتسع مدارك عقلك لحفظ تضاريسها وكنوزها!',
        'language': 'ar',
        'category': 'جغرافيا وطنية',
        'author': 'جغرافيا الجزائر التربوية',
        'age_group': 'teens',
        'educational_level': 'التعليم المتوسط',
        'is_active': True
    },
    {
        'text': 'قراءة نصف السؤال هي نصف الإجابة، وقراءة السؤال كاملاً بتمعن توفر عليك نظرة الحيرة الطويلة أمام ورقة الامتحان!',
        'language': 'ar',
        'category': 'منهجية وتفوق',
        'author': 'نصيحة الأستاذ الموجه',
        'age_group': 'teens',
        'educational_level': 'التعليم الابتدائي والمتوسط',
        'is_active': True
    },
    {
        'text': 'المثلث متساوي الأضلاع يعلّمنا سر التميز: ثلاث زوايا متناغمة وثلاثة أضلاع متكاتفة، وهكذا تكون قوة العمل الجماعي في الفوج!',
        'language': 'ar',
        'category': 'رياضيات وهندسة',
        'author': 'فلسفة هندسية مدرسية',
        'age_group': 'kids',
        'educational_level': 'التعليم الابتدائي والمتوسط',
        'is_active': True
    },
    {
        'text': 'اللسان مغراف العقل؛ كلما ملأت فكرك بالقراءة ومطالعة الكتب النافعة، غرف لسانك أطيب الكلمات وأرقى المعاني!',
        'language': 'ar',
        'category': 'مطالعة وأدب',
        'author': 'أثر أدبي تربوي',
        'age_group': 'teens',
        'educational_level': 'التعليم المتوسط',
        'is_active': True
    },
    {
        'text': 'لا تخجل أبداً من قول: "لا أعلم"، ولكن اخجل من البقاء متفرجاً دون بحث حتى تدق ساعة الحصة القادمة!',
        'language': 'ar',
        'category': 'تفكير نقدي وفضول',
        'author': 'حكمة المعرفة والفضول',
        'age_group': 'teens',
        'educational_level': 'التعليم الابتدائي والمتوسط',
        'is_active': True
    },

    # =========================================================================
    # 2. Citations et Maximes en Français (10 citations)
    # =========================================================================
    {
        'text': 'En géométrie comme dans la cour de récréation : le chemin le plus court entre deux points reste toujours la ligne droite !',
        'language': 'fr',
        'category': 'Mathématiques',
        'author': 'Maxime de classe',
        'age_group': 'kids',
        'educational_level': 'Primaire et CEM (4AP - 2AM)',
        'is_active': True
    },
    {
        'text': 'Ne conjuguez pas votre travail au futur simple : le succès se construit dès aujourd\'hui au présent de l\'indicatif !',
        'language': 'fr',
        'category': 'Langue française',
        'author': 'Astuce grammaticale',
        'age_group': 'teens',
        'educational_level': 'CEM (1AM - 4AM)',
        'is_active': True
    },
    {
        'text': 'Le palmier dattier du Sahara puise l\'eau au fond du sol avec patience : faites comme lui, puisez le savoir au fond de vos livres !',
        'language': 'fr',
        'category': 'Sciences de la nature',
        'author': 'Éveil scientifique algérien',
        'age_group': 'teens',
        'educational_level': 'Primaire et CEM',
        'is_active': True
    },
    {
        'text': 'Un livre sans signet, c\'est comme une boussole sans aiguille : on sait qu\'on voyage, mais on ne sait plus où on s\'est arrêté !',
        'language': 'fr',
        'category': 'Lecture et culture',
        'author': 'Mot d\'esprit littéraire',
        'age_group': 'kids',
        'educational_level': 'Primaire et CEM',
        'is_active': True
    },
    {
        'text': 'Du souffle chaud du Sirocco aux neiges de Chréa : l\'Algérie a tous les climats, mais la salle de classe exige une météo d\'attention !',
        'language': 'fr',
        'category': 'Géographie',
        'author': 'Géographie algérienne',
        'age_group': 'teens',
        'educational_level': 'CEM (1AM - 3AM)',
        'is_active': True
    },
    {
        'text': 'L\'erreur en devoir surveillé n\'est pas une faute définitive, c\'est juste une hypothèse qui attend d\'être corrigée !',
        'language': 'fr',
        'category': 'Esprit critique',
        'author': 'Démarche scientifique',
        'age_group': 'teens',
        'educational_level': 'CEM (1AM - 4AM)',
        'is_active': True
    },
    {
        'text': 'Une virgule oubliée peut changer le sens du monde ; prenez soin de vos virgules comme de vos meilleurs amis !',
        'language': 'fr',
        'category': 'Langue française',
        'author': 'Règle d\'or orthographique',
        'age_group': 'teens',
        'educational_level': 'Primaire et CEM',
        'is_active': True
    },
    {
        'text': 'Le calcul mental est la gymnastique du cerveau : dix minutes par jour et vos neurones feront la course avec la calculatrice !',
        'language': 'fr',
        'category': 'Mathématiques',
        'author': 'Clin d\'œil matheux',
        'age_group': 'kids',
        'educational_level': 'Primaire et CEM',
        'is_active': True
    },
    {
        'text': 'Respecter son enseignant, c\'est comme arroser un arbre fruitier : on finit toujours par en récolter les plus doux fruits.',
        'language': 'fr',
        'category': 'Morale et civisme',
        'author': 'Proverbe éducatif',
        'age_group': 'kids',
        'educational_level': 'Primaire et CEM',
        'is_active': True
    },
    {
        'text': 'Un cartable bien rangé pèse deux fois moins lourd sur le dos et soulage dix fois l\'esprit le matin !',
        'language': 'fr',
        'category': 'Organisation scolaire',
        'author': 'Conseil pratique d\'écolier',
        'age_group': 'kids',
        'educational_level': 'Primaire et 1AM',
        'is_active': True
    },

    # =========================================================================
    # 3. Quotes and Sayings in English (10 quotes)
    # =========================================================================
    {
        'text': 'Be like the number zero: stand beside your team to multiply their value by ten!',
        'language': 'en',
        'category': 'Mathematics',
        'author': 'Clever Math Pun',
        'age_group': 'kids',
        'educational_level': 'Primary & Middle School (5AP - 2AM)',
        'is_active': True
    },
    {
        'text': 'Gravity keeps your feet firmly on the ground, but scientific curiosity lifts your mind to the stars.',
        'language': 'en',
        'category': 'Science & Physics',
        'author': 'Science Spark',
        'age_group': 'teens',
        'educational_level': 'Middle School (1AM - 4AM)',
        'is_active': True
    },
    {
        'text': 'A new English word is a brand new key in your pocket: keep collecting keys to unlock the whole world!',
        'language': 'en',
        'category': 'English Language',
        'author': 'Language Coach',
        'age_group': 'teens',
        'educational_level': 'Middle School (1AM - 4AM)',
        'is_active': True
    },
    {
        'text': 'Water takes the shape of whatever cup it enters: be adaptable, be patient, and keep flowing toward knowledge.',
        'language': 'en',
        'category': 'Natural Sciences',
        'author': 'Nature Wisdom',
        'age_group': 'teens',
        'educational_level': 'Middle School & Primary',
        'is_active': True
    },
    {
        'text': 'History is not just dates on a calendar; it is the story of brave people who dared to learn, build, and stand tall.',
        'language': 'en',
        'category': 'History',
        'author': 'Inspiring History',
        'age_group': 'teens',
        'educational_level': 'Middle School (2AM - 4AM)',
        'is_active': True
    },
    {
        'text': 'Plant a tree for the Earth and read a page for your mind: both will grow tall and give wonderful shade!',
        'language': 'en',
        'category': 'Ecology & Civics',
        'author': 'Green Classroom',
        'age_group': 'kids',
        'educational_level': 'Primary & Middle School',
        'is_active': True
    },
    {
        'text': 'Computers can calculate millions of numbers in a second, but only a human student can wonder "Why?" and "What if?"',
        'language': 'en',
        'category': 'Logic & Tech',
        'author': 'Critical Thinking',
        'age_group': 'teens',
        'educational_level': 'Middle School (1AM - 4AM)',
        'is_active': True
    },
    {
        'text': 'Reading ten pages a day is the daily vitamin for your imagination: no prescription needed, just an open book!',
        'language': 'en',
        'category': 'Daily Habits',
        'author': 'Bookworm Wisdom',
        'age_group': 'kids',
        'educational_level': 'Primary & Middle School',
        'is_active': True
    },
    {
        'text': 'Lighting another student\'s candle does not diminish your own flame; it only makes the classroom brighter!',
        'language': 'en',
        'category': 'Ethics & Teamwork',
        'author': 'The Golden Rule',
        'age_group': 'kids',
        'educational_level': 'Primary & Middle School',
        'is_active': True
    },
    {
        'text': 'Never be afraid to ask good questions: the word "Question" begins with a quest for the truth!',
        'language': 'en',
        'category': 'Mindset & Inquiry',
        'author': 'Learning Quest',
        'age_group': 'teens',
        'educational_level': 'Middle School & Primary',
        'is_active': True
    }
]


def seed_quotes(db, quote_model):
    """
    حقن وتحديث المقولات الثلاثين التربوية بطريقة متزامنة وآمنة.
    تتأكد الدالة من عدم تكرار المقولة وتحدث البيانات الوصفية إذا كانت موجودة.
    """
    added_count = 0
    updated_count = 0

    try:
        from sqlalchemy import text
        for item in QUOTES_DATA:
            try:
                existing = quote_model.query.filter_by(text=item['text']).first()
                if not existing:
                    new_q = quote_model(
                        text=item['text'],
                        language=item['language'],
                        category=item['category'],
                        author=item['author'],
                        age_group=item['age_group'],
                        educational_level=item['educational_level'],
                        is_active=item.get('is_active', True),
                        likes_count=0,
                        views_count=0
                    )
                    db.session.add(new_q)
                    db.session.commit()
                    added_count += 1
                else:
                    changed = False
                    if hasattr(existing, 'category') and existing.category != item['category']:
                        existing.category = item['category']
                        changed = True
                    if hasattr(existing, 'author') and existing.author != item['author']:
                        existing.author = item['author']
                        changed = True
                    if hasattr(existing, 'educational_level') and existing.educational_level != item['educational_level']:
                        existing.educational_level = item['educational_level']
                        changed = True
                    if hasattr(existing, 'age_group') and existing.age_group != item['age_group']:
                        existing.age_group = item['age_group']
                        changed = True
                    if changed:
                        db.session.commit()
                        updated_count += 1
            except Exception as single_err:
                db.session.rollback()
                # محاولة الإدخال المباشر عبر SQL في حال تعثر ORM
                try:
                    with db.engine.begin() as conn:
                        cursor = conn.execute(
                            text("""INSERT OR IGNORE INTO quote (text, language, category, author, age_group, educational_level, is_active, likes_count, views_count)
                                    VALUES (:text, :lang, :cat, :author, :age, :edu, 1, 0, 0)"""),
                            {
                                "text": item['text'],
                                "lang": item['language'],
                                "cat": item['category'],
                                "author": item['author'],
                                "age": item['age_group'],
                                "edu": item['educational_level']
                            }
                        )
                        if cursor.rowcount > 0:
                            added_count += 1
                except Exception as sql_err:
                    print(f"⚠️ [خطأ في مقولة فردية] {sql_err}")

        print(f"📚 [بنك المقولات] نجاح المزامنة: أضيفت {added_count} مقولة جديدة، وحُدثت {updated_count} مقولة قائمة.")
    except Exception as e:
        db.session.rollback()
        print(f"⚠️ [خطأ عام في مزامنة المقولات] {e}")
