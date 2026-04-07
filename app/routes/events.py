from flask import Blueprint, Response, stream_with_context
from app.redis_client import r
import json

events_bp = Blueprint('events', __name__)

events_bp.route('/events')
def stream():
    def generate():
        pubsub = r.pubsub()
        pubsub.subscribe('task_updates')
        for message in pubsub.listen():
            if message['type'] == 'message':
                yield f"data: {message['data']}\n\n"
        return Response(
            stream_with_context(generate()),
            mimetype='text/event-stream',
            headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'}
        )
             