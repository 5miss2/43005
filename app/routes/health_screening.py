from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import HealthScreening, DonationRecord
from datetime import datetime

health_screening = Blueprint('health_screening', __name__)

@health_screening.route('/')
@login_required
def list():
    if current_user.is_operator():
        screenings = HealthScreening.query.order_by(HealthScreening.screening_date.desc()).all()
    else:
        screenings = HealthScreening.query.filter_by(
            user_id=current_user.id
        ).order_by(HealthScreening.screening_date.desc()).all()
    
    return render_template('health_screening/list.html', screenings=screenings)

@health_screening.route('/my')
@login_required
def my_screenings():
    screenings = HealthScreening.query.filter_by(
        user_id=current_user.id
    ).order_by(HealthScreening.screening_date.desc()).all()
    
    return render_template('health_screening/my.html', screenings=screenings)

@health_screening.route('/<int:id>')
@login_required
def detail(id):
    screening = HealthScreening.query.get_or_404(id)
    
    if not current_user.is_operator() and screening.user_id != current_user.id:
        flash('您没有权限查看此筛查记录。', 'danger')
        return redirect(url_for('health_screening.my_screenings'))
    
    return render_template('health_screening/detail.html', screening=screening)

@health_screening.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        user_id = request.form.get('user_id')
        screening_date_str = request.form.get('screening_date')
        
        if not user_id or not screening_date_str:
            flash('请填写必要信息。', 'danger')
            return redirect(url_for('health_screening.create'))
        
        try:
            screening_date = datetime.strptime(screening_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('日期格式不正确。', 'danger')
            return redirect(url_for('health_screening.create'))
        
        screening = HealthScreening(
            user_id=user_id,
            screening_date=screening_date,
            blood_pressure=request.form.get('blood_pressure'),
            pulse=int(request.form.get('pulse')) if request.form.get('pulse') else None,
            temperature=float(request.form.get('temperature')) if request.form.get('temperature') else None,
            hemoglobin=float(request.form.get('hemoglobin')) if request.form.get('hemoglobin') else None,
            weight=float(request.form.get('weight')) if request.form.get('weight') else None,
            has_infectious_disease=request.form.get('has_infectious_disease') == 'on',
            has_chronic_disease=request.form.get('has_chronic_disease') == 'on',
            recent_surgery=request.form.get('recent_surgery') == 'on',
            recent_vaccination=request.form.get('recent_vaccination') == 'on',
            pregnancy=request.form.get('pregnancy') == 'on',
            additional_notes=request.form.get('additional_notes'),
            result=request.form.get('result', 'pending')
        )
        
        db.session.add(screening)
        db.session.commit()
        
        flash('健康筛查记录创建成功！', 'success')
        return redirect(url_for('health_screening.detail', id=screening.id))
    
    from app.models import User
    users = User.query.order_by(User.real_name).all()
    return render_template('health_screening/form.html', screening=None, users=users)

@health_screening.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('main.index'))
    
    screening = HealthScreening.query.get_or_404(id)
    
    if request.method == 'POST':
        screening.blood_pressure = request.form.get('blood_pressure', screening.blood_pressure)
        screening.pulse = int(request.form.get('pulse')) if request.form.get('pulse') else screening.pulse
        screening.temperature = float(request.form.get('temperature')) if request.form.get('temperature') else screening.temperature
        screening.hemoglobin = float(request.form.get('hemoglobin')) if request.form.get('hemoglobin') else screening.hemoglobin
        screening.weight = float(request.form.get('weight')) if request.form.get('weight') else screening.weight
        
        screening.has_infectious_disease = request.form.get('has_infectious_disease') == 'on'
        screening.has_chronic_disease = request.form.get('has_chronic_disease') == 'on'
        screening.recent_surgery = request.form.get('recent_surgery') == 'on'
        screening.recent_vaccination = request.form.get('recent_vaccination') == 'on'
        screening.pregnancy = request.form.get('pregnancy') == 'on'
        
        screening.additional_notes = request.form.get('additional_notes', screening.additional_notes)
        screening.result = request.form.get('result', screening.result)
        
        db.session.commit()
        
        flash('健康筛查记录已更新。', 'success')
        return redirect(url_for('health_screening.detail', id=screening.id))
    
    from app.models import User
    users = User.query.order_by(User.real_name).all()
    return render_template('health_screening/form.html', screening=screening, users=users)
