from app.extensions import db
from datetime import datetime


class DemoAsset(db.Model):
    __tablename__ = 'demo_assets'

    id = db.Column(db.Integer, primary_key=True)
    original_filename = db.Column(db.String(256), nullable=False)
    glb_path = db.Column(db.String(512), nullable=False)
    file_size = db.Column(db.BigInteger, default=0)
    display_name = db.Column(db.String(256), nullable=False)
    description = db.Column(db.Text, default='Демо-модель')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_formatted_size(self):
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        else:
            return f"{self.file_size / (1024 * 1024):.2f} MB"

    def is_ready(self):
        return self.glb_path is not None

    def get_display_name(self):
        return self.display_name

    def __repr__(self):
        return f'<DemoAsset {self.display_name}>'