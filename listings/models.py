from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Animal(models.Model):
    name = models.CharField("кличка", max_length=80)
    species = models.CharField("вид", max_length=60)
    description = models.TextField("приметы", blank=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "животное"
        verbose_name_plural = "животные"

    def __str__(self):
        return self.name


class ListingQuerySet(models.QuerySet):
    def open(self):
        return self.filter(status=Listing.Status.OPEN)

    def with_related(self):
        return self.select_related("animal", "author")


class Listing(models.Model):
    class Kind(models.TextChoices):
        LOST = "lost", "Пропал питомец"
        FOUND = "found", "Найден питомец"

    class Status(models.TextChoices):
        OPEN = "open", "Открыто"
        CLOSED = "closed", "Закрыто"

    animal = models.ForeignKey(
        Animal, on_delete=models.PROTECT, related_name="listings", verbose_name="животное",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="listings",
        verbose_name="автор",
    )
    kind = models.CharField("тип", max_length=5, choices=Kind.choices)
    location = models.CharField("район", max_length=100)
    status = models.CharField(
        "статус", max_length=6, choices=Status.choices, default=Status.OPEN,
    )

    observed_on = models.DateField("дата наблюдения", default=timezone.localdate)
    updated_at = models.DateTimeField("обновлено", auto_now=True)
    image = models.ImageField("фотография", upload_to="listings/%Y/%m/", blank=True)
    objects = ListingQuerySet.as_manager()

    class Meta:
        ordering = ["id"]
        indexes = [models.Index(fields=["status", "observed_on"])]
        constraints = [models.UniqueConstraint(
            fields=["animal", "kind"], condition=models.Q(status="open"),
            name="one_open_listing_per_animal_kind",
        )]
        permissions = [("moderate_listing", "Может закрывать любые объявления")]
        verbose_name = "объявление"
        verbose_name_plural = "объявления"

    def __str__(self):
        return f"{self.animal} · {self.get_kind_display()}"

    def clean(self):
        if self.animal_id and self.kind and self.status == self.Status.OPEN:
            active = type(self).objects.open().filter(animal_id=self.animal_id, kind=self.kind)
            if active.exclude(pk=self.pk).exists():
                raise ValidationError(
                    "Для этого животного уже есть открытое объявление такого типа."
                )

    def get_absolute_url(self):
        return reverse("listings:detail", args=[self.pk])


class Response(models.Model):
    listing = models.ForeignKey(
        Listing, on_delete=models.CASCADE, related_name="responses", verbose_name="объявление",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="responses",
        verbose_name="автор отклика",
    )
    message = models.TextField("сообщение", max_length=1000)

    class Meta:
        ordering = ["id"]
        verbose_name = "отклик"
        verbose_name_plural = "отклики"

    def __str__(self):
        return f"Отклик #{self.pk} к объявлению #{self.listing_id}"
