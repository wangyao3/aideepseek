import os
import hashlib
from datetime import datetime
from PIL import Image

IMAGES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "data", "images"
)
THUMBNAIL_SIZE = (120, 120)


def _ensure_dir():
    """确保图片目录存在"""
    os.makedirs(IMAGES_DIR, exist_ok=True)


def _get_filename(image_data):
    """根据图片内容生成唯一文件名"""
    content_hash = hashlib.md5(image_data).hexdigest()[:16]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{timestamp}_{content_hash}.png"


def save_image(image_data):
    """保存图片到本地，返回文件路径"""
    _ensure_dir()
    filename = _get_filename(image_data)
    filepath = os.path.join(IMAGES_DIR, filename)

    with open(filepath, "wb") as f:
        f.write(image_data)

    return filepath


def save_image_from_pil(pil_image):
    """从 PIL Image 对象保存图片"""
    _ensure_dir()
    import io
    buf = io.BytesIO()
    pil_image.save(buf, format="PNG")
    buf.seek(0)
    image_data = buf.read()
    return save_image(image_data)


def get_thumbnail_path(image_path):
    """获取缩略图路径（如不存在则生成）"""
    if not image_path or not os.path.exists(image_path):
        return None

    thumbnail_name = "thumb_" + os.path.basename(image_path)
    thumbnail_path = os.path.join(IMAGES_DIR, thumbnail_name)

    if not os.path.exists(thumbnail_path):
        try:
            img = Image.open(image_path)
            img.thumbnail(THUMBNAIL_SIZE, Image.LANCZOS)
            img.save(thumbnail_path, "PNG")
        except Exception:
            return image_path

    return thumbnail_path


def delete_image(image_path):
    """删除原图和缩略图"""
    if image_path and os.path.exists(image_path):
        os.remove(image_path)

    thumbnail_path = os.path.join(
        IMAGES_DIR, "thumb_" + os.path.basename(image_path)
    ) if image_path else None
    if thumbnail_path and os.path.exists(thumbnail_path):
        os.remove(thumbnail_path)


def clean_orphan_images(valid_paths):
    """清理数据库中不存在的孤儿图片"""
    _ensure_dir()
    valid_set = set(valid_paths)

    for filename in os.listdir(IMAGES_DIR):
        filepath = os.path.join(IMAGES_DIR, filename)
        if os.path.isfile(filepath) and filepath not in valid_set:
            try:
                os.remove(filepath)
            except Exception:
                pass
