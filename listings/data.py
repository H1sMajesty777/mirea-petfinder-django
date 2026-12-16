from db.database import connection


def listings():
    with connection() as conn:
        rows = conn.execute("""
            SELECT l.*, a.name AS animal_name, a.species, u.name AS author_name
            FROM listing AS l JOIN animal AS a ON a.id=l.animal_id
            JOIN local_user AS u ON u.id=l.author_id
            ORDER BY l.id
        """).fetchall()
    return [
        {**dict(row), "animal": {"name": row["animal_name"], "species": row["species"]},
         "author": {"name": row["author_name"]}}
        for row in rows
    ]


def animals():
    with connection() as conn:
        return conn.execute(
            "SELECT id, name, species, description FROM animal ORDER BY id"
        ).fetchall()


def responses(listing_id):
    with connection() as conn:
        return conn.execute(
            "SELECT message FROM response WHERE listing_id=? ORDER BY id", (listing_id,)
        ).fetchall()
