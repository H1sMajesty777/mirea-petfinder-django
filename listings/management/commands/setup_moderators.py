from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Создаёт группу модераторов и при указании имени добавляет пользователя"

    def add_arguments(self, parser):
        parser.add_argument("--username")

    @transaction.atomic
    def handle(self, *args, **options):
        group, _ = Group.objects.get_or_create(name="Модераторы объявлений")
        group.permissions.add(Permission.objects.get(
            content_type__app_label="listings",
            content_type__model="listing",
            codename="moderate_listing",
        ))
        username = options["username"]
        if username:
            model = get_user_model()
            try:
                user = model.objects.get(username=username)
            except model.DoesNotExist as exc:
                raise CommandError("Пользователь не найден.") from exc
            user.groups.add(group)
        self.stdout.write(self.style.SUCCESS("Группа модераторов настроена."))
