from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token
from models import db
from models.user import User
from models.role import Role
import hashlib, os

auth = Blueprint('auth', __name__)

# ----------------------
# Citizen Signup Route
# ----------------------
@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form.get('email', '').strip()
        password = request.form['password'].strip()

        if not username or not password:
            flash("Username and password are required.", "danger")
            return redirect(url_for('auth.register'))

        if User.query.filter_by(username=username).first():
            flash("Username already exists.", "warning")
            return redirect(url_for('auth.register'))

        salt = os.urandom(16).hex()
        salted_password = salt + password
        hashed_password = hashlib.sha256(salted_password.encode()).hexdigest()

        citizen_role = Role.query.filter_by(name='Citizen').first()
        if not citizen_role:
            flash("Citizen role not found. Please seed roles.", "danger")
            return redirect(url_for('auth.register'))

        new_user = User(
            username=username,
            email=email,
            password=hashed_password,
            salt=salt,
            role_id=citizen_role.id
        )
        db.session.add(new_user)
        db.session.commit()

        flash("Signup successful! You can now log in.", "success")
        return redirect(url_for('auth.login_form'))

    return render_template('register.html')

# ----------------------
# Login Form Route (GET)
# ----------------------
@auth.route('/login', methods=['GET'])
def login_form():
    return render_template('login.html')

# ----------------------
# Login API Route (POST) — Username-based
# ----------------------
@auth.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')  # ✅ Use form data
    password = request.form.get('password')

    if not username or not password:
        flash("Username and password required", "danger")
        return redirect(url_for('auth.login_form'))

    user = User.query.filter_by(username=username).first()
    if not user:
        flash("Invalid credentials", "danger")
        return redirect(url_for('auth.login_form'))

    salted_input = user.salt + password
    hashed_input = hashlib.sha256(salted_input.encode()).hexdigest()

    if hashed_input != user.password:
        flash("Invalid credentials", "danger")
        return redirect(url_for('auth.login_form'))

    role = Role.query.get(user.role_id)
    role_name = role.name if role else "Unknown"

    # ✅ Redirect based on role
    if role_name == "Citizen":
        return redirect(url_for('dashboard.citizen_dashboard'))
    elif role_name == "Officer":
        return redirect(url_for('dashboard.officer_dashboard'))
    elif role_name == "Admin":
        return redirect(url_for('dashboard.admin_dashboard'))
    else:
        flash("Unknown role. Access denied.", "danger")
        return redirect(url_for('auth.login_form'))
# ----------------------
# Email Login API Route (POST) — JWT Access + Refresh
# ----------------------
@auth.route('/api/login', methods=['POST'])
def api_login():
    email = request.json.get('email')
    password = request.json.get('password')

    if not email or not password:
        return jsonify(msg="Email and password required"), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify(msg="Invalid credentials"), 401

    salted_input = user.salt + password
    hashed_input = hashlib.sha256(salted_input.encode()).hexdigest()

    if hashed_input != user.password:
        return jsonify(msg="Invalid credentials"), 401

    role = Role.query.get(user.role_id)
    claims = {"role": role.name if role else "Unknown"}

    access_token = create_access_token(identity=user.id, additional_claims=claims)
    refresh_token = create_refresh_token(identity=user.id)

    return jsonify(
        access_token=access_token,
        refresh_token=refresh_token,
        user={"id": user.id, "email": user.email, "role": claims["role"]}
    ), 200

# ----------------------
# Forgot Password Route
# ----------------------
@auth.route('/forgot', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        username = request.form.get('username')
        user = User.query.filter_by(username=username).first()

        if not user:
            flash("Username not found", "danger")
            return redirect(url_for('auth.forgot_password'))

        token = os.urandom(24).hex()
        user.reset_token = token
        db.session.commit()

        # ✅ Redirect directly to reset page
        return redirect(url_for('auth.reset_password', token=token))

    return render_template('forgot.html')
# ----------------------
# Reset Password Route
# ----------------------
@auth.route('/reset/<token>', methods=['GET', 'POST'])
def reset_password(token):
    user = User.query.filter_by(reset_token=token).first()

    if not user:
        flash("Invalid or expired token", "danger")
        return redirect(url_for('auth.forgot_password'))

    if request.method == 'POST':
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        if password != confirm:
            flash("Passwords do not match", "danger")
            return redirect(url_for('auth.reset_password', token=token))

        salt = os.urandom(16).hex()
        hashed = hashlib.sha256((salt + password).encode()).hexdigest()

        user.password = hashed
        user.salt = salt
        user.reset_token = None
        db.session.commit()

        flash("Password reset successful. You can now log in.", "success")
        return redirect(url_for('auth.login_form'))

    return render_template('reset.html', token=token)