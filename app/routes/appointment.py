from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Appointment, DonationCenter
from app.utils.validators import validate_time_slot, validate_appointment_date
from datetime import datetime, timedelta
from config import Config
import logging

logger = logging.getLogger(__name__)

appointment = Blueprint('appointment', __name__)

@appointment.route('/')
@login_required
def list():
    try:
        if current_user.is_operator():
            appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
        else:
            appointments = Appointment.query.filter_by(
                user_id=current_user.id
            ).order_by(Appointment.appointment_date.desc()).all()
        
        return render_template('appointment/list.html', appointments=appointments)
    except Exception as e:
        logger.error(f'获取预约列表失败: {str(e)}')
        flash('获取数据失败，请稍后重试。', 'danger')
        return redirect(url_for('main.index'))

@appointment.route('/my')
@login_required
def my_appointments():
    try:
        appointments = Appointment.query.filter_by(
            user_id=current_user.id
        ).order_by(Appointment.appointment_date.desc()).all()
        
        return render_template('appointment/my.html', appointments=appointments)
    except Exception as e:
        logger.error(f'获取我的预约失败: {str(e)}')
        flash('获取数据失败，请稍后重试。', 'danger')
        return redirect(url_for('main.index'))

@appointment.route('/<int:id>')
@login_required
def detail(id):
    try:
        appointment_obj = Appointment.query.get_or_404(id)
        
        if not current_user.is_operator() and appointment_obj.user_id != current_user.id:
            flash('您没有权限查看此预约。', 'danger')
            return redirect(url_for('appointment.my_appointments'))
        
        return render_template('appointment/detail.html', appointment=appointment_obj)
    except Exception as e:
        logger.error(f'获取预约详情失败: {str(e)}')
        flash('获取数据失败，请稍后重试。', 'danger')
        return redirect(url_for('appointment.my_appointments'))

@appointment.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        center_id = request.form.get('center_id')
        appointment_date_str = request.form.get('appointment_date')
        time_slot = request.form.get('time_slot')
        
        if not center_id or not appointment_date_str or not time_slot:
            flash('请填写完整的预约信息。', 'danger')
            return redirect(url_for('appointment.create'))
        
        try:
            center_id = int(center_id)
        except (TypeError, ValueError):
            flash('请选择有效的献血点。', 'danger')
            return redirect(url_for('appointment.create'))
        
        center = DonationCenter.query.get(center_id)
        if not center or not center.is_active:
            flash('所选献血点不存在或已停用。', 'danger')
            return redirect(url_for('appointment.create'))
        
        valid, appointment_date, error = validate_appointment_date(appointment_date_str)
        if not valid:
            flash(error, 'danger')
            return redirect(url_for('appointment.create'))
        
        valid, error = validate_time_slot(time_slot, Config.TIME_SLOTS)
        if not valid:
            flash(error, 'danger')
            return redirect(url_for('appointment.create'))
        
        try:
            existing = Appointment.query.filter_by(
                user_id=current_user.id,
                appointment_date=appointment_date,
                status='pending'
            ).first()
            
            if existing:
                flash('您已经预约了该日期的时间段。', 'danger')
                return redirect(url_for('appointment.create'))
            
            existing_slot = Appointment.query.filter_by(
                center_id=center_id,
                appointment_date=appointment_date,
                time_slot=time_slot,
                status='pending'
            ).count()
            
            if existing_slot >= Config.MAX_SLOTS_PER_TIME:
                flash('该时段预约已满，请选择其他时段。', 'danger')
                return redirect(url_for('appointment.create'))
            
            appointment_obj = Appointment(
                user_id=current_user.id,
                center_id=center_id,
                appointment_date=appointment_date,
                time_slot=time_slot
            )
            
            db.session.add(appointment_obj)
            db.session.commit()
            
            logger.info(f'用户 {current_user.username} 创建预约成功: ID {appointment_obj.id}')
            flash('预约成功！', 'success')
            return redirect(url_for('appointment.detail', id=appointment_obj.id))
            
        except Exception as e:
            db.session.rollback()
            logger.error(f'创建预约失败: {str(e)}')
            flash('预约失败，请稍后重试。', 'danger')
            return redirect(url_for('appointment.create'))
    
    try:
        centers = DonationCenter.query.filter_by(is_active=True).order_by(DonationCenter.name).all()
        today = datetime.now().date()
        date_options = []
        for i in range(7):
            date = today + timedelta(days=i)
            date_options.append(date)
        
        return render_template('appointment/form.html', 
                             centers=centers,
                             time_slots=Config.TIME_SLOTS,
                             date_options=date_options,
                             appointment=None)
    except Exception as e:
        logger.error(f'加载预约表单失败: {str(e)}')
        flash('加载页面失败，请稍后重试。', 'danger')
        return redirect(url_for('main.index'))

@appointment.route('/<int:id>/cancel', methods=['POST'])
@login_required
def cancel(id):
    try:
        appointment_obj = Appointment.query.get_or_404(id)
        
        if not current_user.is_operator() and appointment_obj.user_id != current_user.id:
            flash('您没有权限取消此预约。', 'danger')
            return redirect(url_for('appointment.my_appointments'))
        
        if appointment_obj.status != 'pending':
            flash('此预约无法取消。', 'danger')
            return redirect(url_for('appointment.detail', id=id))
        
        appointment_obj.status = 'cancelled'
        db.session.commit()
        
        logger.info(f'预约 {id} 已取消')
        flash('预约已取消。', 'info')
        return redirect(url_for('appointment.my_appointments'))
        
    except Exception as e:
        db.session.rollback()
        logger.error(f'取消预约失败: {str(e)}')
        flash('取消失败，请稍后重试。', 'danger')
        return redirect(url_for('appointment.detail', id=id))

@appointment.route('/<int:id>/complete', methods=['POST'])
@login_required
def complete(id):
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('appointment.list'))
    
    try:
        appointment_obj = Appointment.query.get_or_404(id)
        
        if appointment_obj.status != 'pending':
            flash('此预约状态不正确。', 'danger')
            return redirect(url_for('appointment.detail', id=id))
        
        appointment_obj.status = 'completed'
        db.session.commit()
        
        logger.info(f'预约 {id} 已标记为完成')
        flash('预约已完成。', 'success')
        return redirect(url_for('appointment.detail', id=id))
        
    except Exception as e:
        db.session.rollback()
        logger.error(f'完成预约失败: {str(e)}')
        flash('操作失败，请稍后重试。', 'danger')
        return redirect(url_for('appointment.detail', id=id))
