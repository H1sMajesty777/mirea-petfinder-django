from datetime import date

from django.db.models import Count, Q

from .models import Listing


SORTS = {"new": ("-observed_on", "-pk"), "old": ("observed_on", "pk")}


def filter_entries(entries, values):
    for field in ("kind", "status", "location", "animal", "author", "observed_on"):
        value = values.get(field)
        if value not in (None, ""):
            entries = entries.filter(**{field: value})
    return entries.order_by(*SORTS.get(values.get("sort"), SORTS["new"]))


def raw_filters(params):
    data = {}
    for field, choices in (("kind", Listing.Kind.values), ("status", Listing.Status.values)):
        if params.get(field) in choices:
            data[field] = params[field]
    for field in ("animal", "author"):
        value = params.get(field, "")
        if value.isascii() and value.isdigit() and len(value) <= 16:
            data[field] = int(value)
    data["location"] = params.get("location", "").strip()
    data["sort"] = params.get("sort", "new")
    if params.get("observed_on"):
        try:
            data["observed_on"] = date.fromisoformat(params["observed_on"])
        except ValueError:
            pass
    return data


def statistics():
    return Listing.objects.aggregate(
        open_total=Count("pk", filter=Q(status=Listing.Status.OPEN)),
        closed_total=Count("pk", filter=Q(status=Listing.Status.CLOSED)),
    )
