"""Проверка страниц этапа из корня проекта."""
import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "petfinder.settings")
django.setup()

from django.test import Client  # noqa: E402

client = Client()
for path, expected, marker in [
    ("/", 200, "потерянных животных"),
    ("/about/", 200, "откликами"),
    ("/listings/", 200, "Луна"),
    ("/listings/1/", 200, "Тропарёво"),
    ("/listings/animals/", 200, "Чип"),
    ("/listings/animals/1/", 200, "белыми лапами"),
    ("/listings/999999/", 404, ""),
]:
    response = client.get(path, {"sort": "old"})
    body = response.content.decode(response.charset)
    assert response.status_code == expected, (path, response.status_code, expected)
    assert marker in body, (path, marker)
    print(f"{path:<29} HTTP {response.status_code}")
