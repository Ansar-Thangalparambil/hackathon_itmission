from app import app
from models import db
from models.role import Role
from models.user import User
from werkzeug.security import generate_password_hash

with app.app_context():
    # Seed roles
    roles = ['Admin', 'Officer', 'Citizen']
    for role_name in roles:
        if not Role.query.filter_by(name=role_name).first():
            db.session.add(Role(name=role_name))
    db.session.commit()

    # Seed default admin user
    admin_role = Role.query.filter_by(name='Admin').first()
    if admin_role and not User.query.filter_by(username='admin').first():
        admin_user = User(
            username='admin',
            password=generate_password_hash('admin123'),
            role_id=admin_role.id
        )
        db.session.add(admin_user)
        db.session.commit()
        print("✅ Default admin user created.")
    else:
        print("ℹ️ Admin user already exists or Admin role missing.")