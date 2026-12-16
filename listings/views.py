from django.http import Http404
from django.shortcuts import render

from . import data


def by_id(items, pk):
    for item in items:
        if item["id"] == pk:
            return item
    raise Http404("Запись не найдена")


def listings(request):
    return render(request, "listings/index.html", {"entries": data.listings()})


def detail(request, pk):
    return render(request, "listings/detail.html", {
        "entry": by_id(data.listings(), pk),
        "replies": data.responses(pk),
    })


def animals(request):
    return render(request, "listings/animals.html", {"animals": data.animals()})


def animal(request, pk):
    return render(request, "listings/animal.html", {"animal": by_id(data.animals(), pk)})
