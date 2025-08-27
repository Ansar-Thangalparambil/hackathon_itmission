from app import app
from models import db

with app.app_context():
    connection = db.engine.connect()
    print("Database connection successful!")