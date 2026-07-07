import sqlite3
import os
from datetime import datetime, timedelta


DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "clipboard.db")


def get_db_connection():
    """获取数据库连接"""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_database():
    """初始化数据库，创建表"""
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS clipboard_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content_type TEXT NOT NULL CHECK(content_type IN ('text', 'image')),
            content_text TEXT,
            image_path TEXT,
            is_pinned INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_created_at
        ON clipboard_items(created_at DESC)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_is_pinned
        ON clipboard_items(is_pinned DESC)
    """)
    conn.commit()
    conn.close()


def add_item(content_type, content_text=None, image_path=None):
    """添加一条剪贴板记录（文本内容已存在时更新时间戳而非重复插入）"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db_connection()

    if content_type == "text" and content_text:
        existing = conn.execute(
            "SELECT id FROM clipboard_items WHERE content_type = 'text' AND content_text = ?",
            (content_text,),
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE clipboard_items SET created_at = ?, updated_at = ? WHERE id = ?",
                (now, now, existing["id"]),
            )
            conn.commit()
            conn.close()
            return

    conn.execute(
        """INSERT INTO clipboard_items
           (content_type, content_text, image_path, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?)""",
        (content_type, content_text, image_path, now, now),
    )
    conn.commit()
    conn.close()


def get_all_items(limit=500):
    """获取所有记录，置顶优先，按时间降序"""
    conn = get_db_connection()
    rows = conn.execute(
        """SELECT * FROM clipboard_items
           ORDER BY is_pinned DESC, created_at DESC
           LIMIT ?""",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def search_items(keyword, limit=500):
    """按文字内容模糊搜索"""
    conn = get_db_connection()
    rows = conn.execute(
        """SELECT * FROM clipboard_items
           WHERE content_type = 'text'
           AND content_text LIKE ?
           ORDER BY is_pinned DESC, created_at DESC
           LIMIT ?""",
        (f"%{keyword}%", limit),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def toggle_pin(item_id):
    """切换置顶状态"""
    conn = get_db_connection()
    conn.execute(
        """UPDATE clipboard_items
           SET is_pinned = CASE WHEN is_pinned = 0 THEN 1 ELSE 0 END,
               updated_at = ?
           WHERE id = ?""",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), item_id),
    )
    conn.commit()
    conn.close()


def delete_item(item_id):
    """删除一条记录"""
    conn = get_db_connection()
    conn.execute("DELETE FROM clipboard_items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()


def clean_expired(days):
    """清理超过指定天数的记录"""
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db_connection()
    conn.execute(
        "DELETE FROM clipboard_items WHERE created_at < ? AND is_pinned = 0",
        (cutoff,),
    )
    conn.commit()
    conn.close()


def get_item_by_id(item_id):
    """根据 ID 获取单条记录"""
    conn = get_db_connection()
    row = conn.execute(
        "SELECT * FROM clipboard_items WHERE id = ?", (item_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_image_paths():
    """获取所有图片路径（用于清理孤儿图片）"""
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT image_path FROM clipboard_items WHERE content_type = 'image'"
    ).fetchall()
    conn.close()
    return [row["image_path"] for row in rows if row["image_path"]]
