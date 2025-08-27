from flask import Blueprint, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.rbac import role_required
from models.user import User
from models.role import Role
from models.service_request import ServiceRequest
from models import db

dashboard = Blueprint('dashboard', __name__)

# ----------------------
# Citizen Dashboard
# ----------------------
@dashboard.route('/citizen')
@jwt_required()
@role_required('Citizen')
def citizen_dashboard():
    user_id = get_jwt_identity()
    requests = ServiceRequest.query.filter_by(user_id=user_id).all()
    return render_template('citizen_dashboard.html', requests=requests)

# ----------------------
# Officer Dashboard
# ----------------------
@dashboard.route('/officer')
@jwt_required()
@role_required('Officer')
def officer_dashboard():
    requests = ServiceRequest.query.order_by(ServiceRequest.created_at.desc()).all()
    return render_template('officer_dashboard.html', requests=requests)

# ----------------------
# Admin Dashboard
# ----------------------
@dashboard.route('/admin')
@jwt_required()
@role_required('Admin')
def admin_dashboard():
    users = User.query.all()
    roles = Role.query.all()
    return render_template('admin_dashboard.html', users=users, roles=roles)