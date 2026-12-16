import argparse
import json
from pathlib import Path

from .database import ROOT, SQLITE_PATH, connection


def import_sample(source=ROOT / "data/sample.json", target=SQLITE_PATH):
    data = json.loads(Path(source).read_text(encoding="utf-8"))
    schema = (ROOT / "sql/schema.sql").read_text(encoding="utf-8")
    with connection(target) as conn:
        conn.executescript(schema)
        conn.executemany(
            """
            INSERT INTO animal (id, name, species, description)
            VALUES (:id, :name, :species, :description)
            ON CONFLICT(id) DO UPDATE SET name=excluded.name,
                species=excluded.species, description=excluded.description
            """,
            data["animals"],
        )
        conn.executemany(
            """
            INSERT INTO local_user (id, name) VALUES (:id, :name)
            ON CONFLICT(id) DO UPDATE SET name=excluded.name
            """,
            data["users"],
        )
        conn.executemany(
            """
            INSERT INTO listing (id, animal_id, author_id, kind, location, status)
            VALUES (:id, :animal_id, :author_id, :kind, :location, :status)
            ON CONFLICT(id) DO UPDATE SET animal_id=excluded.animal_id,
                author_id=excluded.author_id, kind=excluded.kind,
                location=excluded.location, status=excluded.status
            """,
            data["listings"],
        )
        conn.executemany(
            """
            INSERT INTO response (id, listing_id, author_id, message)
            VALUES (:id, :listing_id, :author_id, :message)
            ON CONFLICT(id) DO UPDATE SET listing_id=excluded.listing_id,
                author_id=excluded.author_id, message=excluded.message
            """,
            data["responses"],
        )
        return {
            table: conn.execute(query).fetchone()[0]
            for table, query in [
                ("animal", "SELECT COUNT(*) FROM animal"),
                ("local_user", "SELECT COUNT(*) FROM local_user"),
                ("listing", "SELECT COUNT(*) FROM listing"),
                ("response", "SELECT COUNT(*) FROM response"),
            ]
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Импорт набора данных из JSON")
    parser.add_argument("--source", type=Path, default=ROOT / "data/sample.json")
    parser.add_argument("--target", type=Path, default=SQLITE_PATH)
    args = parser.parse_args()
    for name, count in import_sample(args.source, args.target).items():
        print(f"{name}: {count}")
