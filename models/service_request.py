from models import db
from datetime import datetime

class ServiceRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    service_type = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    fee_amount = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(20), default='Pending')
    officer_note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)