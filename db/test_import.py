import sqlite3

import pytest

from .database import connection
from .import_json import import_sample


def test_repeated_import_preserves_links(tmp_path):
    db = tmp_path / "test.sqlite3"
    expected = {"animal": 9, "local_user": 3, "listing": 9, "response": 2}
    assert import_sample(target=db) == expected
    assert import_sample(target=db) == expected
    with connection(db) as conn:
        assert not conn.execute("PRAGMA foreign_key_check").fetchall()
        found = conn.execute("""
            SELECT a.name FROM response AS r JOIN listing AS l ON l.id=r.listing_id
            JOIN animal AS a ON a.id=l.animal_id WHERE r.id = 1
        """).fetchone()
        assert found["name"] == "Луна"
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO response VALUES (50, 900, 1, 'Текст')")
