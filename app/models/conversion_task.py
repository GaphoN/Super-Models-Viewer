from app.extensions import db
from datetime import datetime


class ConversionTask(db.Model):
    __tablename__ = 'conversion_task'

    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('assets.id'), nullable=False)
    task_type = db.Column(db.String(50), default='fbx_to_glb')
    status = db.Column(db.String(20), default='pending')
    error_message = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)

    asset = db.relationship('Asset', back_populates='conversion_tasks')

    def __repr__(self):
        return f'<ConversionTask {self.id}> - {self.status}'