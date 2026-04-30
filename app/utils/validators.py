import re
from datetime import datetime, timedelta

def validate_username(username):
    if not username or len(username) < 3:
        return False, '用户名至少需要3个字符'
    if len(username) > 64:
        return False, '用户名不能超过64个字符'
    if not re.match(r'^[a-zA-Z0-9_\u4e00-\u9fa5]+$', username):
        return False, '用户名只能包含字母、数字、下划线和中文'
    return True, None

def validate_email(email):
    if not email:
        return False, '邮箱不能为空'
    if len(email) > 120:
        return False, '邮箱不能超过120个字符'
    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    if not re.match(email_regex, email):
        return False, '请输入有效的邮箱地址'
    return True, None

def validate_password(password):
    if not password:
        return False, '密码不能为空'
    if len(password) < 6:
        return False, '密码至少需要6个字符'
    if len(password) > 128:
        return False, '密码不能超过128个字符'
    if password.isdigit():
        return False, '密码不能全是数字'
    return True, None

def validate_id_card(id_card):
    if not id_card:
        return True, None
    if len(id_card) != 18:
        return False, '身份证号必须是18位'
    if not re.match(r'^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$', id_card):
        return False, '请输入有效的身份证号'
    return True, None

def validate_phone(phone):
    if not phone:
        return True, None
    if not re.match(r'^1[3-9]\d{9}$', phone):
        return False, '请输入有效的手机号码'
    return True, None

def validate_blood_type(blood_type):
    if not blood_type:
        return True, None
    valid_types = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
    if blood_type not in valid_types:
        return False, '请选择有效的血型'
    return True, None

def validate_gender(gender):
    if not gender:
        return True, None
    if gender not in ['男', '女']:
        return False, '请选择有效的性别'
    return True, None

def validate_date(date_str):
    if not date_str:
        return True, None, None
    try:
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
        return True, date, None
    except ValueError:
        return False, None, '请输入有效的日期格式（YYYY-MM-DD）'

def validate_birth_date(birth_date):
    if not birth_date:
        return True, None
    valid, date, error = validate_date(birth_date)
    if not valid:
        return False, error
    
    today = datetime.now().date()
    if date > today:
        return False, '出生日期不能是未来日期'
    
    age = today.year - date.year
    if today.month < date.month or (today.month == date.month and today.day < date.day):
        age -= 1
    
    if age < 18:
        return False, '献血者年龄必须年满18岁'
    if age > 60:
        return False, '献血者年龄不能超过60岁'
    
    return True, None

def validate_blood_volume(volume):
    if volume is None:
        return True, None
    try:
        volume = int(volume)
    except (TypeError, ValueError):
        return False, '请输入有效的献血量'
    
    if volume not in [200, 300, 400]:
        return False, '献血量只能是200、300或400毫升'
    return True, None

def validate_appointment_date(date_str):
    valid, date, error = validate_date(date_str)
    if not valid:
        return False, None, error
    
    today = datetime.now().date()
    if date < today:
        return False, None, '预约日期不能是过去的日期'
    
    max_date = today + timedelta(days=30)
    if date > max_date:
        return False, None, '预约日期不能超过30天'
    
    return True, date, None

def validate_time_slot(time_slot, valid_slots):
    if not time_slot:
        return False, '请选择预约时段'
    
    slot_values = [s[0] for s in valid_slots]
    if time_slot not in slot_values:
        return False, '请选择有效的预约时段'
    
    return True, None

def validate_positive_number(value, field_name='数值', min_val=0, max_val=None):
    if value is None or value == '':
        return True, None
    try:
        num = float(value)
        if num < min_val:
            return False, f'{field_name}不能小于{min_val}'
        if max_val is not None and num > max_val:
            return False, f'{field_name}不能大于{max_val}'
        return True, None
    except (TypeError, ValueError):
        return False, f'请输入有效的{field_name}'

def validate_pulse(pulse):
    if pulse is None or pulse == '':
        return True, None
    return validate_positive_number(pulse, '脉搏', 40, 180)

def validate_temperature(temp):
    if temp is None or temp == '':
        return True, None
    return validate_positive_number(temp, '体温', 35, 42)

def validate_hemoglobin(hemo):
    if hemo is None or hemo == '':
        return True, None
    return validate_positive_number(hemo, '血红蛋白', 100, 180)

def validate_weight(weight):
    if weight is None or weight == '':
        return True, None
    return validate_positive_number(weight, '体重', 30, 200)
