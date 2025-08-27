from flask import Blueprint, request, redirect, url_for, render_template, session
from models import db
from models.service_request import ServiceRequest
from models.audit_log import AuditLog
from models.user import User
from datetime import datetime

request_bp = Blueprint('request', __name__)

# ----------------------
# Citizen: Create Request
# ----------------------
@request_bp.route('/create', methods=['POST'])
def create_request():
    if session.get('role') != 'Citizen':
        return render_template('403.html'), 403

    service_type = request.form['service_type']
    description = request.form['description']
    fee_amount = request.form.get('fee_amount', 0)

    new_request = ServiceRequest(
        user_id=session['user_id'],
        service_type=service_type,
        description=description,
        fee_amount=fee_amount,
        status='Pending',
        created_at=datetime.utcnow()
    )
    db.session.add(new_request)
    db.session.commit()

    return redirect(url_for('dashboard.citizen_dashboard'))

# ----------------------
# Officer: Approve Request
# ----------------------
@request_bp.route('/approve/<int:id>', methods=['POST'])
def approve_request(id):
    if session.get('role') != 'Officer':
        return render_template('403.html'), 403

    note = request.form.get('note', '')
    req = ServiceRequest.query.get_or_404(id)

    req.status = 'Approved'
    req.officer_note = note
    db.session.commit()

    log = AuditLog(
        action='Approved Request',
        actor_id=session['user_id'],
        target_id=req.id,
        timestamp=datetime.utcnow()
    )
    db.session.add(log)
    db.session.commit()

    return redirect(url_for('dashboard.officer_dashboard'))

# ----------------------
# Officer: Reject Request
# ----------------------
@request_bp.route('/reject/<int:id>', methods=['POST'])
def reject_request(id):
    if session.get('role') != 'Officer':
        return render_template('403.html'), 403

    note = request.form.get('note', '')
    req = ServiceRequest.query.get_or_404(id)

    req.status = 'Rejected'
    req.officer_note = note
    db.session.commit()

    log = AuditLog(
        action='Rejected Request',
        actor_id=session['user_id'],
        target_id=req.id,
        timestamp=datetime.utcnow()
    )
    db.session.add(log)
    db.session.commit()

    return redirect(url_for('dashboard.officer_dashboard'))