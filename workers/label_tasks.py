import json
from celery import Celery
from config import get_config
from ai_models.auto_label import predict_label
from minio.minio_client import get_file
from app.models import LabelTask, db
from app.redis_client import r

cfg = get_config()
celery = Celery('tasks', broker=cfg.CELERY_BROKER_URL)

@celery.task(bind=True, max_retries=3)
def auto_label_task(self, task_id):
    try:
        # import here to avoid circular imports
        from run import app
        from app.models import LabelTask, db

        with app.app_context():
            task = LabelTask.query.get(task_id)
            if not task:
                return 
            
            # update status to running
            task.status = 'running'
            db.session.commit()

            # fetch file from MinIO
            file_bytes = get_file(task.file_ref)

            # run AI model
            label, confidence = predict_label(
                file_bytes,
                filename=task.original_name
            )
            
            # save result to PostgreSQL
            task.label = label
            task.confidence = confidence
            task.status = 'auto_labeled'
            db.session.commit()

            # write to Redis cache
            payload = json.dumps({
                'task_id': task_id, 
                'label': label,
                'confidence': confidence,
                'status': 'auto_labeled'
            })


            r.setex(f"task:{task_id}", cfg.CACHE_TASK_TTL, payload)

            # publish to SSE channel
            r.publish(cfg.REDIS_CHANNEL, payload)

    except Exception as exc:
        raise self.retry(exc=exc, countdown=5)

        
