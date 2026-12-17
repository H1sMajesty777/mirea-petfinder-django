from datetime import timedelta

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from .forms import ListingForm
from .models import Listing


@pytest.mark.parametrize(("changes", "error"), [
    ({"location": ""}, "location"),
    ({"kind": "stray"}, "kind"),
    ({"status": "reserved"}, "status"),
])
def test_invalid_fields_are_rejected(imported_sample, changes, error):
    animal = Listing.objects.get(pk=1).animal
    data = {
        "animal": animal.pk, "kind": "found", "location": "Парк",
        "status": "open", "observed_on": timezone.localdate(),
        **changes,
    }
    form = ListingForm(data=data)
    assert not form.is_valid()
    assert form.has_error(error)


@pytest.mark.parametrize(("offset", "valid"), [(-1, True), (0, True), (1, False)])
def test_observation_date_boundary(imported_sample, offset, valid):
    animal = Listing.objects.get(pk=1).animal
    data = {
        "animal": animal.pk, "kind": "found", "location": "Парк",
        "status": "open", "observed_on": timezone.localdate() + timedelta(days=offset),
    }
    assert ListingForm(data=data).is_valid() is valid


def test_bad_image_is_redisplayed(client, settings, tmp_path, imported_sample):
    settings.MEDIA_ROOT = tmp_path / "media"
    entry = Listing.objects.get(pk=1)
    client.force_login(entry.author)
    response = client.post(reverse("listings:create"), {
        "animal": entry.animal_id,
        "kind": "found",
        "location": "Парк",
        "status": "open",
        "observed_on": timezone.localdate(),
        "image": SimpleUploadedFile("bad.png", b"not a PNG", "image/png"),
    })
    assert response.status_code == 200 and response.context["form"].has_error("image")
    assert not Listing.objects.filter(animal=entry.animal, kind="found").exists()
