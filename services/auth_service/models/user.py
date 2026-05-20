from app import db, bcrypt
from datetime import datetime
import uuid

class User(db.Model):
    __tablename__ = 'users'

    id         = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email      = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username   = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name  = db.Column(db.String(200))
    is_vendor  = db.Column(db.Boolean, default=False)
    is_active  = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id':        self.id,
            'email':     self.email,
            'username':  self.username,
            'full_name': self.full_name,
            'is_vendor': self.is_vendor,
            'created_at': self.created_at.isoformat()
        }
