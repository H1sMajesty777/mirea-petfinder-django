import json
from pathlib import Path


SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample.json"


def dataset():
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def listings():
    data = dataset()
    animals = {item["id"]: item for item in data["animals"]}
    users = {item["id"]: item for item in data["users"]}
    return [
        {**entry, "animal": animals[entry["animal_id"]],
         "author": users[entry["author_id"]]}
        for entry in data["listings"]
    ]


def animals():
    return dataset()["animals"]


def responses(listing_id):
    return [
        item for item in dataset()["responses"]
        if item["listing_id"] == listing_id
    ]
