from . import db
from datetime import datetime

class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(100), nullable=False)
    actor_id = db.Column(db.Integer, db.ForeignKey('user.id'))  # who performed the action
    target_id = db.Column(db.Integer)  # what was affected (e.g. request ID or user ID)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)