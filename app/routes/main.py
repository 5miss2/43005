from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import DonationCenter, Appointment, DonationRecord
from datetime import datetime, timedelta

main = Blueprint('main', __name__)

@main.route('/')
@main.route('/index')
@login_required
def index():
    today = datetime.now().date()
    tomorrow = today + timedelta(days=1)
    
    stats = {
        'total_centers': DonationCenter.query.filter_by(is_active=True).count(),
        'today_appointments': Appointment.query.filter_by(
            appointment_date=today,
            status='pending'
        ).count(),
        'my_appointments': Appointment.query.filter_by(
            user_id=current_user.id,
            status='pending'
        ).count(),
        'my_donations': DonationRecord.query.filter_by(
            user_id=current_user.id
        ).count(),
    }
    
    recent_appointments = Appointment.query.filter_by(
        user_id=current_user.id
    ).order_by(Appointment.appointment_date.desc()).limit(5).all()
    
    recent_donations = DonationRecord.query.filter_by(
        user_id=current_user.id
    ).order_by(DonationRecord.donation_date.desc()).limit(5).all()
    
    return render_template('main/index.html', 
                         stats=stats,
                         recent_appointments=recent_appointments,
                         recent_donations=recent_donations)
