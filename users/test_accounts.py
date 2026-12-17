import re
from urllib.parse import urlsplit

import pytest
from django.urls import reverse


pytestmark = pytest.mark.django_db
PASSWORD = "Otter&June:2026"
NEW_PASSWORD = "Glacier&Stone:2027"


def create_account(user_model, username="walker", email="walker@example.com"):
    return user_model.objects.create_user(username=username, email=email, password=PASSWORD)


def test_registration_creates_user_and_redirects(client, django_user_model):
    response = client.post(reverse("users:register"), {
        "username": "finder", "email": "Finder@Example.com",
        "password1": PASSWORD, "password2": PASSWORD,
    })

    assert response.status_code == 302
    assert response.url == reverse("users:registered")
    user = django_user_model.objects.get(username="finder")
    assert user.email == "finder@example.com"
    assert user.check_password(PASSWORD)


def test_registration_rejects_case_insensitive_duplicate_mail(client, django_user_model):
    create_account(django_user_model)
    response = client.post(reverse("users:register"), {
        "username": "another", "email": "WALKER@Example.com",
        "password1": PASSWORD, "password2": PASSWORD,
    })

    assert response.status_code == 200
    assert response.context["form"].errors.as_data()["email"][0].code == "duplicate_email"
    assert not django_user_model.objects.filter(username="another").exists()


def test_login_logout_and_anonymous_profile_redirect(client, django_user_model):
    user = create_account(django_user_model)
    profile = reverse("users:profile")
    login = reverse("users:login")

    assert client.get(profile).url == f"{login}?next={profile}"
    response = client.post(login, {"username": user.username, "password": PASSWORD})
    assert response.url == reverse("listings:index")
    assert client.get(profile).status_code == 200
    assert client.get(reverse("users:logout")).status_code == 405
    assert client.post(reverse("users:logout")).url == reverse("listings:index")
    assert client.get(profile).url == f"{login}?next={profile}"


def test_profile_updates_only_current_account(client, django_user_model):
    user = create_account(django_user_model)
    other = create_account(django_user_model, "finder", "finder@example.com")
    client.force_login(user)

    response = client.post(reverse("users:profile"), {
        "first_name": "Алексей", "last_name": "Сергеев", "email": "new@example.com",
        "id": other.pk, "username": "changed-by-post", "is_staff": True,
    })

    assert response.url == reverse("users:profile")
    user.refresh_from_db()
    other.refresh_from_db()
    assert (user.first_name, user.last_name, user.email) == (
        "Алексей", "Сергеев", "new@example.com",
    )
    assert user.username == "walker" and not user.is_staff
    assert other.email == "finder@example.com"
    response = client.post(reverse("users:profile"), {"email": "FINDER@example.com"})
    assert response.context["form"].errors.as_data()["email"][0].code == "duplicate_email"


def test_password_change_keeps_current_session(client, django_user_model):
    user = create_account(django_user_model)
    client.force_login(user)
    response = client.post(reverse("users:password_change"), {
        "old_password": PASSWORD, "new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD,
    })

    assert response.url == reverse("users:password_change_done")
    user.refresh_from_db()
    assert user.check_password(NEW_PASSWORD)
    assert client.get(reverse("users:profile")).status_code == 200


def test_password_reset_email_and_one_time_token(client, django_user_model, mailoutbox):
    user = create_account(django_user_model)
    reset = reverse("users:password_reset")

    found = client.post(reset, {"email": user.email})
    missing = client.post(reset, {"email": "absent@example.com"})
    assert found.url == missing.url == reverse("users:password_reset_done")
    assert len(mailoutbox) == 1
    assert mailoutbox[0].to == [user.email]
    link = re.search(r"https?://\S+", mailoutbox[0].body).group()
    original_token = urlsplit(link).path
    masked_token = client.get(original_token).url
    assert client.get(masked_token).context["validlink"]
    response = client.post(masked_token, {
        "new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD,
    })

    assert response.url == reverse("users:password_reset_complete")
    user.refresh_from_db()
    assert user.check_password(NEW_PASSWORD)
    assert not client.get(original_token).context["validlink"]


def test_registered_user_admin(admin_client, django_user_model):
    options = django_user_model._meta
    prefix = f"admin:{options.app_label}_{options.model_name}"
    assert admin_client.get(reverse(f"{prefix}_changelist")).status_code == 200
    response = admin_client.get(reverse(f"{prefix}_add"))
    assert response.status_code == 200
    assert "email" in response.context["adminform"].form.fields
