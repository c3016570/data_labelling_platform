from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class LabelTask(db.Model):
    __tablename__ = 'label_tasks'

    id                  = db.Column(db.Integer, primary_key=True)
    file_ref            = db.Column(db.String(255), nullable=False)    # MinIO object anem
    original_name       = db.Column(db.String(255), nullable=False, default='unknown')
    status              = db.Column(db.String(50), default='pending')
    label               = db.Column(db.String(255), nullable=True)
    confidence          = db.Column(db.Float, nullable=True)
    created_at          = db.Column(db.DateTime, default=datetime.timezone.utc)
    updated_at          = db.Column(db.DateTime, default=datetime.timezone.utc, onupdate=datetime.timezone.utc)

    def to_dict(self):
        return {
            'id':             self.id,
            'file_ref':       self.file_ref,
            'original_name':  self.original_name,
            'status':         self.status,
            'label':          self.label,
            'confidence':     self.confidence,
            'created_at':     self.created_at.isoformat(),
        }