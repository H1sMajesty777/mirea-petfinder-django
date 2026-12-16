from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from db.database import SQLITE_PATH, connection

from ...models import Animal, Listing, Response


class Command(BaseCommand):
    help = "Переносит данные ПР7 в ORM без создания дубликатов"

    def add_arguments(self, parser):
        parser.add_argument("--source", type=Path, default=SQLITE_PATH)

    def ensure(self, model, pk, values):
        obj, created = model.objects.get_or_create(pk=pk, defaults=values)
        if not created and any(getattr(obj, key) != value for key, value in values.items()):
            raise CommandError(f"Конфликт данных для {model.__name__} #{pk}. Импорт отменён.")
        return obj

    @transaction.atomic
    def handle(self, *args, **options):
        source = options["source"]
        if not source.is_file():
            raise CommandError("Сначала создайте SQLite-базу с помощью python -m db.import_json")
        with connection(source) as conn:
            users = {}
            user_model = get_user_model()
            for row in conn.execute("SELECT id, name FROM local_user ORDER BY id"):
                key = row["id"]
                user, created = user_model.objects.get_or_create(
                    username=f"legacy_{key}",
                    defaults={"first_name": row["name"], "email": f"legacy-{key}@example.test"},
                )
                if created:
                    user.set_unusable_password()
                    user.save(update_fields=["password"])
                users[key] = user.pk
            for row in conn.execute("SELECT id, name, species, description FROM animal"):
                values = dict(row)
                self.ensure(Animal, values.pop("id"), values)
            for row in conn.execute("SELECT * FROM listing"):
                values = dict(row)
                values["author_id"] = users[values["author_id"]]
                self.ensure(Listing, values.pop("id"), values)
            for row in conn.execute("SELECT * FROM response"):
                values = dict(row)
                values["author_id"] = users[values["author_id"]]
                self.ensure(Response, values.pop("id"), values)
        self.stdout.write(self.style.SUCCESS(
            f"Пользователи: {len(users)}. Животные: {Animal.objects.count()}. "
            f"Объявления: {Listing.objects.count()}. Отклики: {Response.objects.count()}."
        ))
