from django.urls import resolve, reverse

from .models import Listing
from .test_public import imported_sample  # noqa: F401
from .views import ListingDetailView, ListingsView


def test_list_and_detail_class_dispatch(client, imported_sample):  # noqa: F811
    index = reverse("listings:index")
    detail = reverse("listings:detail", args=[1])
    assert resolve(index).func.view_class is ListingsView
    assert resolve(detail).func.view_class is ListingDetailView
    page = client.get(index, {"status": "open", "sort": "old", "page": 2})
    assert [entry.pk for entry in page.context["entries"]] == [7, 9]
    assert page.context["page_obj"].number == 2
    assert client.get(index, {"page": 999}).context["page_obj"].number == 2
    result = client.get(detail)
    assert result.context["entry"].pk == 1
    assert result.context["replies"].count() == 1


def test_another_author_cannot_open_editor(client, imported_sample):  # noqa: F811
    listing = Listing.objects.get(pk=1)
    url = reverse("listings:update", args=[listing.pk])
    assert client.get(url).status_code == 302
    client.force_login(Listing.objects.get(pk=2).author)
    assert client.get(url).status_code == 404
    client.force_login(listing.author)
    assert client.get(url).status_code == 200
