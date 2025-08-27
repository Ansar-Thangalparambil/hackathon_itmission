from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')

# Configuration from .env
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
from models import db
db.init_app(app)
jwt = JWTManager(app)
migrate = Migrate(app, db)

# Import models so Flask-Migrate can detect them
from models.user import User
from models.role import Role
from models.service_request import ServiceRequest
from models.audit_log import AuditLog

# Register Blueprints
from routes.auth_routes import auth
from routes.dashboard_routes import dashboard
from routes.request_routes import request_bp  # ✅ New request blueprint

app.register_blueprint(auth, url_prefix='/auth')
app.register_blueprint(dashboard, url_prefix='/dashboard')
app.register_blueprint(request_bp, url_prefix='/request')  # ✅ Register request routes

# Public Landing Page
@app.route('/')
def home():
    return render_template('index.html')

# Optional: 404 error handler
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

# Run the app
if __name__ == '__main__':
    app.run(debug=True)