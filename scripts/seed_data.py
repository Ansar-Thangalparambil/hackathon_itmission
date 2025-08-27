from models.user import db, User
from app import app

with app.app_context():
    user = User(username="admin", password="hashed_password")
    db.session.add(user)
    db.session.commit() 
