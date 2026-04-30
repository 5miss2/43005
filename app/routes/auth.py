from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from datetime import datetime

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash('登录成功！', 'success')
            
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.index'))
        else:
            flash('用户名或密码错误。', 'danger')
    
    return render_template('auth/login.html')

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        password2 = request.form.get('password2')
        real_name = request.form.get('real_name')
        id_card = request.form.get('id_card')
        phone = request.form.get('phone')
        blood_type = request.form.get('blood_type')
        gender = request.form.get('gender')
        birth_date_str = request.form.get('birth_date')
        
        if password != password2:
            flash('两次输入的密码不一致。', 'danger')
            return redirect(url_for('auth.register'))
        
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
            gender=gender
        )
        
        if birth_date_str:
            try:
                user.birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        user.set_password(password)
        
        if not User.query.first():
            user.role = 'admin'
        
        db.session.add(user)
        db.session.commit()
        
        flash('注册成功！请登录。', 'success')
        return redirect(url_for('auth.login'))
    
    from config import Config
    return render_template('auth/register.html', blood_types=Config.BLOOD_TYPES)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('您已成功退出登录。', 'info')
    return redirect(url_for('auth.login'))

@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.email = request.form.get('email', current_user.email)
        current_user.real_name = request.form.get('real_name', current_user.real_name)
        current_user.id_card = request.form.get('id_card', current_user.id_card)
        current_user.phone = request.form.get('phone', current_user.phone)
        current_user.blood_type = request.form.get('blood_type', current_user.blood_type)
        current_user.gender = request.form.get('gender', current_user.gender)
        
        birth_date_str = request.form.get('birth_date')
        if birth_date_str:
            try:
                current_user.birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        password = request.form.get('password')
        if password:
            current_user.set_password(password)
            flash('密码已更新。', 'success')
        
        db.session.commit()
        flash('个人信息已更新。', 'success')
        return redirect(url_for('auth.profile'))
    
    from config import Config
    return render_template('auth/profile.html', blood_types=Config.BLOOD_TYPES)
