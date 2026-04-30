from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import DonationCenter, Appointment

donation_center = Blueprint('donation_center', __name__)

@donation_center.route('/')
@login_required
def list():
    centers = DonationCenter.query.filter_by(is_active=True).order_by(DonationCenter.name).all()
    return render_template('donation_center/list.html', centers=centers)

@donation_center.route('/all')
@login_required
def all_centers():
    if not current_user.is_operator():
        flash('您没有权限访问此页面。', 'danger')
        return redirect(url_for('main.index'))
    
    centers = DonationCenter.query.order_by(DonationCenter.name).all()
    return render_template('donation_center/all.html', centers=centers)

@donation_center.route('/<int:id>')
@login_required
def detail(id):
    center = DonationCenter.query.get_or_404(id)
    return render_template('donation_center/detail.html', center=center)

@donation_center.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('donation_center.list'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        address = request.form.get('address')
        phone = request.form.get('phone')
        working_hours = request.form.get('working_hours')
        description = request.form.get('description')
        
        if not name or not address:
            flash('请填写必要信息。', 'danger')
            return redirect(url_for('donation_center.create'))
        
        center = DonationCenter(
            name=name,
            address=address,
            phone=phone,
            working_hours=working_hours,
            description=description
        )
        
        db.session.add(center)
        db.session.commit()
        
        flash('献血点创建成功！', 'success')
        return redirect(url_for('donation_center.detail', id=center.id))
    
    return render_template('donation_center/form.html', center=None)

@donation_center.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('donation_center.list'))
    
    center = DonationCenter.query.get_or_404(id)
    
    if request.method == 'POST':
        center.name = request.form.get('name', center.name)
        center.address = request.form.get('address', center.address)
        center.phone = request.form.get('phone', center.phone)
        center.working_hours = request.form.get('working_hours', center.working_hours)
        center.description = request.form.get('description', center.description)
        
        db.session.commit()
        
        flash('献血点信息已更新。', 'success')
        return redirect(url_for('donation_center.detail', id=center.id))
    
    return render_template('donation_center/form.html', center=center)

@donation_center.route('/<int:id>/toggle', methods=['POST'])
@login_required
def toggle_active(id):
    if not current_user.is_operator():
        flash('您没有权限执行此操作。', 'danger')
        return redirect(url_for('donation_center.list'))
    
    center = DonationCenter.query.get_or_404(id)
    center.is_active = not center.is_active
    db.session.commit()
    
    status = '启用' if center.is_active else '停用'
    flash(f'献血点已{status}。', 'success')
    
    return redirect(url_for('donation_center.all_centers'))
