from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from app.utils.validators import (
    validate_username, validate_email, validate_password,
    validate_id_card, validate_phone, validate_blood_type,
    validate_gender, validate_birth_date
)
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'
        
        if not username or not password:
            flash('请输入用户名和密码。', 'danger')
            return redirect(url_for('auth.login'))
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            logger.info(f'用户 {username} 登录成功')
            flash('登录成功！', 'success')
            
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.index'))
        else:
            logger.warning(f'用户 {username} 登录失败')
            flash('用户名或密码错误。', 'danger')
    
    return render_template('auth/login.html')

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')
        real_name = request.form.get('real_name', '').strip()
        id_card = request.form.get('id_card', '').strip() or None
        phone = request.form.get('phone', '').strip() or None
        blood_type = request.form.get('blood_type') or None
        gender = request.form.get('gender') or None
        birth_date_str = request.form.get('birth_date') or None
        
        valid, error = validate_username(username)
        if not valid:
            flash(error, 'danger')
            return redirect(url_for('auth.register'))
        
        valid, error = validate_email(email)
        if not valid:
            flash(error, 'danger')
            return redirect(url_for('auth.register'))
        
        valid, error = validate_password(password)
        if not valid:
            flash(error, 'danger')
            return redirect(url_for('auth.register'))
        
        if password != password2:
            flash('两次输入的密码不一致。', 'danger')
            return redirect(url_for('auth.register'))
        
        if id_card:
            valid, error = validate_id_card(id_card)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.register'))
        
        if phone:
            valid, error = validate_phone(phone)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.register'))
        
        if blood_type:
            valid, error = validate_blood_type(blood_type)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.register'))
        
        if gender:
            valid, error = validate_gender(gender)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.register'))
        
        birth_date = None
        if birth_date_str:
            valid, error = validate_birth_date(birth_date_str)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.register'))
            try:
                birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在。', 'danger')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(email=email).first():
            flash('邮箱已被注册。', 'danger')
            return redirect(url_for('auth.register'))
        
        if id_card and User.query.filter_by(id_card=id_card).first():
            flash('身份证号已被注册。', 'danger')
            return redirect(url_for('auth.register'))
        
        user = User(
            username=username,
            email=email,
            real_name=real_name,
            id_card=id_card,
            phone=phone,
            blood_type=blood_type,
            gender=gender,
            birth_date=birth_date
        )
        
        user.set_password(password)
        
        admin_count = User.query.filter_by(role='admin').count()
        if admin_count == 0:
            user.role = 'admin'
            logger.info('首个用户自动设置为管理员')
        
        try:
            db.session.add(user)
            db.session.commit()
            logger.info(f'用户 {username} 注册成功')
            flash('注册成功！请登录。', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            logger.error(f'用户注册失败: {str(e)}')
            flash('注册失败，请稍后重试。', 'danger')
            return redirect(url_for('auth.register'))
    
    from config import Config
    return render_template('auth/register.html', blood_types=Config.BLOOD_TYPES)

@auth.route('/logout')
@login_required
def logout():
    logger.info(f'用户 {current_user.username} 退出登录')
    logout_user()
    flash('您已成功退出登录。', 'info')
    return redirect(url_for('auth.login'))

@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        real_name = request.form.get('real_name', '').strip()
        id_card = request.form.get('id_card', '').strip() or None
        phone = request.form.get('phone', '').strip() or None
        blood_type = request.form.get('blood_type') or None
        gender = request.form.get('gender') or None
        birth_date_str = request.form.get('birth_date') or None
        old_password = request.form.get('old_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        valid, error = validate_email(email)
        if not valid:
            flash(error, 'danger')
            return redirect(url_for('auth.profile'))
        
        if id_card:
            valid, error = validate_id_card(id_card)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.profile'))
        
        if phone:
            valid, error = validate_phone(phone)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.profile'))
        
        if blood_type:
            valid, error = validate_blood_type(blood_type)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.profile'))
        
        if gender:
            valid, error = validate_gender(gender)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.profile'))
        
        birth_date = None
        if birth_date_str:
            valid, error = validate_birth_date(birth_date_str)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.profile'))
            try:
                birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        existing_email = User.query.filter_by(email=email).first()
        if existing_email and existing_email.id != current_user.id:
            flash('该邮箱已被其他用户使用。', 'danger')
            return redirect(url_for('auth.profile'))
        
        if id_card:
            existing_id_card = User.query.filter_by(id_card=id_card).first()
            if existing_id_card and existing_id_card.id != current_user.id:
                flash('该身份证号已被其他用户使用。', 'danger')
                return redirect(url_for('auth.profile'))
        
        if new_password:
            if not old_password:
                flash('请输入旧密码以修改密码。', 'danger')
                return redirect(url_for('auth.profile'))
            
            if not current_user.check_password(old_password):
                flash('旧密码错误。', 'danger')
                return redirect(url_for('auth.profile'))
            
            valid, error = validate_password(new_password)
            if not valid:
                flash(error, 'danger')
                return redirect(url_for('auth.profile'))
            
            if new_password != confirm_password:
                flash('两次输入的新密码不一致。', 'danger')
                return redirect(url_for('auth.profile'))
            
            current_user.set_password(new_password)
            logger.info(f'用户 {current_user.username} 修改了密码')
            flash('密码已更新。', 'success')
        
        current_user.email = email
        current_user.real_name = real_name
        current_user.id_card = id_card
        current_user.phone = phone
        current_user.blood_type = blood_type
        current_user.gender = gender
        current_user.birth_date = birth_date
        
        try:
            db.session.commit()
            logger.info(f'用户 {current_user.username} 更新了个人资料')
            flash('个人信息已更新。', 'success')
        except Exception as e:
            db.session.rollback()
            logger.error(f'用户资料更新失败: {str(e)}')
            flash('更新失败，请稍后重试。', 'danger')
        
        return redirect(url_for('auth.profile'))
    
    from config import Config
    return render_template('auth/profile.html', blood_types=Config.BLOOD_TYPES)
