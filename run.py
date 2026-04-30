from app import create_app, db
from app.models import User, DonationCenter
from config import setup_logging
import logging

setup_logging()
logger = logging.getLogger(__name__)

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
        try:
            db.create_all()
            logger.info('数据库表创建完成')
            
            admin_count = User.query.filter_by(role='admin').count()
            
            if admin_count == 0:
                existing_admin = User.query.filter_by(username='admin').first()
                if not existing_admin:
                    admin = User(
                        username='admin',
                        email='admin@bloodbank.com',
                        role='admin',
                        real_name='系统管理员'
                    )
                    admin.set_password('admin123')
                    db.session.add(admin)
                    logger.info('创建默认管理员账户: admin')
            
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
                logger.info('创建默认献血点数据')
            
            db.session.commit()
            logger.info('数据库初始化完成！')
            print('数据库初始化完成！')
            print('默认管理员账号: admin / admin123')
            
        except Exception as e:
            db.session.rollback()
            logger.error(f'数据库初始化失败: {str(e)}')
            print(f'数据库初始化失败: {str(e)}')

if __name__ == '__main__':
    init_database()
    logger.info('启动Flask应用...')
    app.run(debug=True, host='0.0.0.0', port=5000)
