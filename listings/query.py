from django.db.models import Count, Q

from .models import Listing


SORTS = {"new": ("-observed_on", "-pk"), "old": ("observed_on", "pk")}


def filter_entries(entries, values):
    for field in ("kind", "status", "location", "animal", "author", "observed_on"):
        value = values.get(field)
        if value not in (None, ""):
            entries = entries.filter(**{field: value})
    return entries.order_by(*SORTS.get(values.get("sort"), SORTS["new"]))


def statistics():
    return Listing.objects.aggregate(
        open_total=Count("pk", filter=Q(status=Listing.Status.OPEN)),
        closed_total=Count("pk", filter=Q(status=Listing.Status.CLOSED)),
    )
