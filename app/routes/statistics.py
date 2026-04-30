from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app import db
from app.models import DonationRecord, DonationCenter, User, Appointment
from datetime import datetime, timedelta
from sqlalchemy import func, desc
from config import Config

statistics = Blueprint('statistics', __name__)

@statistics.route('/')
@login_required
def index():
    if not current_user.is_operator():
        flash('您没有权限访问此页面。', 'danger')
        return redirect(url_for('main.index'))
    
    today = datetime.now().date()
    month_start = today.replace(day=1)
    year_start = today.replace(month=1, day=1)
    
    total_donations = DonationRecord.query.count()
    total_volume = db.session.query(func.sum(DonationRecord.blood_volume)).scalar() or 0
    total_donors = User.query.count()
    
    today_donations = DonationRecord.query.filter(
        DonationRecord.donation_date == today
    ).count()
    
    month_donations = DonationRecord.query.filter(
        DonationRecord.donation_date >= month_start
    ).count()
    
    year_donations = DonationRecord.query.filter(
        DonationRecord.donation_date >= year_start
    ).count()
    
    blood_type_stats = db.session.query(
        DonationRecord.blood_type,
        func.count(DonationRecord.id).label('count'),
        func.sum(DonationRecord.blood_volume).label('volume')
    ).group_by(DonationRecord.blood_type).all()
    
    blood_type_data = {}
    for bt in Config.BLOOD_TYPES:
        blood_type_data[bt] = {'count': 0, 'volume': 0}
    
    for stat in blood_type_stats:
        if stat.blood_type in blood_type_data:
            blood_type_data[stat.blood_type] = {
                'count': stat.count or 0,
                'volume': stat.volume or 0
            }
    
    center_stats = db.session.query(
        DonationCenter.name,
        func.count(DonationRecord.id).label('count'),
        func.sum(DonationRecord.blood_volume).label('volume')
    ).join(DonationRecord).group_by(DonationCenter.id).all()
    
    monthly_stats = []
    for i in range(12):
        month_date = today - timedelta(days=i*30)
        month_start = month_date.replace(day=1)
        if i == 0:
            month_end = today
        else:
            next_month = month_start.replace(month=month_start.month % 12 + 1)
            month_end = next_month - timedelta(days=1)
        
        count = DonationRecord.query.filter(
            DonationRecord.donation_date >= month_start,
            DonationRecord.donation_date <= month_end
        ).count()
        
        monthly_stats.append({
            'month': month_start.strftime('%Y-%m'),
            'count': count
        })
    
    monthly_stats.reverse()
    
    recent_donations = DonationRecord.query.order_by(
        desc(DonationRecord.donation_date)
    ).limit(10).all()
    
    pending_appointments = Appointment.query.filter_by(
        status='pending'
    ).order_by(Appointment.appointment_date).limit(10).all()
    
    return render_template('statistics/index.html',
                         total_donations=total_donations,
                         total_volume=total_volume,
                         total_donors=total_donors,
                         today_donations=today_donations,
                         month_donations=month_donations,
                         year_donations=year_donations,
                         blood_type_data=blood_type_data,
                         center_stats=center_stats,
                         monthly_stats=monthly_stats,
                         recent_donations=recent_donations,
                         pending_appointments=pending_appointments)
