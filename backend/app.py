from flask import Flask, jsonify
from flask_cors import CORS
from .config import load_config_from_env
from .extensions import db, jwt, cache, mail
from .models.models import seed_admin_if_missing
from .routes.auth import auth_bp
from .routes.admin import admin_bp
from .routes.user import user_bp
from .scheduler import init_scheduler


def create_app() -> Flask:
	app = Flask(__name__, instance_relative_config=True, static_url_path='/static', static_folder='../frontend/src')
	CORS(app)

	load_config_from_env(app)

	db.init_app(app)
	jwt.init_app(app)
	cache.init_app(app)
	mail.init_app(app)

	with app.app_context():
		db.create_all()
		seed_admin_if_missing()
		init_scheduler(app)

	app.register_blueprint(auth_bp, url_prefix='/api/auth')
	app.register_blueprint(admin_bp, url_prefix='/api/admin')
	app.register_blueprint(user_bp, url_prefix='/api/user')

	@app.get('/api/health')
	def health():
		return jsonify({"status": "ok"})

	return app


if __name__ == '__main__':
	application = create_app()
	application.run(host='0.0.0.0', port=5050, debug=True)
