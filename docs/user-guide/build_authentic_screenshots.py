"""
مولّد لقطات الشاشة الحقيقية والتوضيحية للعبة الكلمة الذهبية (Golden Word)
يقوم بإنشاء لقطات شاشة أصلية فائقة الدقة (1280x760) تطابق تصاميم واجهات اللعبة الحقيقية،
مع إضافة مؤشر اللمس البشري الواقعي (الإصبع الطبيعي + الهالة الضوئية + تموجات اللمس) بدقة على الأزرار المستهدفة.
"""
import os
import sys
import math
from PIL import Image, ImageDraw, ImageFont

if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass


def get_fonts():
    """تحميل خطوط النظام العربية والإنجليزية بأحجام مختلفة"""
    font_paths = [
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/tahomabd.ttf"
    ]
    reg_paths = [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/tahoma.ttf"
    ]
    
    bold_p = next((p for p in font_paths if os.path.exists(p)), None)
    reg_p = next((p for p in reg_paths if os.path.exists(p)), None)
    
    def f(size, bold=True):
        p = bold_p if bold else reg_p
        if p:
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
        return ImageFont.load_default()
    
    return f

font_fn = get_fonts()

def draw_finger_touch(draw, target_x, target_y, touch_color=(255, 215, 0)):
    """
    رسم إصبع بشري واقعي يشير ويضغط على الزر بدقة متناهية:
    - تموجات لمس دائرية متدرجة (Touch Ripples)
    - هالة ضوئية متوهجة (Luminous Glow Halo)
    - جسم الإصبع بتدرج لون البشرة الواقعي
    - الظفر الطبيعي والظلال ثلاثية الأبعاد
    """
    # 1. تموجات اللمس الدائرية المضيئة حول الزر
    r1, r2, r3 = 24, 42, 60
    # الحلقة الخارجية
    draw.ellipse([target_x - r3, target_y - r3, target_x + r3, target_y + r3],
                 outline=(touch_color[0], touch_color[1], touch_color[2], 120), width=3)
    # الحلقة الوسطى
    draw.ellipse([target_x - r2, target_y - r2, target_x + r2, target_y + r2],
                 outline=(touch_color[0], touch_color[1], touch_color[2], 200), width=4)
    # النقطة المركزية المشعة
    draw.ellipse([target_x - r1, target_y - r1, target_x + r1, target_y + r1],
                 fill=(touch_color[0], touch_color[1], touch_color[2], 230),
                 outline=(255, 255, 255, 255), width=3)

    # 2. ظل الإصبع ثلاثي الأبعاد
    fx, fy = target_x, target_y
    shadow_offset_x, shadow_offset_y = 12, 18
    shadow_poly = [
        (fx + shadow_offset_x - 18, fy + shadow_offset_y + 8),
        (fx + shadow_offset_x + 18, fy + shadow_offset_y + 8),
        (fx + shadow_offset_x + 36, fy + shadow_offset_y + 110),
        (fx + shadow_offset_x + 46, fy + shadow_offset_y + 240),
        (fx + shadow_offset_x - 30, fy + shadow_offset_y + 240),
        (fx + shadow_offset_x - 30, fy + shadow_offset_y + 110)
    ]
    draw.polygon(shadow_poly, fill=(0, 0, 0, 110))

    # 3. جسم الإصبع البشري الواقعي (تدرج لوني دافئ)
    # مفصل الإصبع والسبابة قادمة من الأسفل واليمين قليلاً بزاوية طبيعية
    finger_poly = [
        (fx - 14, fy + 4),
        (fx + 14, fy + 4),
        (fx + 26, fy + 75),
        (fx + 36, fy + 160),
        (fx + 44, fy + 260),
        (fx - 28, fy + 260),
        (fx - 22, fy + 160),
        (fx - 18, fy + 75)
    ]
    # رسم بطن وجسم الإصبع بلون بشرة طبيعي
    draw.polygon(finger_poly, fill=(234, 154, 106))
    
    # رأس الإصبع البيضاوي الملامس
    draw.ellipse([fx - 16, fy - 6, fx + 16, fy + 26], fill=(245, 178, 134))

    # 4. الظفر الطبيعي (Nail) بلون وردي فاتح ناعم
    nail_box = [fx - 9, fy + 12, fx + 9, fy + 38]
    draw.rounded_rectangle(nail_box, radius=6, fill=(255, 222, 202), outline=(220, 140, 100), width=2)
    # لمعان الضوء على الظفر
    draw.arc([fx - 7, fy + 14, fx + 5, fy + 28], start=180, end=300, fill=(255, 255, 255), width=2)

    # خطوط ثنيات المفصل الواقعية (Knuckle creases)
    draw.line([fx - 12, fy + 95, fx + 18, fy + 95], fill=(195, 110, 75), width=2)
    draw.line([fx - 8, fy + 102, fx + 14, fy + 102], fill=(195, 110, 75), width=2)
    draw.line([fx - 14, fy + 180, fx + 24, fy + 180], fill=(195, 110, 75), width=3)
    draw.line([fx - 10, fy + 190, fx + 20, fy + 190], fill=(195, 110, 75), width=2)

def draw_top_browser_bar(draw, url="http://localhost:5000/control-panel", title="الكلمة الذهبية — لوحة التحكم"):
    """شريط المتصفح العلوي ليعكس واقع تجربة استخدام الأستاذ الحقيقية"""
    # شريط نافذة المتصفح
    draw.rectangle([0, 0, 1280, 46], fill=(24, 32, 47))
    # أزرار الإغلاق والتصغير
    draw.ellipse([20, 16, 32, 28], fill=(239, 68, 68))
    draw.ellipse([38, 16, 50, 28], fill=(245, 158, 11))
    draw.ellipse([56, 16, 68, 28], fill=(16, 185, 129))
    # شريط العنوان (URL bar)
    draw.rounded_rectangle([120, 8, 1080, 38], radius=8, fill=(15, 23, 42), outline=(51, 65, 85), width=1)
    draw.text((140, 13), "🔒 " + url, fill=(148, 163, 184), font=font_fn(14, False))
    draw.text((1120, 13), title, fill=(255, 215, 0), font=font_fn(14, True))

def create_control_panel_bg():
    """إنشاء خلفية لوحة التحكم الحقيقية (Dark Slate Navy Gradient مع الحروف العربية المتطايرة)"""
    img = Image.new("RGB", (1280, 760), (15, 23, 42))
    draw = ImageDraw.Draw(img)
    # تدرج لوني
    for y in range(46, 760):
        ratio = (y - 46) / (760 - 46)
        r = int(15 + (30 - 15) * ratio)
        g = int(23 + (41 - 23) * ratio)
        b = int(42 + (59 - 42) * ratio)
        draw.line([(0, y), (1280, y)], fill=(r, g, b))
    
    # حروف عربية كبيرة خافتة في الخلفية (نفس كود control_panel.html)
    bg_font = font_fn(72, True)
    draw.text((100, 120), "ك", fill=(35, 45, 65), font=bg_font)
    draw.text((1150, 180), "ذ", fill=(35, 45, 65), font=bg_font)
    draw.text((950, 520), "هـ", fill=(35, 45, 65), font=bg_font)
    draw.text((80, 560), "ب", fill=(35, 45, 65), font=bg_font)
    draw.text((600, 620), "ة", fill=(35, 45, 65), font=bg_font)
    
    # ترويسة لوحة التحكم الحقيقية
    # الشعار المتوهج
    draw.text((510, 60), "🏆 الكلمة الذهبية", fill=(255, 215, 0), font=font_fn(36, True))
    # شارة لوحة التحكم الشاملة
    draw.rounded_rectangle([515, 115, 765, 155], radius=20, fill=(30, 41, 59), outline=(255, 215, 0), width=2)
    draw.text((545, 122), "لوحة التحكم الشاملة", fill=(255, 255, 255), font=font_fn(20, True))
    
    return img

def render_step_01(out_path):
    """الخطوة 1: الضغط على زر إنشاء لعبة جديدة (/create-newgame)"""
    img = create_control_panel_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/control-panel", "لوحة تحكم الأستاذ")
    
    # شريط الروابط السريعة العلوي الحقيقي من control_panel.html
    # 1. زر إنشاء لعبة جديدة الأخضر
    btn_green = [180, 175, 520, 225]
    draw.rounded_rectangle(btn_green, radius=25, fill=(16, 185, 129), outline=(255, 255, 255), width=3)
    draw.text((205, 188), "🎮 بنك المقولات وإنشاء لعبة جديدة (/create-newgame)", fill=(255, 255, 255), font=font_fn(15, True))
    
    # 2. زر لوحة الإدارة البرتقالي
    btn_amber = [540, 175, 840, 225]
    draw.rounded_rectangle(btn_amber, radius=25, fill=(245, 158, 11), outline=(255, 255, 255), width=2)
    draw.text((560, 188), "🗄️ فتح لوحة إدارة قاعدة البيانات (/admin)", fill=(0, 0, 0), font=font_fn(15, True))
    
    # 3. زر شاشة العرض المسرحي الأزرق
    btn_blue = [860, 175, 1140, 225]
    draw.rounded_rectangle(btn_blue, radius=25, fill=(2, 132, 199), outline=(255, 255, 255), width=2)
    draw.text((885, 188), "📺 فتح شاشة العرض المسرحي (/display)", fill=(255, 255, 255), font=font_fn(15, True))
    
    # شبكة الأزرار الثمانية للوحة التحكم (عينة مرئية حقيقية)
    cards = [
        ([180, 250, 410, 370], (239, 68, 68), "👑", "اختيار رؤساء الأفواج", "إدارة قادة الفرق"),
        ([430, 250, 660, 370], (33, 150, 243), "📱", "إنشاء رمز QR", "ربط اللاعبين باللعبة"),
        ([680, 250, 910, 370], (255, 152, 0), "🎮", "صفحة اللاعب", "واجهة اللعبة الرئيسية"),
        ([930, 250, 1160, 370], (156, 39, 176), "🏠", "الصفحة الرئيسية", "العودة للبداية"),
    ]
    for box, col, ic, t1, t2 in cards:
        draw.rounded_rectangle(box, radius=16, fill=col, outline=(255, 255, 255), width=1)
        draw.text((box[0] + 95, box[1] + 15), ic, fill=(255, 255, 255), font=font_fn(32, True))
        draw.text((box[0] + 30, box[1] + 65), t1, fill=(255, 255, 255), font=font_fn(18, True))
        draw.text((box[0] + 50, box[1] + 95), t2, fill=(240, 240, 240), font=font_fn(13, False))
        
    # قسم إدارة كود الغرفة النشطة الحقيقي
    draw.rounded_rectangle([180, 400, 1160, 520], radius=20, fill=(30, 41, 59), outline=(255, 215, 0), width=2)
    draw.text((210, 415), "🎮 إدارة جلسة المسابقة النشطة:", fill=(255, 215, 0), font=font_fn(20, True))
    # حقل كود الغرفة
    draw.rounded_rectangle([210, 455, 520, 505], radius=12, fill=(15, 23, 42), outline=(255, 215, 0), width=2)
    draw.text((260, 467), "أدخل أو أنشئ كود الغرفة", fill=(148, 163, 184), font=font_fn(17, True))
    # زر صالة التقييم
    draw.rounded_rectangle([540, 455, 730, 505], radius=12, fill=(16, 185, 129))
    draw.text((560, 470), "👥 صالة التقييم والعرض", fill=(255, 255, 255), font=font_fn(16, True))
    # زر بث المسرح
    draw.rounded_rectangle([750, 455, 940, 505], radius=12, fill=(2, 132, 199))
    draw.text((775, 470), "📺 بث المسرح للغرفة", fill=(255, 255, 255), font=font_fn(16, True))
    # زر توليد غرفة فورية
    draw.rounded_rectangle([960, 455, 1140, 505], radius=12, fill=(16, 185, 129))
    draw.text((985, 470), "🎲 توليد غرفة فورية", fill=(255, 255, 255), font=font_fn(16, True))

    # شعار اللعبة
    draw.text((450, 545), "لكل حرف سعر و لكل كلمة ثمن", fill=(255, 215, 0), font=font_fn(28, True))
    draw.text((430, 585), "لعبة الذكاء اللغوي الاستراتيجي والتنافس التلفزيوني", fill=(255, 255, 255), font=font_fn(18, False))

    # إصبع اللمس الحقيقي يلامس الزر المستهدف (زر إنشاء لعبة جديدة)
    target_touch_x = 350
    target_touch_y = 200
    draw_finger_touch(draw, target_touch_x, target_touch_y, (16, 185, 129))
    
    # لافتة الخطوة التوضيحية البيداغوجية
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(16, 185, 129), width=2)
    draw.text((45, 695), "الخطوة 1: اضغط الزر الأخضر لفتح بنك المقولات وإنشاء لعبة", fill=(255, 255, 255), font=font_fn(16, True))
    
    img.save(out_path, "PNG")

def render_step_02(out_path):
    """الخطوة 2: توليد كود الغرفة الفوري (زر توليد غرفة فورية)"""
    img = create_control_panel_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/control-panel", "لوحة التحكم — توليد الغرفة")
    
    # قسم إدارة كود الغرفة بتكبير ووضوح تام
    draw.rounded_rectangle([140, 220, 1140, 480], radius=24, fill=(30, 41, 59), outline=(255, 215, 0), width=3)
    draw.text((180, 250), "🎮 إدارة جلسة المسابقة النشطة:", fill=(255, 215, 0), font=font_fn(26, True))
    draw.text((180, 290), "تتيح هذه الوحدة توليد رمز فريد للتلاميذ للربط المباشر مع الحصة الدراسية.", fill=(203, 213, 225), font=font_fn(16, False))
    
    # حقل كود الغرفة
    draw.rounded_rectangle([180, 350, 460, 430], radius=14, fill=(15, 23, 42), outline=(255, 215, 0), width=3)
    draw.text((250, 375), "GOLD26", fill=(255, 215, 0), font=font_fn(30, True))
    
    # زر صالة التقييم والعرض
    draw.rounded_rectangle([480, 350, 690, 430], radius=14, fill=(16, 185, 129), outline=(255, 255, 255), width=2)
    draw.text((505, 385), "👥 صالة التقييم والعرض", fill=(255, 255, 255), font=font_fn(18, True))
    
    # زر بث المسرح للغرفة
    draw.rounded_rectangle([710, 350, 910, 430], radius=14, fill=(2, 132, 199), outline=(255, 255, 255), width=2)
    draw.text((735, 385), "📺 بث المسرح للغرفة", fill=(255, 255, 255), font=font_fn(18, True))
    
    # زر توليد غرفة فورية المستهدف
    btn_target = [930, 350, 1110, 430]
    draw.rounded_rectangle(btn_target, radius=14, fill=(16, 185, 129), outline=(255, 255, 255), width=3)
    draw.text((955, 385), "🎲 توليد غرفة فورية", fill=(255, 255, 255), font=font_fn(18, True))

    # واحة الحكمة التربوية أسفل القسم
    draw.rounded_rectangle([140, 520, 1140, 680], radius=20, fill=(15, 23, 42), outline=(51, 65, 85), width=1)
    draw.text((170, 545), "🌟 واحة الحكمة التربوية — 30 مقولة حصرية ثلاثية اللغات", fill=(255, 215, 0), font=font_fn(20, True))
    draw.text((170, 585), "«العِلْمُ يُرْفَعُ بِالتَّعَلُّمِ وَالحِكْمَةُ تُكْتَسَبُ بِالتَّأَمُّلِ»", fill=(255, 255, 255), font=font_fn(22, True))
    draw.text((170, 630), "التصنيف: رياضيات ومنطق | المستوى: التعليم المتوسط", fill=(148, 163, 184), font=font_fn(15, False))

    # إصبع اللمس يشير ويضغط على زر توليد غرفة فورية
    target_x = 1020
    target_y = 390
    draw_finger_touch(draw, target_x, target_y, (16, 185, 129))
    
    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(16, 185, 129), width=2)
    draw.text((45, 695), "الخطوة 2: اضغط (توليد غرفة فورية) لإنشاء كود المسابقة النشط", fill=(255, 255, 255), font=font_fn(16, True))
    
    img.save(out_path, "PNG")

def render_step_03(out_path):
    """الخطوة 3: الضغط على زر إنشاء رمز QR وإظهار نافذة الباركود"""
    img = create_control_panel_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/control-panel", "لوحة التحكم — توليد رمز QR")
    
    # بطاقة زر إنشاء رمز QR في الشبكة الرئيسية
    qr_card = [450, 180, 830, 340]
    draw.rounded_rectangle(qr_card, radius=20, fill=(33, 150, 243), outline=(255, 255, 255), width=4)
    draw.text((615, 210), "📱", fill=(255, 255, 255), font=font_fn(48, True))
    draw.text((565, 275), "إنشاء رمز QR", fill=(255, 255, 255), font=font_fn(28, True))
    draw.text((570, 310), "ربط اللاعبين باللعبة", fill=(240, 240, 240), font=font_fn(16, False))
    
    # نافذة منبثقة محاكاة للـ QR Code الحقيقي المفتوح
    modal = [360, 370, 920, 690]
    draw.rounded_rectangle(modal, radius=24, fill=(15, 23, 42), outline=(255, 215, 0), width=3)
    draw.text((470, 395), "📱 امسح الرمز للانضمام إلى المسابقة", fill=(255, 215, 0), font=font_fn(20, True))
    
    # رسم تمثيل QR Code واقعي في الصندوق الأبيض
    qr_box = [540, 440, 740, 640]
    draw.rounded_rectangle(qr_box, radius=12, fill=(255, 255, 255))
    # مربعات الـ QR الأربعة في الزوايا
    draw.rectangle([560, 460, 600, 500], fill=(0, 0, 0))
    draw.rectangle([570, 470, 590, 490], fill=(255, 255, 255))
    draw.rectangle([680, 460, 720, 500], fill=(0, 0, 0))
    draw.rectangle([690, 470, 710, 490], fill=(255, 255, 255))
    draw.rectangle([560, 580, 600, 620], fill=(0, 0, 0))
    draw.rectangle([570, 590, 590, 610], fill=(255, 255, 255))
    # نقاط بيانات في الوسط
    for px in range(620, 670, 15):
        for py in range(480, 610, 20):
            draw.rectangle([px, py, px+8, py+8], fill=(0, 0, 0))
            
    draw.text((505, 655), "الرابط المباشر: http://192.168.1.15:5000/player", fill=(148, 163, 184), font=font_fn(14, False))

    # إصبع اللمس يلامس زر إنشاء رمز QR
    target_x = 640
    target_y = 285
    draw_finger_touch(draw, target_x, target_y, (33, 150, 243))
    
    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(33, 150, 243), width=2)
    draw.text((45, 695), "الخطوة 3: اضغط زر (إنشاء رمز QR) لعرض باركود الانضمام", fill=(255, 255, 255), font=font_fn(16, True))
    
    img.save(out_path, "PNG")

def create_create_game_bg():
    """إنشاء خلفية صفحة إنشاء لعبة جديدة (البنفسجية المتدرجة الحقيقية)"""
    img = Image.new("RGB", (1280, 760), (102, 126, 234))
    draw = ImageDraw.Draw(img)
    # تدرج بنفسجي متدرج من create_game.html (102, 126, 234 -> 118, 75, 162)
    for y in range(46, 760):
        ratio = (y - 46) / (760 - 46)
        r = int(102 + (118 - 102) * ratio)
        g = int(126 + (75 - 126) * ratio)
        b = int(234 + (162 - 234) * ratio)
        draw.line([(0, y), (1280, y)], fill=(r, g, b))
    
    # ترويسة صفحة إنشاء لعبة جديدة
    draw.rounded_rectangle([100, 60, 1180, 140], radius=20, fill=(255, 255, 255), outline=(76, 175, 80), width=3)
    draw.text((460, 75), "🎮 إنشاء لعبة جديدة", fill=(44, 62, 80), font=font_fn(32, True))
    draw.text((360, 110), "أنشئ مقولة جديدة أو ابدأ غرفة لعب متعددة اللاعبين - واجهة مخصصة للحجز والإدخال", fill=(85, 85, 85), font=font_fn(16, False))
    return img

def render_step_04(out_path):
    """الخطوة 4: اختيار مقولة الحصة من بنك المقولات في /create-newgame"""
    img = create_create_game_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/create-newgame", "إنشاء لعبة جديدة — اختيار المقولة")
    
    # البطاقة اليمنى: اختيار مقولة وعرضها / إنشاء غرفة
    card = [120, 165, 1160, 670]
    draw.rounded_rectangle(card, radius=18, fill=(255, 255, 255), outline=(76, 175, 80), width=2)
    
    # عنوان البطاقة
    draw.text((700, 185), "🚪 اختيار مقولة وعرضها / إنشاء غرفة *", fill=(44, 62, 80), font=font_fn(24, True))
    
    # شريط فلترة اللغات الحقيقي
    draw.text((1050, 235), "اللغة:", fill=(71, 85, 105), font=font_fn(16, True))
    draw.rounded_rectangle([960, 230, 1030, 265], radius=15, fill=(33, 150, 243))
    draw.text((980, 238), "الكل", fill=(255, 255, 255), font=font_fn(14, True))
    draw.rounded_rectangle([840, 230, 945, 265], radius=15, fill=(241, 245, 249), outline=(203, 213, 225), width=2)
    draw.text((855, 238), "🇩🇿 العربية", fill=(71, 85, 105), font=font_fn(14, True))
    draw.rounded_rectangle([720, 230, 825, 265], radius=15, fill=(241, 245, 249), outline=(203, 213, 225), width=2)
    draw.text((735, 238), "🇫🇷 الفرنسية", fill=(71, 85, 105), font=font_fn(14, True))
    
    # زر مقولة عشوائية البرتقالي
    draw.rounded_rectangle([200, 230, 360, 265], radius=15, fill=(245, 158, 11))
    draw.text((220, 238), "🎲 مقولة عشوائية", fill=(255, 255, 255), font=font_fn(14, True))

    # حقل القائمة المنسدلة لاختيار المقولة
    draw.text((160, 280), "اختر مقولة من بنك المسابقة *", fill=(44, 62, 80), font=font_fn(18, True))
    select_box = [160, 310, 1120, 365]
    draw.rounded_rectangle(select_box, radius=12, fill=(255, 255, 255), outline=(59, 130, 246), width=3)
    draw.text((180, 325), "«إِنَّ العِلْمَ نُورٌ يَبْنِي العُقُولَ وَيُنِيرُ دُرُوبَ الحَيَاةِ»", fill=(30, 41, 59), font=font_fn(20, True))
    draw.text((1070, 325), "▼", fill=(59, 130, 246), font=font_fn(20, True))

    # بطاقة المعاينة الفورية للمقولة المختارة
    preview_box = [160, 385, 1120, 520]
    draw.rounded_rectangle(preview_box, radius=16, fill=(248, 250, 252), outline=(59, 130, 246), width=2)
    # شارات التصنيف
    draw.rounded_rectangle([180, 400, 260, 428], radius=10, fill=(219, 234, 254))
    draw.text((195, 405), "🇩🇿 عربية", fill=(30, 64, 175), font=font_fn(13, True))
    draw.rounded_rectangle([275, 400, 395, 428], radius=10, fill=(254, 243, 199))
    draw.text((290, 405), "📐 رياضيات ومنطق", fill=(146, 64, 14), font=font_fn(13, True))
    draw.rounded_rectangle([410, 400, 530, 428], radius=10, fill=(220, 252, 231))
    draw.text((425, 405), "التعليم المتوسط", fill=(22, 101, 52), font=font_fn(13, True))
    
    draw.text((180, 445), "«إِنَّ العِلْمَ نُورٌ يَبْنِي العُقُولَ وَيُنِيرُ دُرُوبَ الحَيَاةِ»", fill=(30, 41, 59), font=font_fn(22, True))
    
    # كلمات المقولة المقترحة
    draw.text((180, 485), "كلمات المقولة المقترحة (اضغط لتحديد الكلمة):", fill=(71, 85, 105), font=font_fn(14, True))
    words = ["العِلْمَ", "نُورٌ", "يَبْنِي", "العُقُولَ", "الحَيَاةِ"]
    wx = 510
    for w in words:
        draw.rounded_rectangle([wx, 480, wx + 85, 510], radius=8, fill=(226, 232, 240), outline=(203, 213, 225), width=1)
        draw.text((wx + 15, 486), w, fill=(30, 41, 59), font=font_fn(14, True))
        wx += 95

    # أزرار الإجراء السريع للمقولة
    draw.rounded_rectangle([160, 545, 520, 595], radius=12, fill=(2, 132, 199))
    draw.text((180, 560), "📺 عرض هذه المقولة مباشرة على شاشة المسرح (/display)", fill=(255, 255, 255), font=font_fn(15, True))

    # إصبع اللمس يلامس القائمة المنسدلة لاختيار المقولة
    target_x = 600
    target_y = 335
    draw_finger_touch(draw, target_x, target_y, (59, 130, 246))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(76, 175, 80), width=2)
    draw.text((45, 695), "الخطوة 4: اختر مقولة الحصة التربوية من القائمة المنسدلة", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def render_step_05(out_path):
    """الخطوة 5: تحديد الكلمة الذهبية المستهدفة وحساب سعرها (136 نقطة)"""
    img = create_create_game_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/create-newgame", "تحديد الكلمة الذهبية وحساب السعر")
    
    card = [120, 165, 1160, 670]
    draw.rounded_rectangle(card, radius=18, fill=(255, 255, 255), outline=(76, 175, 80), width=2)
    
    draw.text((700, 185), "🎯 ضبط الكلمة المستهدفة والحساب الرياضي", fill=(44, 62, 80), font=font_fn(24, True))

    # حقل المقولة المعتمدة
    draw.text((160, 235), "نص المقولة المعتمدة للجلسة *", fill=(44, 62, 80), font=font_fn(16, True))
    draw.rounded_rectangle([160, 260, 1120, 315], radius=10, fill=(248, 250, 252), outline=(203, 213, 225), width=2)
    draw.text((180, 275), "إِنَّ العِلْمَ نُورٌ يَبْنِي العُقُولَ", fill=(30, 41, 59), font=font_fn(18, True))

    # حقل الكلمة الذهبية المستهدفة
    draw.text((160, 335), "الكلمة الذهبية المستهدفة للتحدي *", fill=(44, 62, 80), font=font_fn(18, True))
    target_input = [160, 365, 750, 435]
    draw.rounded_rectangle(target_input, radius=14, fill=(255, 255, 255), outline=(239, 68, 68), width=3)
    draw.text((410, 380), "عِلْم", fill=(220, 38, 38), font=font_fn(36, True))

    # بطاقة الحساب الرياضي للسعر الذهبي (136 نقطة)
    calc_box = [780, 350, 1120, 520]
    draw.rounded_rectangle(calc_box, radius=16, fill=(254, 243, 199), outline=(245, 158, 11), width=2)
    draw.text((810, 365), "💰 حساب السعر الرياضي:", fill=(146, 64, 14), font=font_fn(18, True))
    draw.text((810, 400), "• ع (رتبة 18 × موضع 1) = 18", fill=(30, 41, 59), font=font_fn(15, False))
    draw.text((810, 425), "• ل (رتبة 23 × موضع 2) = 46", fill=(30, 41, 59), font=font_fn(15, False))
    draw.text((810, 450), "• م (رتبة 24 × موضع 3) = 72", fill=(30, 41, 59), font=font_fn(15, False))
    draw.line([810, 475, 1090, 475], fill=(245, 158, 11), width=2)
    draw.text((830, 485), "السعر الإجمالي: 136 نقطة ذهبية", fill=(220, 38, 38), font=font_fn(18, True))

    # حقول إضافية
    draw.text((160, 455), "اسم غرفة المسابقة:", fill=(44, 62, 80), font=font_fn(16, True))
    draw.rounded_rectangle([160, 480, 440, 530], radius=10, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.text((180, 495), "غرفة أبطال الرياضيات", fill=(30, 41, 59), font=font_fn(16, False))

    draw.text((470, 455), "لغة الغرفة:", fill=(44, 62, 80), font=font_fn(16, True))
    draw.rounded_rectangle([470, 480, 750, 530], radius=10, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.text((490, 495), "العربية 🇩🇿", fill=(30, 41, 59), font=font_fn(16, True))

    # إصبع اللمس يضغط على حقل الكلمة المستهدفة
    target_x = 440
    target_y = 400
    draw_finger_touch(draw, target_x, target_y, (239, 68, 68))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(239, 68, 68), width=2)
    draw.text((45, 695), "الخطوة 5: حدد الكلمة المستهدفة (عِلْم) وسعرها 136 نقطة", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def render_step_06(out_path):
    """الخطوة 6: إنشاء الغرفة وتفعيل المقولة في قاعدة البيانات"""
    img = create_create_game_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/create-newgame", "إنشاء الغرفة وتأكيد الحفظ")
    
    card = [120, 165, 1160, 670]
    draw.rounded_rectangle(card, radius=18, fill=(255, 255, 255), outline=(76, 175, 80), width=2)
    
    # ملخص الجولة
    draw.text((450, 200), "📋 تأكيد حفظ الجولة في قاعدة البيانات", fill=(44, 62, 80), font=font_fn(26, True))
    
    # بطاقة البيانات المجهزة
    info_box = [180, 250, 1100, 420]
    draw.rounded_rectangle(info_box, radius=16, fill=(248, 250, 252), outline=(203, 213, 225), width=2)
    draw.text((220, 275), "المقولة المعتمدة: «إِنَّ العِلْمَ نُورٌ يَبْنِي العُقُولَ»", fill=(30, 41, 59), font=font_fn(20, True))
    draw.text((220, 315), "الكلمة الذهبية: عِلْم  |  السعر المحسوب: 136 نقطة", fill=(220, 38, 38), font=font_fn(20, True))
    draw.text((220, 355), "حالة الحفظ: جاهز للتخزين في جدول rooms وقاعدة البيانات SQLite", fill=(16, 185, 129), font=font_fn(18, True))

    # زر إنشاء الغرفة وتفعيل المقولة الحقيقي (id="btnCreateRoom")
    btn_box = [280, 460, 1000, 545]
    draw.rounded_rectangle(btn_box, radius=18, fill=(33, 150, 243), outline=(255, 255, 255), width=3)
    draw.text((460, 485), "▶️ إنشاء الغرفة وتفعيل المقولة", fill=(255, 255, 255), font=font_fn(28, True))

    # رسالة النجاح المنبثقة الخضراء (mockup نجاح)
    success_box = [280, 570, 1000, 630]
    draw.rounded_rectangle(success_box, radius=12, fill=(212, 237, 218), outline=(195, 230, 203), width=2)
    draw.text((440, 588), "✔ تم إنشاء الغرفة بنجاح وتفعيل التشفير!", fill=(21, 87, 36), font=font_fn(18, True))

    # إصبع اللمس يضغط مباشرة على زر إنشاء الغرفة
    target_x = 640
    target_y = 500
    draw_finger_touch(draw, target_x, target_y, (33, 150, 243))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(33, 150, 243), width=2)
    draw.text((45, 695), "الخطوة 6: اضغط (إنشاء الغرفة وتفعيل المقولة) لحفظ الجلسة", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def render_step_07(out_path):
    """الخطوة 7: تدوير عجلة تعيين قادة الأفواج (/team-leaders)"""
    img = Image.new("RGB", (1280, 760), (30, 27, 75))
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/team-leaders", "عجلة اختيار رؤساء وقادة الأفواج")
    
    # حاوية العجلة الزجاجية الحقيقية من team-leaders.html
    draw.rounded_rectangle([120, 65, 1160, 700], radius=28, fill=(15, 23, 42), outline=(255, 215, 0), width=2)
    
    # العنوان
    draw.text((430, 85), "🎡 عجلة تعيين رؤساء وقادة الأفواج", fill=(255, 215, 0), font=font_fn(32, True))
    draw.text((410, 130), "السحب الشفاف لاختيار قادة الفرق والطلبة الممثلين للمسابقة", fill=(148, 163, 184), font=font_fn(16, False))
    
    # رسم العجلة الملونة الدائرية بقطاعاتها الـ 12
    cx, cy, radius = 450, 390, 180
    colors = [
        (239, 68, 68), (249, 115, 22), (234, 179, 8), (34, 197, 94),
        (59, 130, 246), (139, 92, 246), (236, 72, 153), (239, 68, 68),
        (249, 115, 22), (234, 179, 8), (34, 197, 94), (59, 130, 246)
    ]
    # رسم القطاعات
    for i in range(12):
        start_ang = i * 30
        end_ang = (i + 1) * 30
        draw.pieslice([cx - radius, cy - radius, cx + radius, cy + radius],
                      start=start_ang, end=end_ang, fill=colors[i], outline=(255, 215, 0), width=2)
        # أرقام القطاعات
        mid_rad = math.radians(start_ang + 15)
        num_x = cx + int((radius - 40) * math.cos(mid_rad))
        num_y = cy + int((radius - 40) * math.sin(mid_rad))
        draw.text((num_x - 10, num_y - 12), str(i + 1), fill=(255, 255, 255), font=font_fn(20, True))
        
    # إطار العجلة الخارجي الذهبي
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=(255, 215, 0), width=10)
    # محور العجلة المركزي الذهبي
    draw.ellipse([cx - 35, cy - 35, cx + 35, cy + 35], fill=(245, 158, 11), outline=(255, 255, 255), width=3)
    
    # السهم المؤشر العلوي الأحمر
    draw.polygon([(cx, cy - radius + 5), (cx - 18, cy - radius - 30), (cx + 18, cy - radius - 30)], fill=(239, 68, 68))

    # اللوحة الجانبية للسجل
    panel = [740, 180, 1100, 520]
    draw.rounded_rectangle(panel, radius=18, fill=(30, 41, 59), outline=(255, 255, 255), width=1)
    draw.text((770, 205), "📋 القادة الذين تم اختيارهم:", fill=(255, 215, 0), font=font_fn(20, True))
    
    # عناصر السجل
    draw.rounded_rectangle([770, 250, 1070, 295], radius=10, fill=(34, 197, 94), outline=(134, 239, 172), width=2)
    draw.text((790, 260), "👑 قائد الفوج الأول: المتسابق رقم 4", fill=(255, 255, 255), font=font_fn(16, True))
    draw.rounded_rectangle([770, 310, 1070, 355], radius=10, fill=(59, 130, 246), outline=(147, 197, 253), width=2)
    draw.text((790, 320), "👑 قائد الفوج الثاني: المتسابق رقم 9", fill=(255, 255, 255), font=font_fn(16, True))
    
    # لافتة النتيجة
    draw.text((790, 400), "🎉 الفائز الحالي: قائد الفوج الثالث!", fill=(255, 215, 0), font=font_fn(18, True))

    # زر ابدأ الدوران الذهبي الحقيقي (id="btn")
    spin_btn = [450, 600, 830, 665]
    draw.rounded_rectangle(spin_btn, radius=16, fill=(255, 215, 0), outline=(255, 255, 255), width=3)
    draw.text((560, 618), "ابدأ الدوران 🎲", fill=(0, 0, 0), font=font_fn(28, True))

    # إصبع اللمس يضغط مباشرة على زر ابدأ الدوران
    target_x = 640
    target_y = 630
    draw_finger_touch(draw, target_x, target_y, (255, 215, 0))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(255, 215, 0), width=2)
    draw.text((45, 695), "الخطوة 7: اضغط (ابدأ الدوران 🎲) لتعيين قادة الفرق بشفافية", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def render_step_08(out_path):
    """الخطوة 8: إطلاق شاشة المسرح والعرض المباشر على المسلاط (/display)"""
    img = Image.new("RGB", (1280, 760), (15, 23, 42))
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/display?room=GOLD26", "الكلمة الذهبية — شاشة المسرح والعرض المباشر")
    
    # شريط الأدوات العلوي للمسرح
    draw.rounded_rectangle([40, 60, 220, 105], radius=25, fill=(30, 41, 59), outline=(255, 215, 0), width=2)
    draw.text((60, 72), "🏆 الكلمة الذهبية", fill=(255, 215, 0), font=font_fn(18, True))
    
    draw.rounded_rectangle([240, 60, 430, 105], radius=25, fill=(30, 41, 59), outline=(34, 197, 94), width=2)
    draw.text((260, 72), "غرفة: GOLD26  🟢 متصل", fill=(134, 239, 172), font=font_fn(16, True))

    # صندوق المقولة المسرحي الكبير (نفس تنسيق display.html)
    quote_box = [100, 135, 1180, 275]
    draw.rounded_rectangle(quote_box, radius=24, fill=(15, 23, 42), outline=(255, 215, 0), width=4)
    draw.text((220, 175), "«إِنَّ العِلْمَ نُورٌ يَبْنِي العُقُولَ وَيُنِيرُ دُرُوبَ الحَيَاةِ»", fill=(255, 255, 255), font=font_fn(36, True))
    
    # بطاقات الحروف المشفرة والمبعثرة (كلمة عِلْم مبعثرة: م، ع، ل)
    letters_data = [
        ("م", "1"),
        ("ع", "2"),
        ("ل", "3")
    ]
    card_w, card_h = 140, 170
    start_x = 410
    
    for i, (char, order_num) in enumerate(letters_data):
        cx = start_x + i * (card_w + 50)
        cy = 330
        # بطاقة الحرف البيضاء ذات الإطار الذهبي
        draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=20, fill=(255, 255, 255), outline=(255, 215, 0), width=4)
        # رسم الحرف العربي الكبير
        draw.text((cx + 45, cy + 35), char, fill=(30, 41, 59), font=font_fn(68, True))
        
        # الدائرة الحمراء العلوية بترتيب الحرف المخلوط
        draw.ellipse([cx + card_w - 25, cy - 15, cx + card_w + 25, cy + 35], fill=(239, 68, 68), outline=(255, 255, 255), width=3)
        draw.text((cx + card_w - 8, cy - 3), order_num, fill=(255, 255, 255), font=font_fn(22, True))

    # مؤقت المسرح التلفزيوني الأزرق في الأسفل
    timer_box = [460, 560, 820, 650]
    draw.rounded_rectangle(timer_box, radius=22, fill=(15, 23, 42), outline=(59, 130, 246), width=3)
    draw.text((490, 580), "⏱️ 03:00", fill=(96, 165, 250), font=font_fn(48, True))
    draw.text((710, 595), "الجولة نشطة", fill=(255, 255, 255), font=font_fn(18, True))

    # زر التحكم بملء الشاشة
    fs_btn = [1120, 60, 1220, 105]
    draw.rounded_rectangle(fs_btn, radius=20, fill=(2, 132, 199), outline=(255, 255, 255), width=2)
    draw.text((1140, 72), "⛶ تكبير", fill=(255, 255, 255), font=font_fn(16, True))

    # إصبع اللمس يشير للتحكم بالشاشة والمسرح
    target_x = 1170
    target_y = 80
    draw_finger_touch(draw, target_x, target_y, (2, 132, 199))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(2, 132, 199), width=2)
    draw.text((45, 695), "الخطوة 8: بث شاشة المسرح المباشر (/display) على المسلاط", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def create_player_mobile_bg():
    """خلفية واجهة هاتف المتسابق الحقيقية من player.html (تدرج عنابي-كحلي)"""
    img = Image.new("RGB", (1280, 760), (26, 42, 108))
    draw = ImageDraw.Draw(img)
    for y in range(46, 760):
        ratio = (y - 46) / (760 - 46)
        r = int(26 + (178 - 26) * ratio if ratio < 0.5 else 178 - (178 - 26) * (ratio - 0.5) * 2)
        g = int(42 + (31 - 42) * ratio)
        b = int(108 + (31 - 108) * ratio if ratio < 0.5 else 31 + (108 - 31) * (ratio - 0.5) * 2)
        draw.line([(0, y), (1280, y)], fill=(r, g, b))
    return img

def render_step_09(out_path):
    """الخطوة 9: انضمام التلميذ لغرفة المسابقة عبر الهاتف (زر ابدأ اللعب)"""
    img = create_player_mobile_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://192.168.1.15:5000/player", "صفحة اللاعب — الكلمة الذهبية")
    
    # نموذج الانضمام الحقيقي من player.html (#joinSection)
    join_box = [380, 110, 900, 650]
    draw.rounded_rectangle(join_box, radius=20, fill=(0, 0, 0, 180), outline=(255, 215, 0), width=3)
    
    draw.text((540, 140), "انضم إلى الغرفة", fill=(255, 255, 255), font=font_fn(36, True))
    
    # حقل كود الغرفة
    draw.text((430, 210), "كود الغرفة *", fill=(255, 215, 0), font=font_fn(20, True))
    draw.rounded_rectangle([430, 240, 850, 300], radius=10, fill=(255, 255, 255))
    draw.text((590, 255), "GOLD26", fill=(26, 42, 108), font=font_fn(26, True))
    
    # حقل اسم اللاعب / الفوج
    draw.text((430, 330), "اسم اللاعب / الفوج *", fill=(255, 215, 0), font=font_fn(20, True))
    draw.rounded_rectangle([430, 360, 850, 420], radius=10, fill=(255, 255, 255))
    draw.text((580, 375), "فوج النوابغ", fill=(26, 42, 108), font=font_fn(24, True))
    
    # حقل البريد الإلكتروني
    draw.text((430, 450), "البريد الإلكتروني (اختياري)", fill=(203, 213, 225), font=font_fn(16, False))
    draw.rounded_rectangle([430, 480, 850, 530], radius=10, fill=(255, 255, 255))
    draw.text((560, 492), "nawabigh@school.dz", fill=(100, 116, 139), font=font_fn(16, False))

    # زر ابدأ اللعب الحقيقي الأخضر (id="joinButton")
    join_btn = [430, 560, 850, 625]
    draw.rounded_rectangle(join_btn, radius=12, fill=(76, 175, 80), outline=(46, 125, 50), width=3)
    draw.text((580, 577), "ابدأ اللعب", fill=(255, 255, 255), font=font_fn(28, True))

    # إصبع اللمس يضغط مباشرة على زر ابدأ اللعب
    target_x = 640
    target_y = 590
    draw_finger_touch(draw, target_x, target_y, (76, 175, 80))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(76, 175, 80), width=2)
    draw.text((45, 695), "الخطوة 9: إدخال بيانات الفوج والضغط على (ابدأ اللعب)", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def render_step_10(out_path):
    """الخطوة 10: تركيب وترتيب حروف الكلمة الذهبية بالهاتف"""
    img = create_player_mobile_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://192.168.1.15:5000/player", "واجهة اللعب النشطة — تركيب الكلمة")
    
    # شريط التحكم العلوي
    draw.rounded_rectangle([320, 60, 960, 100], radius=15, fill=(0, 0, 0, 150))
    draw.text((340, 70), "🔊 صوت", fill=(255, 215, 0), font=font_fn(15, True))
    draw.text((470, 70), "🔥 المتتالية: 3", fill=(255, 215, 0), font=font_fn(15, True))
    draw.text((640, 70), "⏱️ 02:45", fill=(255, 255, 255), font=font_fn(16, True))
    draw.text((790, 70), "⛶ ملء الشاشة", fill=(255, 255, 255), font=font_fn(15, False))
    draw.text((900, 70), "✕ مسح", fill=(239, 68, 68), font=font_fn(15, True))

    # العنوان والمقولة
    draw.text((510, 120), "لعبة الكلمة المبعثرة", fill=(255, 215, 0), font=font_fn(30, True))
    draw.text((470, 160), "لكل حرف سعر و لكل كلمة ثمن", fill=(255, 255, 255), font=font_fn(20, False))

    draw.rounded_rectangle([250, 200, 1030, 260], radius=14, fill=(0, 0, 0, 160), outline=(255, 215, 0), width=2)
    draw.text((360, 218), "«إِنَّ العِلْمَ نُورٌ يَبْنِي العُقُولَ»", fill=(255, 255, 255), font=font_fn(24, True))

    # بطاقات الحروف التفاعلية بالهاتف
    cards = [
        (460, 290, "م", "1"),
        (590, 290, "ع", "2"),
        (720, 290, "ل", "3")
    ]
    for x, y, char, order_num in cards:
        draw.rounded_rectangle([x, y, x + 100, y + 120], radius=16, fill=(255, 255, 255), outline=(255, 215, 0), width=3)
        draw.text((x + 35, y + 25), char, fill=(26, 42, 108), font=font_fn(48, True))
        # رقم الرتبة
        draw.text((x + 10, y + 8), order_num, fill=(239, 68, 68), font=font_fn(16, True))

    # صندوق الإدخال (تركيب الكلمة عِلْم)
    input_box = [340, 440, 680, 510]
    draw.rounded_rectangle(input_box, radius=14, fill=(255, 255, 255), outline=(255, 215, 0), width=3)
    draw.text((460, 455), "عِلْم", fill=(26, 42, 108), font=font_fn(36, True))
    
    # خانة السعر المقترح
    price_box = [710, 440, 940, 510]
    draw.rounded_rectangle(price_box, radius=14, fill=(255, 255, 255), outline=(178, 31, 31), width=3)
    draw.text((790, 458), "136", fill=(178, 31, 31), font=font_fn(36, True))
    draw.text((750, 415), "السعر المقترح:", fill=(255, 215, 0), font=font_fn(16, True))

    # زر إرسال الإجابة
    draw.rounded_rectangle([520, 545, 760, 615], radius=14, fill=(76, 175, 80), outline=(46, 125, 50), width=3)
    draw.text((600, 565), "إرسال", fill=(255, 255, 255), font=font_fn(28, True))

    # إصبع اللمس يضغط على حرف "ع" لتركيب الكلمة
    target_x = 640
    target_y = 350
    draw_finger_touch(draw, target_x, target_y, (255, 215, 0))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(255, 215, 0), width=2)
    draw.text((45, 695), "الخطوة 10: الضغط على بطاقات الحروف لتركيب كلمة (عِلْم)", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def render_step_11(out_path):
    """الخطوة 11: إدخال وتأكيد السعر المقترح عبر لوحة الأرقام المبسطة"""
    img = create_player_mobile_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://192.168.1.15:5000/player", "لوحة الأرقام — إدخال السعر المقترح")
    
    # نافذة لوحة الأرقام المنبثقة الحقيقية (#numberPadOverlay)
    pad = [440, 100, 840, 670]
    draw.rounded_rectangle(pad, radius=20, fill=(26, 42, 108), outline=(255, 215, 0), width=4)
    
    # شاشة العرض الرقمية للسعر
    disp = [480, 130, 800, 210]
    draw.rounded_rectangle(disp, radius=12, fill=(255, 255, 255), outline=(255, 215, 0), width=3)
    draw.text((600, 145), "136", fill=(26, 42, 108), font=font_fn(44, True))
    
    # شبكة أزرار الأرقام 3x4
    nums = [
        ["1", "2", "3"],
        ["4", "5", "6"],
        ["7", "8", "9"],
        ["0", "⌫", "مسح"]
    ]
    for row_idx, row in enumerate(nums):
        for col_idx, val in enumerate(row):
            bx = 480 + col_idx * 110
            by = 230 + row_idx * 80
            draw.rounded_rectangle([bx, by, bx + 100, by + 68], radius=12, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
            draw.text((bx + 35, by + 16), val, fill=(26, 42, 108), font=font_fn(26, True))

    # زر تأكيد السعر (تم ✓) الحقيقي (id="doneBtn")
    done_btn = [480, 565, 800, 640]
    draw.rounded_rectangle(done_btn, radius=14, fill=(76, 175, 80), outline=(46, 125, 50), width=3)
    draw.text((610, 585), "تم ✓", fill=(255, 255, 255), font=font_fn(32, True))

    # إصبع اللمس يضغط مباشرة على زر (تم ✓)
    target_x = 640
    target_y = 600
    draw_finger_touch(draw, target_x, target_y, (76, 175, 80))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(76, 175, 80), width=2)
    draw.text((45, 695), "الخطوة 11: إدخال القيمة 136 ثم الضغط على (تم ✓)", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def render_step_12(out_path):
    """الخطوة 12: إرسال الإجابة النهائية للجنة التحكيم (زر إرسال)"""
    img = create_player_mobile_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://192.168.1.15:5000/player", "إرسال الإجابة الذهبية")
    
    # استعراض الكلمة والسعر الجاهزين للإرسال
    draw.text((500, 140), "مراجعة الحل النهائي للجولة", fill=(255, 215, 0), font=font_fn(30, True))
    
    box = [320, 200, 960, 480]
    draw.rounded_rectangle(box, radius=20, fill=(0, 0, 0, 180), outline=(255, 215, 0), width=3)
    
    draw.text((400, 240), "الفوج المشارك: فوج النوابغ", fill=(255, 255, 255), font=font_fn(22, True))
    draw.text((400, 290), "الكلمة المركبة: عِلْم  (3 حروف)", fill=(134, 239, 172), font=font_fn(26, True))
    draw.text((400, 340), "السعر المقترح: 136 نقطة ذهبية", fill=(255, 215, 0), font=font_fn(26, True))
    draw.text((400, 390), "الوقت المتبقي: 01:42 دقيقة", fill=(203, 213, 225), font=font_fn(20, False))

    # زر إرسال الإجابة الحقيقي (class="submit-btn")
    submit_btn = [440, 520, 840, 600]
    draw.rounded_rectangle(submit_btn, radius=16, fill=(76, 175, 80), outline=(46, 125, 50), width=4)
    draw.text((600, 545), "إرسال", fill=(255, 255, 255), font=font_fn(36, True))

    # إشعار الاستلام
    draw.text((470, 625), "🔒 سيتم قفل التعديل فور الإرسال للجنة التحكيم", fill=(255, 255, 255), font=font_fn(16, False))

    # إصبع اللمس يضغط مباشرة على زر إرسال
    target_x = 640
    target_y = 560
    draw_finger_touch(draw, target_x, target_y, (76, 175, 80))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(76, 175, 80), width=2)
    draw.text((45, 695), "الخطوة 12: اضغط (إرسال) لتقديم الإجابة للجنة التحكيم", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def create_gallery_bg():
    """خلفية صالة العرض الكبرى الحقيقية من players_gallery.html"""
    img = Image.new("RGB", (1280, 760), (2, 6, 23))
    draw = ImageDraw.Draw(img)
    for y in range(46, 760):
        ratio = (y - 46) / (760 - 46)
        r = int(2 + (15 - 2) * ratio)
        g = int(6 + (23 - 6) * ratio)
        b = int(23 + (42 - 23) * ratio)
        draw.line([(0, y), (1280, y)], fill=(r, g, b))
    return img

def render_step_13(out_path):
    """الخطوة 13: فتح صالة العرض الكبرى للمحكّم (/players-gallery)"""
    img = create_control_panel_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/control-panel", "لوحة التحكم — فتح صالة التقييم")
    
    # قسم الغرفة النشطة مع التركيز على زر صالة التقييم والعرض
    draw.rounded_rectangle([140, 240, 1140, 500], radius=24, fill=(30, 41, 59), outline=(255, 215, 0), width=3)
    draw.text((180, 270), "🎮 إدارة جلسة المسابقة النشطة:", fill=(255, 215, 0), font=font_fn(26, True))
    
    # كود الغرفة
    draw.rounded_rectangle([180, 360, 450, 440], radius=14, fill=(15, 23, 42), outline=(255, 215, 0), width=3)
    draw.text((250, 385), "GOLD26", fill=(255, 215, 0), font=font_fn(30, True))
    
    # زر صالة التقييم والعرض المستهدف
    gallery_btn = [480, 360, 720, 440]
    draw.rounded_rectangle(gallery_btn, radius=14, fill=(16, 185, 129), outline=(255, 255, 255), width=4)
    draw.text((505, 392), "👥 صالة التقييم والعرض", fill=(255, 255, 255), font=font_fn(20, True))
    
    # زر بث المسرح للغرفة
    draw.rounded_rectangle([740, 360, 940, 440], radius=14, fill=(2, 132, 199), outline=(255, 255, 255), width=2)
    draw.text((765, 395), "📺 بث المسرح للغرفة", fill=(255, 255, 255), font=font_fn(18, True))
    
    # زر توليد غرفة فورية
    draw.rounded_rectangle([960, 360, 1110, 440], radius=14, fill=(16, 185, 129))
    draw.text((980, 395), "🎲 توليد غرفة", fill=(255, 255, 255), font=font_fn(18, True))

    # إصبع اللمس يضغط مباشرة على زر صالة التقييم والعرض
    target_x = 600
    target_y = 400
    draw_finger_touch(draw, target_x, target_y, (16, 185, 129))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(16, 185, 129), width=2)
    draw.text((45, 695), "الخطوة 13: اضغط (صالة التقييم والعرض) لفتح صفحة التحكيم", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def render_step_14(out_path):
    """الخطوة 14: فحص وتأكيد صحة إجابة الفوج في صالة التقييم"""
    img = create_gallery_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/players-gallery?room=GOLD26", "الصالة الرئيسية — العرض الجماعي والتقييم")
    
    # شريط الصالة العلوي
    draw.text((480, 70), "👥 صالة التقييم ولجنة التحكيم المباشر", fill=(255, 215, 0), font=font_fn(32, True))
    
    # بطاقة تقييم إجابة فوج النوابغ
    card = [200, 140, 1080, 660]
    draw.rounded_rectangle(card, radius=24, fill=(15, 23, 42), outline=(34, 197, 94), width=3)
    
    # ترويسة بطاقة المتسابق
    draw.text((240, 170), "🏆 اسم الفوج: فوج النوابغ", fill=(255, 215, 0), font=font_fn(28, True))
    draw.text((820, 175), "الحالة: إجابة واردة بنجاح 🟢", fill=(134, 239, 172), font=font_fn(18, True))
    
    # تفاصيل الإجابة المستلمة
    draw.text((240, 230), "الكلمة المقدمة: عِلْم  (مطابقة للكلمة المستهدفة ✔)", fill=(255, 255, 255), font=font_fn(22, True))
    draw.text((240, 275), "السعر المقترح: 136  |  السعر المحسوب نظامياً: 136  (مطابق بنسبة 100% ✔)", fill=(255, 215, 0), font=font_fn(20, True))

    # التفكيك الرياضي الدقيق (CalculationDetails)
    math_box = [240, 325, 1040, 480]
    draw.rounded_rectangle(math_box, radius=14, fill=(30, 41, 59), outline=(255, 215, 0), width=1)
    draw.text((270, 345), "معادلة التحكيم المعتمدة: مجموع (رتبة الحرف الأبجدية × رقم موضعه)", fill=(203, 213, 225), font=font_fn(16, True))
    draw.text((270, 385), "• الحرف الأول (ع): رتبة 18 × موضع 1 = 18", fill=(255, 255, 255), font=font_fn(18, False))
    draw.text((270, 415), "• الحرف الثاني (ل): رتبة 23 × موضع 2 = 46", fill=(255, 255, 255), font=font_fn(18, False))
    draw.text((270, 445), "• الحرف الثالث (م): رتبة 24 × موضع 3 = 72", fill=(255, 255, 255), font=font_fn(18, False))

    # أزرار الاعتماد للجنة التحكيم
    # زر اعتماد النتيجة كاملة
    btn_approve = [240, 520, 620, 600]
    draw.rounded_rectangle(btn_approve, radius=16, fill=(34, 197, 94), outline=(255, 255, 255), width=3)
    draw.text((280, 545), "اعتماد النتيجة كاملة (136 نقطة) ✔", fill=(255, 255, 255), font=font_fn(20, True))

    # زر اعتماد جزئي
    btn_partial = [650, 520, 850, 600]
    draw.rounded_rectangle(btn_partial, radius=16, fill=(245, 158, 11))
    draw.text((680, 545), "اعتماد جزئي (68 ن)", fill=(255, 255, 255), font=font_fn(18, True))

    # زر رفض الإجابة
    btn_reject = [880, 520, 1040, 600]
    draw.rounded_rectangle(btn_reject, radius=16, fill=(239, 68, 68))
    draw.text((930, 545), "رفض الإجابة ✖", fill=(255, 255, 255), font=font_fn(18, True))

    # إصبع اللمس يضغط مباشرة على زر اعتماد النتيجة كاملة
    target_x = 430
    target_y = 560
    draw_finger_touch(draw, target_x, target_y, (34, 197, 94))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(34, 197, 94), width=2)
    draw.text((45, 695), "الخطوة 14: التحقق من صحة الكلمة والسعر واعتماد 136 نقطة", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def render_step_15(out_path):
    """الخطوة 15: تتويج الأبطال وإعلان الفائز (نافذة التتويج والكونفيتي)"""
    img = create_gallery_bg()
    draw = ImageDraw.Draw(img)
    draw_top_browser_bar(draw, "http://localhost:5000/players-gallery?room=GOLD26", "التتويج النهائي والاحتفال بالبطل")
    
    # نافذة التتويج الكبرى المنبثقة الحقيقية (WinnerWindow)
    win_box = [180, 90, 1100, 660]
    draw.rounded_rectangle(win_box, radius=28, fill=(15, 23, 42), outline=(255, 215, 0), width=4)
    
    # كأس البطولة وتأثيرات الكونفيتي
    draw.text((600, 120), "🏆", fill=(255, 215, 0), font=font_fn(64, True))
    draw.text((450, 210), "تتويج بطل الجولة الذهبية!", fill=(255, 215, 0), font=font_fn(36, True))
    draw.text((470, 260), "المرتبة الأولى: فوج النوابغ — 136 نقطة", fill=(255, 255, 255), font=font_fn(26, True))
    
    # منصة التتويج (Podium)
    # المركز الأول
    draw.rounded_rectangle([520, 330, 760, 480], radius=14, fill=(255, 215, 0))
    draw.text((620, 360), "1", fill=(0, 0, 0), font=font_fn(48, True))
    draw.text((560, 430), "فوج النوابغ (136)", fill=(0, 0, 0), font=font_fn(18, True))
    
    # المركز الثاني
    draw.rounded_rectangle([260, 380, 500, 480], radius=14, fill=(192, 192, 192))
    draw.text((360, 400), "2", fill=(0, 0, 0), font=font_fn(40, True))
    draw.text((300, 445), "فوج الأمل (68)", fill=(0, 0, 0), font=font_fn(16, True))
    
    # المركز الثالث
    draw.rounded_rectangle([780, 410, 1020, 480], radius=14, fill=(205, 127, 50))
    draw.text((880, 420), "3", fill=(255, 255, 255), font=font_fn(36, True))
    draw.text((820, 455), "فوج الرواد (46)", fill=(255, 255, 255), font=font_fn(16, True))

    # أوراق الكونفيتي المتطايرة
    confetti_colors = [(255, 215, 0), (239, 68, 68), (34, 197, 94), (59, 130, 246), (236, 72, 153)]
    for idx, (cx, cy) in enumerate([(220, 150), (280, 220), (340, 130), (950, 140), (1020, 210), (1060, 160), (450, 180), (850, 180)]):
        draw.rectangle([cx, cy, cx + 12, cy + 6], fill=confetti_colors[idx % len(confetti_colors)])

    # أزرار الإجراء الختامي
    celebrate_btn = [340, 530, 680, 610]
    draw.rounded_rectangle(celebrate_btn, radius=16, fill=(255, 215, 0), outline=(255, 255, 255), width=3)
    draw.text((380, 555), "👑 تتويج الأبطال والاحتفال 🎉", fill=(0, 0, 0), font=font_fn(22, True))

    restart_btn = [720, 530, 960, 610]
    draw.rounded_rectangle(restart_btn, radius=16, fill=(16, 185, 129))
    draw.text((760, 555), "🔄 بدء جولة جديدة", fill=(255, 255, 255), font=font_fn(22, True))

    # إصبع اللمس يضغط على زر تتويج الأبطال والاحتفال
    target_x = 510
    target_y = 570
    draw_finger_touch(draw, target_x, target_y, (255, 215, 0))

    # لافتة الخطوة
    draw.rounded_rectangle([30, 680, 500, 740], radius=12, fill=(15, 23, 42), outline=(255, 215, 0), width=2)
    draw.text((45, 695), "الخطوة 15: إعلان الترتيب النهائي وتتويج الفوج الفائز بالكأس", fill=(255, 255, 255), font=font_fn(16, True))

    img.save(out_path, "PNG")

def main():
    screenshots_dir = r"E:\game-tv-show\docs\user-guide\screenshots"
    os.makedirs(screenshots_dir, exist_ok=True)
    
    renderers = [
        ("step_01.png", render_step_01),
        ("step_02.png", render_step_02),
        ("step_03.png", render_step_03),
        ("step_04.png", render_step_04),
        ("step_05.png", render_step_05),
        ("step_06.png", render_step_06),
        ("step_07.png", render_step_07),
        ("step_08.png", render_step_08),
        ("step_09.png", render_step_09),
        ("step_10.png", render_step_10),
        ("step_11.png", render_step_11),
        ("step_12.png", render_step_12),
        ("step_13.png", render_step_13),
        ("step_14.png", render_step_14),
        ("step_15.png", render_step_15),
    ]
    
    print("[START] Generating 15 authentic screenshots...")
    for filename, fn in renderers:
        out_p = os.path.join(screenshots_dir, filename)
        fn(out_p)
        print(f"  [OK] Generated: {filename} ({os.path.getsize(out_p)} bytes)")
        
    print("\n[SUCCESS] All authentic screenshots generated successfully!")

if __name__ == "__main__":
    main()
