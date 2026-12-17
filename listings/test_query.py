from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from .models import Listing
from .test_public import imported_sample  # noqa: F401


def test_status_filter_controls_visibility(imported_sample):  # noqa: F811
    assert Listing.objects.open().count() == 8
    assert not Listing.objects.open().filter(pk=8).exists()
    assert Listing.objects.filter(pk=8, status=Listing.Status.CLOSED).exists()


def test_filters_and_pagination_preserve_options(client, imported_sample):  # noqa: F811
    url = reverse("listings:index")
    listing = Listing.objects.get(pk=1)
    response = client.get(url, {"sort": "old", "status": "open"})
    assert response.context["page_obj"].paginator.count == 8
    assert response.context["entries"][0] == listing
    assert "sort=old&amp;status=open&amp;page=2" in response.content.decode()
    filtered = client.get(url, {
        "animal": listing.animal_id,
        "author": listing.author_id,
        "observed_on": listing.observed_on.isoformat(),
    })
    assert list(filtered.context["entries"]) == [listing]


def test_select_related_reduces_queries(imported_sample):  # noqa: F811
    counts = []
    for entries in [Listing.objects.all(), Listing.objects.with_related()]:
        with CaptureQueriesContext(connection) as capture:
            names = [(entry.animal.name, entry.author.username) for entry in entries]
        assert len(names) == 9
        counts.append(len(capture))
    assert counts == [19, 1]


def test_admin_search(admin_client, imported_sample):  # noqa: F811
    response = admin_client.get(reverse("admin:listings_listing_changelist"), {"q": "Луна"})
    assert response.status_code == 200
    assert [entry.pk for entry in response.context["cl"].result_list] == [1]
