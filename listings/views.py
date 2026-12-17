from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Animal, Listing
from .query import filter_entries, raw_filters, statistics


def listings(request):
    entries = filter_entries(Listing.objects.with_related(), raw_filters(request.GET))
    page = Paginator(entries, 6).get_page(request.GET.get("page"))
    return render(request, "listings/index.html", {
        "entries": page.object_list, "page_obj": page, "stats": statistics(),
    })


def detail(request, pk):
    entry = get_object_or_404(Listing.objects.with_related(), pk=pk)
    return render(request, "listings/detail.html", {
        "entry": entry, "replies": entry.responses.select_related("author"),
    })


def animals(request):
    return render(request, "listings/animals.html", {"animals": Animal.objects.all()})


def animal(request, pk):
    return render(request, "listings/animal.html", {"animal": get_object_or_404(Animal, pk=pk)})
