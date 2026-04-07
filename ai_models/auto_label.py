import torch
from transformers import pipeline
from config import get_config

cfg = get_config()

# load once at startup - not per request

torch.set_num_threads(4)     # use all 4 cores on your i3

_image_classifier = None
_text_classifier = None

def _get_image_classifier():
    global _image_classifier
    if _image_classifier is None:
        _image_classifier = pipeline(
            "image-classification",
            model = cfg.IMAGE_MODEL,
            device = cfg.AI_DEVICE            # -1 = CPU
        )

    return _image_classifier

def _get_text_classifier():
    global _text_classifier
    if _text_classifier is None:
        _text_classifier = pipeline(
            "text-classification",
            model=cfg.TEXT_MODEL,
            device=cfg.AI_DEVICE
        )

    return _text_classifier

def predict_label(file_bytes, filename=''):
    """Route to image or text model based on file extension."""

    ext = filename.rsplit('.',1)[-1].lower() if '.' in filename else ''

    if ext in ('jpg','jpeg','png','gif','webp'):
        return _predict_image(file_bytes)
    elif ext in ('txt', 'csv', 'json'):
        return _predict_text(file_bytes)
    else:
        # try image first, fall back to text

        try:
            return _predict_image(file_bytes)
        except Exception:
            return _predict_text(file_bytes)
        

def _predict_image(file_bytes):
    from PIL import Image
    import io
    img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    classifier =_get_image_classifier()
    results = classifier(img)
    top = results[0]
    return top['label'], round(top['score'], 3)

def _predict_text(file_bytes):
    text = file_bytes.decode('utf-8', errors='ignore')[:512]   # cap at 512 chars
    classifier = _get_text_classifier()
    results = classifier(text)
    top = results[0]
    return top['label'], round(top['score'], 3)