from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ListingFilterForm, ListingForm
from .models import Animal, Listing
from .query import filter_entries, statistics


def listings(request):
    form = ListingFilterForm(request.GET)
    values = form.cleaned_data if form.is_valid() else {}
    entries = filter_entries(Listing.objects.with_related(), values)
    page = Paginator(entries, 6).get_page(request.GET.get("page"))
    return render(request, "listings/index.html", {
        "entries": page.object_list, "page_obj": page, "stats": statistics(), "filter_form": form,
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


def edit_form(request, entry=None):
    if request.method == "POST":
        form = ListingForm(request.POST, request.FILES, instance=entry)
        if form.is_valid():
            listing = form.save(commit=False)
            if entry is None:
                listing.author = request.user
            listing.save()
            return redirect(listing)
    else:
        form = ListingForm(instance=entry)
    return render(request, "listings/form.html", {
        "form": form,
        "title": "Редактировать объявление" if entry else "Новое объявление",
        "cancel_url": entry.get_absolute_url() if entry else reverse("listings:index"),
    })


@login_required
def create(request):
    return edit_form(request)


@login_required
def update(request, pk):
    entry = get_object_or_404(Listing, pk=pk, author=request.user)
    return edit_form(request, entry)
