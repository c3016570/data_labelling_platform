import hashlib
from flask import Blueprint, request, jsonify
from app.models import LabelTask, db
from app.redis_client import r, cache_task_status, get_cached_task
from minio.minio_client import upload_file, get_presigned_url
from workers.label_tasks import auto_label_task
from config import get_config

cfg = get_config()
tasks_bp = Blueprint('tasks', __name__)

@tasks_bp.route('/tasks', methods = ['GET'])
def list_tasks():
    tasks = LabelTask.query.order_by(LabelTask.id.desc()).all()
    return jsonify([{
        'id': t.id, 'name': t.original_name,
        'status': t.status, 'label': t.label,
        'confidence': t.confidence
    } for t in tasks])

@tasks_bp.route('/tasks', methods=['POST'])
def create_task():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']

    # check dedup via Redis before uploading
    from hashlib import md5
    content = file.read()
    file_hash = md5(content).hexdigest()
    file.seek(0)

    existing_id = r.get(f"dedup:{file_hash}")
    if existing_id:
        return jsonify({
            'task_id': int(existing_id), 
            'deduplicated': True,
            '_hash': file_hash
        }), 200
    
    # upload to MinIO

    obj_name, file_hash = upload_file(file, file.filename)

    # save to PostgreSQL
    task = LabelTask(
        file_ref = obj_name, 
        original_name = file.filename,
        status = 'pending'
    )
    db.session.add(task)
    db.session.commit()

    # store dedup key in Redis
    r.setex(f"dedup:{file_hash}", cfg.CACHE_DEDUP_TTL, task.id)

    # queue Celery job
    auto_label_task.delay(task.id)

    return jsonify({'task_id': task.id, 'deduplicated': False}), 201

@tasks_bp.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):

    # Redis cache first
    cached = get_cached_task(task_id)
    if cached:
        cached['from_cache'] = True
        return jsonify(cached)
    
    task = LabelTask.query.get_or_404(task_id)
    data = {
        'id' : task.id,
        'name': task.original_name,
        'status' : task.status,
        'label' : task.label,
        'confidence' : task.confidence,
        'file_url' :get_presigned_url(task.file_ref) if task.file_ref else None,
        'from_cache': False
    }
    cache_task_status(task_id, data)
    return jsonify(data)

@tasks_bp.route('/tasks/<int:task_id>/label', methods=['PUT'])
def human_label(task_id):
    task = LabelTask.query.get_or_404(task_id)
    label = request.json.get('label','').strip()
    if not label:
        return jsonify({'error': 'Label cannot be empty'}), 400
    
    task.label = label
    task.status = 'human_reviewed'
    db.session.commit()

    # bust Redis cacheso next GET reflects new label
    r.delete(f"task:{task_id}")

    return jsonify({'status': 'updated', 'label': label})
