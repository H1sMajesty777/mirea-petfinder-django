import pytest
from django.core.management import call_command
from django.db.models import ProtectedError

from .models import Animal, Listing, Response


def test_repeated_import_preserves_relations(imported_sample):
    call_command("import_legacy", source=imported_sample, verbosity=0)
    assert (Animal.objects.count(), Listing.objects.count(), Response.objects.count()) == (9, 9, 2)
    entry = Listing.objects.get(pk=1)
    assert entry.animal.name == "Луна"
    assert entry.author.first_name == "Анна"
    assert entry.responses.get().author.first_name == "Максим"
    assert not entry.author.has_usable_password()


def test_orm_crud_and_delete_rules(imported_sample):
    existing = Listing.objects.get(pk=1)
    animal = Animal.objects.create(name="Тест", species="Кошка")
    entry = Listing.objects.create(
        animal=animal, author=existing.author, kind="lost", location="Москва",
    )
    assert Listing.objects.filter(animal=animal).get() == entry
    Listing.objects.filter(pk=entry.pk).update(status=Listing.Status.CLOSED)
    entry.refresh_from_db()
    assert entry.status == Listing.Status.CLOSED
    reply = Response.objects.create(listing=entry, author=existing.author, message="Тест")
    with pytest.raises(ProtectedError):
        animal.delete()
    entry.delete()
    assert not Response.objects.filter(pk=reply.pk).exists()
    animal.delete()
