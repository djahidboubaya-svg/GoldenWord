"""
Golden One - Models Package
يحتوي هذا الملف على جميع نماذج قاعدة البيانات (SQLAlchemy Models) بشكل مباشر وموحد
"""
try:
    from datetime import UTC
except ImportError:
    from datetime import timezone
    UTC = timezone.utc

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from .. import db


class Game(db.Model):
    __tablename__ = 'game'

    id = db.Column(db.Integer, primary_key=True)
    language = db.Column(db.String(2), nullable=False, default='ar')
    quote = db.Column(db.String(500), nullable=False, default='')
    target_word = db.Column(db.String(100), nullable=False)
    scrambled_letters = db.Column(db.String(100), nullable=False)

    players = db.relationship('Player', backref='game', lazy=True, cascade='all, delete-orphan')
    answers = db.relationship('Answer', backref='game', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'language': self.language,
            'quote': self.quote,
            'target_word': self.target_word,
            'scrambled_letters': self.scrambled_letters
        }


class Player(db.Model):
    __tablename__ = 'player'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=True)
    game_id = db.Column(db.Integer, db.ForeignKey('game.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC))

    answers = db.relationship('Answer', backref='player', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'game_id': self.game_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'answers_count': len(self.answers) if self.answers else 0
        }


class Answer(db.Model):
    __tablename__ = 'answer'

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey('player.id'), nullable=True)
    game_id = db.Column(db.Integer, db.ForeignKey('game.id'), nullable=True)
    room_code = db.Column(db.String(6), nullable=True)
    submitted_word = db.Column(db.String(100), nullable=False)
    suggested_price = db.Column(db.Integer, nullable=False, default=0)
    calculated_price = db.Column(db.Integer, nullable=False, default=0)
    final_score = db.Column(db.Integer, default=0)
    is_valid = db.Column(db.Boolean, default=False)
    uses_valid_letters = db.Column(db.Boolean, default=False)
    language = db.Column(db.String(10), default='ar')
    scrambled_letters = db.Column(db.String(100), nullable=False, default='')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC))
    player_rank = db.Column(db.Integer, nullable=True)
    is_winner = db.Column(db.Boolean, default=False)
    is_word_accepted = db.Column(db.Boolean, nullable=True)
    is_price_correct = db.Column(db.Boolean, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'player_id': self.player_id,
            'player_name': self.player.name if self.player else 'غير معروف',
            'game_id': self.game_id,
            'room_code': self.room_code,
            'submitted_word': self.submitted_word,
            'suggested_price': self.suggested_price,
            'calculated_price': self.calculated_price,
            'final_score': self.final_score,
            'is_valid': self.is_valid,
            'uses_valid_letters': self.uses_valid_letters,
            'is_word_accepted': self.is_word_accepted,
            'is_price_correct': self.is_price_correct,
            'player_rank': self.player_rank,
            'is_winner': self.is_winner,
            'language': self.language,
            'scrambled_letters': self.scrambled_letters,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Quote(db.Model):
    __tablename__ = 'quote'

    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(500), nullable=False)
    language = db.Column(db.String(2), nullable=False, default='ar')
    category = db.Column(db.String(50), nullable=False, default='عام')
    is_active = db.Column(db.Boolean, default=True)
    author = db.Column(db.String(100), nullable=False, default='حكمة')
    age_group = db.Column(db.String(20), default='kids')
    likes_count = db.Column(db.Integer, default=0)
    views_count = db.Column(db.Integer, default=0)
    educational_level = db.Column(db.String(50), default='التعليم المتوسط والابتدائي')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC))

    @property
    def quote(self):
        return self.text

    @quote.setter
    def quote(self, val):
        self.text = val

    def to_dict(self):
        text_val = self.text or ''
        return {
            'id': self.id,
            'text': text_val,
            'quote': text_val,
            'language': self.language or 'ar',
            'category': self.category or 'عام',
            'is_active': bool(self.is_active) if self.is_active is not None else True,
            'author': self.author or 'حكمة',
            'age_group': self.age_group or 'kids',
            'likes_count': self.likes_count or 0,
            'views_count': self.views_count or 0,
            'educational_level': self.educational_level or 'التعليم المتوسط والابتدائي',
            'created_at': self.created_at.isoformat() if hasattr(self, 'created_at') and self.created_at else None
        }


class Room(db.Model):
    __tablename__ = 'room'

    id = db.Column(db.Integer, primary_key=True)
    room_code = db.Column(db.String(6), unique=True, nullable=False)
    room_name = db.Column(db.String(100), nullable=True)
    activity = db.Column(db.String(150), nullable=True, default='')
    quote = db.Column(db.String(500), nullable=False, default='')
    target_word = db.Column(db.String(50), nullable=False, default='')
    scrambled_letters = db.Column(db.String(200), nullable=False, default='')
    letter_order = db.Column(db.JSON, nullable=False, default=dict)
    language = db.Column(db.String(2), nullable=False, default='ar')
    institution = db.Column(db.String(150), nullable=True, default='')
    host_name = db.Column(db.String(100), nullable=True, default='')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC))

    def __repr__(self):
        return f'<Room {self.room_code}>'

    def to_dict(self):
        return {
            'id': self.id,
            'room_code': self.room_code,
            'room_name': self.room_name,
            'activity': self.activity or '',
            'institution': self.institution or '',
            'host_name': self.host_name or '',
            'quote': self.quote,
            'target_word': self.target_word,
            'scrambled_letters': self.scrambled_letters,
            'letter_order': self.letter_order or {},
            'language': self.language,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Institution(db.Model):
    """
    جدول المؤسسات التربوية والثقافية المسجلة في المسابقة
    يتضمن اسم المؤسسة ونوعها، واسم المستخدم، وكلمة المرور المشفرة بأمان
    """
    __tablename__ = 'institution'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    type = db.Column(db.String(50), nullable=False, default='educational')  # educational | cultural
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(120), nullable=True, default='')
    role = db.Column(db.String(50), nullable=False, default='teacher')  # teacher | host
    validity_days = db.Column(db.Integer, default=10)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC))

    def set_password(self, password: str):
        """تشفير كلمة المرور قبل حفظها في قاعدة البيانات"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """التحقق من صحة كلمة المرور المدخلة مقارنة مع التجزئة المحفوظة"""
        if not self.password_hash or not password:
            return False
        return check_password_hash(self.password_hash, password)

    def get_validity_info(self):
        """حساب صلاحية تسجيل المؤسسة (10 أيام قابلة للتجديد في اليوم العاشر)"""
        import os
        now = datetime.now(UTC)
        created = self.created_at
        if created and created.tzinfo is None:
            created = created.replace(tzinfo=UTC)

        total_days = self.validity_days if hasattr(self, 'validity_days') and self.validity_days else 10
        if created:
            elapsed_seconds = max(0.0, (now - created).total_seconds())
            elapsed_days = elapsed_seconds / 86400.0
            current_day = int(elapsed_days) + 1  # 1, 2, ..., 10, 11+
            days_remaining = max(0, total_days - int(elapsed_days))
            is_day_10 = (current_day == 10)
            is_expired = (elapsed_days >= total_days)
            should_show_renewal = (current_day >= 10)
        else:
            current_day = 1
            days_remaining = total_days
            is_day_10 = False
            is_expired = False
            should_show_renewal = False

        director_email = os.getenv('PLATFORM_DIRECTOR_EMAIL', 'boubaaya.director@gmail.com')

        return {
            'validity_days': total_days,
            'current_day': current_day,
            'days_remaining': days_remaining,
            'is_day_10': is_day_10,
            'is_expired': is_expired,
            'should_show_renewal': should_show_renewal,
            'director_email': director_email
        }

    def to_dict(self):
        base = {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'username': self.username,
            'email': self.email or '',
            'role': self.role,
            'validity_days': getattr(self, 'validity_days', 10) or 10,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        base.update(self.get_validity_info())
        return base


class RenewalRequest(db.Model):
    """
    جدول استمارات طلب تجديد تسجيل المؤسسات الموجهة لمدير المنصة عبر البريد الإلكتروني
    """
    __tablename__ = 'renewal_request'

    id = db.Column(db.Integer, primary_key=True)
    institution_id = db.Column(db.Integer, db.ForeignKey('institution.id'), nullable=True)
    institution_name = db.Column(db.String(150), nullable=False)
    host_name = db.Column(db.String(100), nullable=False, default='')
    email = db.Column(db.String(120), nullable=False, default='')
    requested_days = db.Column(db.Integer, default=10)
    message = db.Column(db.Text, nullable=False, default='')
    status = db.Column(db.String(50), default='pending')  # pending | approved | rejected
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC))

    def to_dict(self):
        return {
            'id': self.id,
            'institution_id': self.institution_id,
            'institution_name': self.institution_name,
            'host_name': self.host_name,
            'email': self.email,
            'requested_days': self.requested_days,
            'message': self.message,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class SystemSetting(db.Model):
    """
    جدول إعدادات النظام وتتبع الاشتراك والتجربة المجانية
    متوافق تماماً مع PostgreSQL في Supabase وSQLite
    """
    __tablename__ = 'system_settings'

    key = db.Column(db.String(100), primary_key=True)
    value = db.Column(db.JSON, nullable=False, default=dict)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))

    def to_dict(self):
        return {
            'key': self.key,
            'value': self.value,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


__all__ = ['Game', 'Player', 'Answer', 'Quote', 'Room', 'Institution', 'SystemSetting', 'RenewalRequest']