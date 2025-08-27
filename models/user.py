from . import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    salt = db.Column(db.String(64), nullable=True) # NEW: stores unique salt per user
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'))
    role = db.relationship('Role', backref='users')
    # email = db.Column(db.String(120), unique=True, nullable=True)
    reset_token = db.Column(db.String(128), nullable=True)