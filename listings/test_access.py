from django.core.management import call_command
from django.urls import reverse

from .models import Listing
from .test_public import imported_sample  # noqa: F401


def test_private_list_only_contains_owners_entries(client, imported_sample):  # noqa: F811
    entry = Listing.objects.get(pk=1)
    url = reverse("listings:mine")
    assert client.get(url).status_code == 302
    client.force_login(entry.author)
    assert {item.author for item in client.get(url).context["entries"]} == {entry.author}


def test_moderators_can_close_but_not_edit(client, imported_sample):  # noqa: F811
    listing = Listing.objects.get(pk=1)
    other = Listing.objects.get(pk=2).author
    url = reverse("listings:close", args=[listing.pk])
    client.force_login(other)
    assert client.get(url).status_code == 405
    assert client.post(url).status_code == 403
    call_command("setup_moderators", username=other.username)
    assert client.post(url).status_code == 302
    listing.refresh_from_db()
    assert listing.status == Listing.Status.CLOSED
    assert client.get(reverse("listings:update", args=[listing.pk])).status_code == 404


def test_only_signed_in_users_reply_to_open_listings(client, imported_sample):  # noqa: F811
    listing = Listing.objects.get(pk=1)
    url = reverse("listings:reply", args=[listing.pk])
    assert client.post(url, {"message": "Я видел похожего питомца"}).status_code == 302
    other = Listing.objects.get(pk=2).author
    client.force_login(other)
    bad = client.post(url, {"message": "   "})
    assert bad.status_code == 200 and bad.context["reply_form"].has_error("message")
    ok = client.post(url, {"message": "Я видел похожего питомца"})
    assert ok.status_code == 302
    assert listing.responses.filter(author=other, message="Я видел похожего питомца").exists()
    assert client.post(reverse("listings:reply", args=[8]), {"message": "Текст"}).status_code == 404


def test_custom_not_found(client, settings, db):
    settings.DEBUG = False
    response = client.get("/absent/")
    assert response.status_code == 404
    assert "Страница не найдена" in response.content.decode()
