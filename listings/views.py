from django.http import Http404, HttpResponse
from django.urls import reverse
from django.utils.html import format_html, format_html_join

from pages.layout import page

from . import data


def by_id(items, pk):
    for item in items:
        if item["id"] == pk:
            return item
    raise Http404("Запись не найдена")


def listings(request):
    items = format_html_join(
        "", '<li><a href="{}">{}</a> — {}</li>',
        (
            (reverse("listings:detail", args=[entry["id"]]),
             entry["animal"]["name"], entry["location"])
            for entry in data.listings()
        ),
    )
    return HttpResponse(page(
        "Объявления",
        format_html('<a href="{}">Все животные</a><ul>{}</ul>',
                    reverse("listings:animals"), items),
    ))


def detail(request, pk):
    entry = by_id(data.listings(), pk)
    animal_url = reverse("listings:animal", args=[entry["animal_id"]])
    replies = format_html_join(
        "", "<li>{}</li>", ((item["message"],) for item in data.responses(pk))
    )
    kind = {"lost": "Пропал питомец", "found": "Найден питомец"}[entry["kind"]]
    return HttpResponse(page(
        entry["animal"]["name"],
        format_html(
            '<p>{} · {} · {}</p><p><a href="{}">Карточка животного</a></p>'
            '<h2>Отклики</h2><ul>{}</ul>',
            kind, entry["location"], entry["author"]["name"], animal_url, replies,
        ),
    ))


def animals(request):
    items = format_html_join(
        "", '<li><a href="{}">{}</a> — {}</li>',
        (
            (reverse("listings:animal", args=[entry["id"]]),
             entry["name"], entry["species"])
            for entry in data.animals()
        ),
    )
    return HttpResponse(page("Животные", format_html("<ul>{}</ul>", items)))


def animal(request, pk):
    entry = by_id(data.animals(), pk)
    return HttpResponse(page(
        entry["name"], format_html("<p>{}: {}</p>", entry["species"], entry["description"]),
    ))
