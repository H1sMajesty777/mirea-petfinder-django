import pytest
from django.urls import reverse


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
