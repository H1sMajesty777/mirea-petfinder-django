from django.shortcuts import get_object_or_404, render

from .models import Animal, Listing


def listings(request):
    entries = Listing.objects.select_related("animal", "author")
    return render(request, "listings/index.html", {"entries": entries})


def detail(request, pk):
    entry = get_object_or_404(Listing.objects.select_related("animal", "author"), pk=pk)
    return render(request, "listings/detail.html", {
        "entry": entry, "replies": entry.responses.select_related("author"),
    })


def animals(request):
    return render(request, "listings/animals.html", {"animals": Animal.objects.all()})


def animal(request, pk):
    return render(request, "listings/animal.html", {"animal": get_object_or_404(Animal, pk=pk)})
