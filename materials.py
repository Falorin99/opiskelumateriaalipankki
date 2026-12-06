"""Study material SQL queries. All user values are passed as SQL parameters."""

import db

MATERIAL_JOIN = """
    SELECT materials.id, materials.user_id, materials.title,
           materials.description, materials.url, materials.created_at,
           users.username, subjects.name AS subject_name,
           material_types.name AS type_name,
           materials.subject_id, materials.type_id
    FROM materials
    JOIN users ON materials.user_id = users.id
    JOIN subjects ON materials.subject_id = subjects.id
    JOIN material_types ON materials.type_id = material_types.id
"""


def get_materials(search_term=""):
    """Show the newest materials, optionally searching titles and descriptions."""
    if search_term:
        # Treat % and _ as literal characters instead of LIKE wildcards.
        escaped = (search_term.replace("\\", "\\\\")
                   .replace("%", "\\%")
                   .replace("_", "\\_"))
        term = "%" + escaped + "%"
        return db.query(MATERIAL_JOIN + """
            WHERE (materials.title LIKE ? ESCAPE '\\'
                   OR materials.description LIKE ? ESCAPE '\\')
            ORDER BY materials.id DESC
        """, [term, term])
    return db.query(MATERIAL_JOIN + " ORDER BY materials.id DESC")


def get_material(material_id):
    result = db.query(MATERIAL_JOIN + " WHERE materials.id = ?", [material_id])
    return result[0] if result else None


def get_subjects():
    return db.query("SELECT id, name FROM subjects ORDER BY name")


def get_types():
    return db.query("SELECT id, name FROM material_types ORDER BY name")


def subject_exists(subject_id):
    return bool(db.query("SELECT id FROM subjects WHERE id = ?", [subject_id]))


def type_exists(type_id):
    return bool(db.query("SELECT id FROM material_types WHERE id = ?", [type_id]))


def add_material(title, description, url, subject_id, type_id, user_id):
    return db.execute("""
        INSERT INTO materials
        (title, description, url, subject_id, type_id, user_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, [title, description, url, subject_id, type_id, user_id])


def update_material(material_id, user_id, title, description, url, subject_id, type_id):
    """The user_id check prevents another user from updating the material."""
    db.execute("""
        UPDATE materials
        SET title = ?, description = ?, url = ?, subject_id = ?, type_id = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ? AND user_id = ?
    """, [title, description, url, subject_id, type_id, material_id, user_id])


def delete_material(material_id, user_id):
    """The user_id check prevents another user from deleting the material."""
    db.execute("DELETE FROM materials WHERE id = ? AND user_id = ?",
               [material_id, user_id])


# Additional classification and user-page queries.
def get_tags():
    return db.query("SELECT id, name FROM tags ORDER BY id")


def get_tag_ids(material_id):
    rows = db.query("SELECT tag_id FROM material_tags WHERE material_id = ?", [material_id])
    return [row["tag_id"] for row in rows]


def get_tags_for_material(material_id):
    return db.query("""
        SELECT tags.name FROM tags
        JOIN material_tags ON material_tags.tag_id = tags.id
        WHERE material_tags.material_id = ? ORDER BY tags.name
    """, [material_id])


def tags_exist(tag_ids):
    if not tag_ids:
        return True
    marks = ",".join("?" for _ in tag_ids)
    rows = db.query(f"SELECT id FROM tags WHERE id IN ({marks})", tag_ids)
    return len(rows) == len(tag_ids)


def get_materials_by_user(user_id):
    return db.query(MATERIAL_JOIN +
                    " WHERE materials.user_id = ? ORDER BY materials.id DESC", [user_id])


def add_material_with_tags(title, description, url, subject_id, type_id, user_id, tag_ids):
    """Write a material and all selected tags in one transaction."""
    connection = db.get_connection()
    try:
        cursor = connection.execute("""
            INSERT INTO materials (title, description, url, subject_id, type_id, user_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [title, description, url, subject_id, type_id, user_id])
        material_id = cursor.lastrowid
        connection.executemany(
            "INSERT INTO material_tags (material_id, tag_id) VALUES (?, ?)",
            [(material_id, tag_id) for tag_id in tag_ids],
        )
        connection.commit()
        return material_id
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def update_material_with_tags(material_id, user_id, title, description, url,
                              subject_id, type_id, tag_ids):
    connection = db.get_connection()
    try:
        cursor = connection.execute("""
            UPDATE materials SET title = ?, description = ?, url = ?,
                subject_id = ?, type_id = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND user_id = ?
        """, [title, description, url, subject_id, type_id, material_id, user_id])
        if cursor.rowcount != 1:
            raise ValueError("Material not found or owned by another user")
        connection.execute("DELETE FROM material_tags WHERE material_id = ?", [material_id])
        connection.executemany(
            "INSERT INTO material_tags (material_id, tag_id) VALUES (?, ?)",
            [(material_id, tag_id) for tag_id in tag_ids],
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
