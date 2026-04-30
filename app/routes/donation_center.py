from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import DonationCenter, Appointment
from app.utils.validators import validate_phone
import logging

logger = logging.getLogger(__name__)

donation_center = Blueprint('donation_center', __name__)

@donation_center.route('/')
@login_required
def list():
    try:
        centers = DonationCenter.query.filter_by(is_active=True).order_by(DonationCenter.name).all()
        return render_template('donation_center/list.html', centers=centers)
    except Exception as e:
        logger.error(f'获取献血点列表失败: {str(e)}')
        flash('获取数据失败，请稍后重试。', 'danger')
        return redirect(url_for('main.index'))

@donation_center.route('/all')
@login_required
def all_centers():
    if not current_user.is_operator():
        flash('您没有权限访问此页面。', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        centers = DonationCenter.query.order_by(DonationCenter.name).all()
        return render_template('donation_center/all.html', centers=centers)
    except Exception as e:
        logger.error(f'获取所有献血点失败: {str(e)}')
        flash('获取数据失败，请稍后重试。', 'danger')
        return redirect(url_for('main.index'))

@donation_center.route('/<int:id>')
@login_required
def detail(id):
    try:
        center = DonationCenter.query.get_or_404(id)
        return render_template('donation_center/detail.html', center=center)
    except Exception as e:
        logger.error(f'获取献血点详情失败: {str(e)}')
        flash('获取数据失败，请稍后重试。', 'danger')
        return redirect(url_for('donation_center.list'))

@donation_center.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('donation_center.list'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        address = request.form.get('address', '').strip()
        phone = request.form.get('phone', '').strip() or None
        working_hours = request.form.get('working_hours', '').strip() or None
        description = request.form.get('description', '').strip() or None
        
        if not name or not address:
            flash('请填写必要信息。', 'danger')
            return redirect(url_for('donation_center.create'))
        
        if len(name) > 100:
            flash('献血点名称不能超过100个字符。', 'danger')
            return redirect(url_for('donation_center.create'))
        
        if len(address) > 200:
            flash('地址不能超过200个字符。', 'danger')
            return redirect(url_for('donation_center.create'))
        
        if phone:
            valid, error = validate_phone(phone)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('donation_center.create'))
        
        try:
            center = DonationCenter(
                name=name,
                address=address,
                phone=phone,
                working_hours=working_hours,
                description=description
            )
            
            db.session.add(center)
            db.session.commit()
            
            logger.info(f'创建献血点成功: {name}')
            flash('献血点创建成功！', 'success')
            return redirect(url_for('donation_center.detail', id=center.id))
            
        except Exception as e:
            db.session.rollback()
            logger.error(f'创建献血点失败: {str(e)}')
            flash('创建失败，请稍后重试。', 'danger')
            return redirect(url_for('donation_center.create'))
    
    return render_template('donation_center/form.html', center=None)

@donation_center.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('donation_center.list'))
    
    try:
        center = DonationCenter.query.get_or_404(id)
    except Exception as e:
        logger.error(f'获取献血点失败: {str(e)}')
        flash('获取数据失败，请稍后重试。', 'danger')
        return redirect(url_for('donation_center.all_centers'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        address = request.form.get('address', '').strip()
        phone = request.form.get('phone', '').strip() or None
        working_hours = request.form.get('working_hours', '').strip() or None
        description = request.form.get('description', '').strip() or None
        
        if not name or not address:
            flash('请填写必要信息。', 'danger')
            return redirect(url_for('donation_center.edit', id=id))
        
        if len(name) > 100:
            flash('献血点名称不能超过100个字符。', 'danger')
            return redirect(url_for('donation_center.edit', id=id))
        
        if len(address) > 200:
            flash('地址不能超过200个字符。', 'danger')
            return redirect(url_for('donation_center.edit', id=id))
        
        if phone:
            valid, error = validate_phone(phone)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('donation_center.edit', id=id))
        
        try:
            center.name = name
            center.address = address
            center.phone = phone
            center.working_hours = working_hours
            center.description = description
            
            db.session.commit()
            
            logger.info(f'更新献血点成功: {center.id}')
            flash('献血点信息已更新。', 'success')
            return redirect(url_for('donation_center.detail', id=center.id))
            
        except Exception as e:
            db.session.rollback()
            logger.error(f'更新献血点失败: {str(e)}')
            flash('更新失败，请稍后重试。', 'danger')
            return redirect(url_for('donation_center.edit', id=id))
    
    return render_template('donation_center/form.html', center=center)

@donation_center.route('/<int:id>/toggle', methods=['POST'])
@login_required
def toggle_active(id):
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('donation_center.list'))
    
    try:
        center = DonationCenter.query.get_or_404(id)
        center.is_active = not center.is_active
        db.session.commit()
        
        status = '启用' if center.is_active else '停用'
        logger.info(f'献血点 {center.id} 已{status}')
        flash(f'献血点已{status}。', 'success')
        
        return redirect(url_for('donation_center.all_centers'))
        
    except Exception as e:
        db.session.rollback()
        logger.error(f'切换献血点状态失败: {str(e)}')
        flash('操作失败，请稍后重试。', 'danger')
        return redirect(url_for('donation_center.all_centers'))
