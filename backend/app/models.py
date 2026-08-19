from datetime import datetime, timezone
import hashlib
import secrets
import json
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db


def now():
    return datetime.now(timezone.utc)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), default='admin')
    is_active = db.Column(db.Boolean, default=True)

    def set_password(self, p):
        self.password_hash = generate_password_hash(p, method='pbkdf2:sha256')

    def check_password(self, p):
        return check_password_hash(self.password_hash, p)


class Setting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True)
    value = db.Column(db.Text)
    is_secret = db.Column(db.Boolean, default=False)


class ApiToken(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    token_hash = db.Column(db.String(64), unique=True, index=True)
    prefix = db.Column(db.String(20))
    expires_at = db.Column(db.DateTime(timezone=True))
    is_active = db.Column(db.Boolean, default=True)

    @staticmethod
    def new():
        raw = 'prg_' + secrets.token_urlsafe(32)
        return raw, hashlib.sha256(raw.encode()).hexdigest()


class AllowedDomain(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    domain = db.Column(db.String(255), unique=True)
    is_active = db.Column(db.Boolean, default=True)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    external_id = db.Column(db.String(100), unique=True, index=True)
    title = db.Column(db.String(500), nullable=False)
    vendor = db.Column(db.String(255))
    product_type = db.Column(db.String(255))
    handle = db.Column(db.String(500))
    body_html = db.Column(db.Text)
    clean_text = db.Column(db.Text)
    tags_json = db.Column(db.Text)
    colors_json = db.Column(db.Text)
    sizes_json = db.Column(db.Text)
    price = db.Column(db.Float)
    currency = db.Column(db.String(10), default='INR')
    inventory = db.Column(db.Integer)

    def to_dict(self):
        return {
            'id': self.external_id,
            'title': self.title,
            'vendor': self.vendor,
            'product_type': self.product_type,
            'handle': self.handle,
            'clean_text': self.clean_text,
            'tags': json.loads(self.tags_json or '[]'),
            'colors': json.loads(self.colors_json or '[]'),
            'sizes': json.loads(self.sizes_json or '[]'),
            'price': self.price,
            'currency': self.currency,
            'inventory': self.inventory
        }
