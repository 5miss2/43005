from app import create_app, db
from app.models import User, DonationCenter
from werkzeug.security import generate_password_hash
from datetime import datetime

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db, 
        'User': User, 
        'DonationCenter': DonationCenter
    }

def init_database():
    with app.app_context():
        db.create_all()
        
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@bloodbank.com',
                role='admin',
                real_name='系统管理员'
            )
            admin.set_password('admin123')
            db.session.add(admin)
        
        if DonationCenter.query.count() == 0:
            centers = [
                DonationCenter(
                    name='市中心血站',
                    address='市中区血液大道100号',
                    phone='010-12345678',
                    working_hours='周一至周日 8:00-18:00',
                    description='市中心主要献血点，设备齐全，环境舒适。'
                ),
                DonationCenter(
                    name='东区献血点',
                    address='东区健康路50号',
                    phone='010-87654321',
                    working_hours='周一至周六 9:00-17:00',
                    description='东区便民献血点，提供快捷献血服务。'
                ),
                DonationCenter(
                    name='西区流动献血车',
                    address='西区广场',
                    phone='010-11112222',
                    working_hours='周二、四、六 10:00-16:00',
                    description='流动献血车，方便市民就近献血。'
                )
            ]
            
            for center in centers:
                db.session.add(center)
        
        db.session.commit()
        print('数据库初始化完成！')
        print('默认管理员账号: admin / admin123')

if __name__ == '__main__':
    init_database()
    app.run(debug=True, host='0.0.0.0', port=5000)
