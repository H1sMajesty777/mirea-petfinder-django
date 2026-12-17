from django.core.management.base import BaseCommand
from django.db import connection
from django.test.utils import CaptureQueriesContext

from ...models import Listing


class Command(BaseCommand):
    help = "Сравнивает запросы списка при ленивых и загруженных связях"

    def handle(self, *args, **options):
        for label, entries in [
            ("Без select_related", Listing.objects.all()),
            ("С select_related", Listing.objects.with_related()),
        ]:
            with CaptureQueriesContext(connection) as capture:
                names = [(entry.animal.name, entry.author.username) for entry in entries]
            self.stdout.write(f"{label}: записей {len(names)}, запросов {len(capture)}")
