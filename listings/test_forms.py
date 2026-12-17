import io
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .models import Listing
from .test_public import imported_sample  # noqa: F401


def fields(entry, **changes):
    return {
        "animal": entry.animal_id,
        "kind": entry.kind,
        "location": entry.location,
        "status": entry.status,
        "observed_on": timezone.localdate().isoformat(),
        **changes,
    }


def test_invalid_submission_keeps_values(client, imported_sample):  # noqa: F811
    entry = Listing.objects.get(pk=1)
    client.force_login(entry.author)
    payload = fields(entry, location="Старый район")
    original_count = Listing.objects.count()
    conflict = client.post(reverse("listings:create"), payload)
    assert conflict.status_code == 200
    assert "уже есть открытое объявление" in conflict.content.decode()
    payload.update(observed_on=(timezone.localdate() + timedelta(days=1)).isoformat())
    invalid = client.post(reverse("listings:create"), payload)
    assert invalid.context["form"].has_error("observed_on")
    assert invalid.context["form"]["location"].value() == "Старый район"
    assert Listing.objects.count() == original_count


def test_create_edit_and_upload(client, settings, tmp_path, imported_sample):  # noqa: F811
    settings.MEDIA_ROOT = tmp_path / "media"
    entry = Listing.objects.get(pk=1)
    client.force_login(entry.author)
    image = io.BytesIO()
    Image.new("RGB", (4, 4), "green").save(image, format="PNG")
    payload = fields(
        entry, kind=Listing.Kind.FOUND, image=SimpleUploadedFile("test.png", image.getvalue()),
    )
    response = client.post(reverse("listings:create"), payload)
    saved = Listing.objects.get(animal=entry.animal, kind=Listing.Kind.FOUND)
    assert response.status_code == 302 and response.url == saved.get_absolute_url()
    assert saved.author == entry.author and saved.image.storage.exists(saved.image.name)
    detail = client.get(saved.get_absolute_url())
    assert saved.image.url in detail.content.decode()
    response = client.post(
        reverse("listings:update", args=[saved.pk]), fields(saved, location="Новый район"),
    )
    assert response.status_code == 302
    saved.refresh_from_db()
    assert saved.location == "Новый район" and saved.image


def test_post_without_csrf_returns_403(imported_sample):  # noqa: F811
    client = Client(enforce_csrf_checks=True)
    entry = Listing.objects.get(pk=1)
    client.force_login(entry.author)
    assert client.post(reverse("listings:create"), fields(entry)).status_code == 403
