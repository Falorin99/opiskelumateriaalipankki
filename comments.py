"""Comments are secondary objects attached to study materials."""

import db


def get_comments(material_id):
    return db.query("""
        SELECT comments.id, comments.material_id, comments.user_id,
               comments.content, comments.created_at, comments.updated_at,
               users.username
        FROM comments JOIN users ON comments.user_id = users.id
        WHERE comments.material_id = ? ORDER BY comments.id ASC
    """, [material_id])


def get_comment(comment_id):
    rows = db.query("SELECT * FROM comments WHERE id = ?", [comment_id])
    return rows[0] if rows else None


def add_comment(material_id, user_id, content):
    return db.execute(
        "INSERT INTO comments (material_id, user_id, content) VALUES (?, ?, ?)",
        [material_id, user_id, content],
    )


def update_comment(comment_id, user_id, content):
    db.execute("""
        UPDATE comments SET content = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ? AND user_id = ?
    """, [content, comment_id, user_id])


def delete_comment(comment_id, user_id):
    db.execute("DELETE FROM comments WHERE id = ? AND user_id = ?",
               [comment_id, user_id])


def count_comments_by_user(user_id):
    rows = db.query("SELECT COUNT(*) AS count FROM comments WHERE user_id = ?", [user_id])
    return rows[0]["count"]
