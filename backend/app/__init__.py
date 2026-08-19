from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
from .config import Config
from .extensions import db, jwt


def create_app():
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r'/api/*': {'origins': app.config['CORS_ORIGINS']}})
    from .routes.auth import bp as auth
    from .routes.admin import admin_bp as admin
    from .routes.products import products_bp as products
    from .routes.search import search_bp as search
    from .routes.summary import summary_bp as summary
    app.register_blueprint(auth, url_prefix='/api/auth')
    app.register_blueprint(admin, url_prefix='/api/admin')
    app.register_blueprint(products, url_prefix='/api/products')
    app.register_blueprint(search, url_prefix='/api/search')
    app.register_blueprint(summary, url_prefix='/api/products')

    @app.route('/')
    @app.route('/status')
    def status():
        return {"status": "running", "message": "E-commerce Product RAG Platform API is active"}

    with app.app_context():
        db.create_all()
    return app
