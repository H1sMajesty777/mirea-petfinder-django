import pytest
from django.core.management import call_command
from django.urls import reverse

from db.import_json import import_sample


@pytest.fixture
def imported_sample(db, tmp_path):
    source = tmp_path / "legacy.sqlite3"
    import_sample(target=source)
    call_command("import_legacy", source=source, verbosity=0)
    return source


@pytest.mark.parametrize(("name", "arg", "expected"), [
    ("pages:home", None, "потерянных животных"),
    ("pages:about", None, "откликами"),
    ("listings:index", None, "Луна"),
    ("listings:detail", 1, "Тропарёво"),
    ("listings:animals", None, "Чип"),
    ("listings:animal", 1, "белыми лапами"),
])
def test_public_pages(client, imported_sample, name, arg, expected):
    response = client.get(reverse(name, args=[arg] if arg is not None else []), {"sort": "old"})
    assert response.status_code == 200
    assert expected in response.content.decode()


def test_missing_listing(client, db):
    assert client.get(reverse("listings:detail", args=[999999])).status_code == 404
