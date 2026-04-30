from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import DonationRecord, DonationCenter, Appointment, HealthScreening
from datetime import datetime
from config import Config

donation_record = Blueprint('donation_record', __name__)

@donation_record.route('/')
@login_required
def list():
    if current_user.is_operator():
        records = DonationRecord.query.order_by(DonationRecord.donation_date.desc()).all()
    else:
        records = DonationRecord.query.filter_by(
            user_id=current_user.id
        ).order_by(DonationRecord.donation_date.desc()).all()
    
    return render_template('donation_record/list.html', records=records)

@donation_record.route('/my')
@login_required
def my_records():
    records = DonationRecord.query.filter_by(
        user_id=current_user.id
    ).order_by(DonationRecord.donation_date.desc()).all()
    
    return render_template('donation_record/my.html', records=records)

@donation_record.route('/<int:id>')
@login_required
def detail(id):
    record = DonationRecord.query.get_or_404(id)
    
    if not current_user.is_operator() and record.user_id != current_user.id:
        flash('您没有权限查看此献血记录。', 'danger')
        return redirect(url_for('donation_record.my_records'))
    
    return render_template('donation_record/detail.html', record=record)

@donation_record.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        user_id = request.form.get('user_id')
        center_id = request.form.get('center_id')
        appointment_id = request.form.get('appointment_id') or None
        screening_id = request.form.get('screening_id') or None
        
        donation_date_str = request.form.get('donation_date')
        blood_type = request.form.get('blood_type')
        blood_volume = request.form.get('blood_volume')
        
        if not user_id or not center_id or not donation_date_str or not blood_type:
            flash('请填写必要信息。', 'danger')
            return redirect(url_for('donation_record.create'))
        
        try:
            donation_date = datetime.strptime(donation_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('日期格式不正确。', 'danger')
            return redirect(url_for('donation_record.create'))
        
        record = DonationRecord(
            user_id=user_id,
            center_id=center_id,
            appointment_id=appointment_id,
            screening_id=screening_id,
            donation_date=donation_date,
            blood_type=blood_type,
            blood_volume=int(blood_volume) if blood_volume else 400,
            blood_pressure=request.form.get('blood_pressure'),
            pulse=int(request.form.get('pulse')) if request.form.get('pulse') else None,
            hemoglobin=float(request.form.get('hemoglobin')) if request.form.get('hemoglobin') else None,
            donation_type=request.form.get('donation_type', 'whole_blood'),
            status=request.form.get('status', 'completed')
        )
        
        db.session.add(record)
        db.session.commit()
        
        flash('献血记录创建成功！', 'success')
        return redirect(url_for('donation_record.detail', id=record.id))
    
    from app.models import User
    users = User.query.order_by(User.real_name).all()
    centers = DonationCenter.query.filter_by(is_active=True).order_by(DonationCenter.name).all()
    appointments = Appointment.query.filter_by(status='pending').order_by(Appointment.appointment_date.desc()).all()
    screenings = HealthScreening.query.filter_by(result='pending').order_by(HealthScreening.screening_date.desc()).all()
    
    return render_template('donation_record/form.html', 
                         record=None,
                         users=users,
                         centers=centers,
                         appointments=appointments,
                         screenings=screenings,
                         blood_types=Config.BLOOD_TYPES)

@donation_record.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('main.index'))
    
    record = DonationRecord.query.get_or_404(id)
    
    if request.method == 'POST':
        record.center_id = request.form.get('center_id', record.center_id)
        record.blood_type = request.form.get('blood_type', record.blood_type)
        record.blood_volume = int(request.form.get('blood_volume')) if request.form.get('blood_volume') else record.blood_volume
        record.blood_pressure = request.form.get('blood_pressure', record.blood_pressure)
        record.pulse = int(request.form.get('pulse')) if request.form.get('pulse') else record.pulse
        record.hemoglobin = float(request.form.get('hemoglobin')) if request.form.get('hemoglobin') else record.hemoglobin
        record.donation_type = request.form.get('donation_type', record.donation_type)
        record.status = request.form.get('status', record.status)
        
        db.session.commit()
        
        flash('献血记录已更新。', 'success')
        return redirect(url_for('donation_record.detail', id=record.id))
    
    from app.models import User
    users = User.query.order_by(User.real_name).all()
    centers = DonationCenter.query.filter_by(is_active=True).order_by(DonationCenter.name).all()
    
    return render_template('donation_record/form.html', 
                         record=record,
                         users=users,
                         centers=centers,
                         appointments=[],
                         screenings=[],
                         blood_types=Config.BLOOD_TYPES)
