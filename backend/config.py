import os
from dotenv import load_dotenv


def load_config_from_env(app):
	load_dotenv()
	app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
	db_path = os.getenv('DATABASE_PATH', os.path.join(app.instance_path, 'app.sqlite'))
	os.makedirs(os.path.dirname(db_path), exist_ok=True)
	app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
	app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

	app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'dev-jwt-secret')
	app.config['JWT_ACCESS_TOKEN_EXPIRES'] = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', '3600'))
	app.config['JWT_REFRESH_TOKEN_EXPIRES'] = int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', '2592000'))

	redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
	app.config['CACHE_TYPE'] = 'RedisCache'
	app.config['CACHE_REDIS_URL'] = redis_url
	app.config['CACHE_DEFAULT_TIMEOUT'] = int(os.getenv('CACHE_DEFAULT_TIMEOUT', '300'))

	app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'localhost')
	app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', '1025'))
	app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'False').lower() == 'true'
	app.config['MAIL_USE_SSL'] = os.getenv('MAIL_USE_SSL', 'False').lower() == 'true'
	app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME', None)
	app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD', None)
	app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER', 'noreply@parkingapp.local')

	app.config['ADMIN_DEFAULT_USERNAME'] = os.getenv('ADMIN_DEFAULT_USERNAME', 'admin')
	app.config['ADMIN_DEFAULT_PASSWORD'] = os.getenv('ADMIN_DEFAULT_PASSWORD', 'admin123')
	app.config['ADMIN_DEFAULT_EMAIL'] = os.getenv('ADMIN_DEFAULT_EMAIL', 'admin@example.com')

