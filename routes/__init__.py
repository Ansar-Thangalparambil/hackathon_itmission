from .auth_routes import auth
from .dashboard_routes import dashboard

def register_routes(app):
    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(dashboard, url_prefix='/dashboard')