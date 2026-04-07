from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from config import get_config
from dotenv import load_dotenv
load_dotenv()


cfg = get_config()

app = Flask(__name__, static_folder = 'static')
app.config.from_object(cfg)

CORS(app, resources={
    r"/events": {"origins": "*"},  # SSE endpoint must allow browser connections
    r"/tasks*": {"origins": "*"}
})

# register blueprints
from app.models import db
db.init_app(app)

from app.routes.tasks import tasks_bp
from app.routes.events import events_bp
app.register_blueprint(tasks_bp)
app.register_blueprint(events_bp)

# serve the annotation UI at the root

@app.route('/')
def index():
    return send_from_directory('static', 'annotation_ui_see.html')

# serve any other static files (css, js, images)

@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'storage': 'minio', 'queue': 'redis'})

with app.app_context():
    db.create_all()

    # ensure MinIO bucket exists on startup

    from minio.minio_client import ensure_bucket
    ensure_bucket()
        
if __name__ == '__main__':
    app.run(host=cfg.HOST, port=cfg.PORT, debug=cfg.DEBUG)

