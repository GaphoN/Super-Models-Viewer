from app.extensions import db
from datetime import datetime


class Asset(db.Model):
    __tablename__ = 'assets'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    original_filename = db.Column(db.String(256), nullable=False)
    original_path = db.Column(db.String(512), nullable=False)
    glb_path = db.Column(db.String(512), nullable=True)
    file_size = db.Column(db.BigInteger, default=0)
    status = db.Column(db.String(20), default='pending')
    error_message = db.Column(db.Text, nullable=True)
    display_name = db.Column(db.String(256), nullable=True)
    description = db.Column(db.Text, nullable=True)
    is_demo = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    conversion_tasks = db.relationship('ConversionTask', back_populates='asset', lazy='dynamic',
                                       cascade='all, delete-orphan')

    user = db.relationship('User', backref='assets')

    def get_formatted_size(self):
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        else:
            return f"{self.file_size / (1024 * 1024):.2f} MB"

    def get_display_name(self):
        return self.display_name or self.original_filename

    def is_ready(self):
        return self.status == 'completed' and self.glb_path is not None

    def to_dict(self):
        return {
            'id': self.id,
            'original_filename': self.original_filename,
            'display_name': self.get_display_name(),
            'description': self.description,
            'file_size': self.file_size,
            'formatted_size': self.get_formatted_size(),
            'poly_count': self.poly_count,
            'status': self.status,
            'is_ready': self.is_ready(),
            'is_demo': self.is_demo,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'processed_at': self.processed_at.isoformat() if self.processed_at else None
        }

    def __repr__(self):
        return f'<Asset {self.original_filename}>'