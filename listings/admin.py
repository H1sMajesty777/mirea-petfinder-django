from django.contrib import admin
from django.utils import timezone

from .models import Animal, Listing, Response


class ListingInline(admin.TabularInline):
    model = Listing
    fields = ("kind", "status", "location", "observed_on", "author")
    readonly_fields = fields
    extra = 0
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


class ResponseInline(admin.TabularInline):
    model = Response
    fields = ("author", "message")
    autocomplete_fields = ("author",)
    extra = 0


@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "species")
    list_filter = ("species",)
    search_fields = ("name", "description")
    ordering = ("name", "id")
    inlines = [ListingInline]


@admin.action(description="Закрыть выбранные объявления")
def close_selected(modeladmin, request, queryset):
    count = queryset.open().update(status=Listing.Status.CLOSED, updated_at=timezone.now())
    modeladmin.message_user(request, f"Закрыто объявлений: {count}.")


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ("id", "animal", "kind", "status", "location", "author", "observed_on")
    list_filter = ("kind", "status", "observed_on", "animal__species")
    search_fields = ("animal__name", "location", "author__username", "author__first_name")
    autocomplete_fields = ("animal", "author")
    list_select_related = ("animal", "author")
    ordering = ("-observed_on", "-id")
    date_hierarchy = "observed_on"
    inlines = [ResponseInline]
    actions = [close_selected]


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ("id", "listing", "author")
    list_select_related = ("listing__animal", "author")
    search_fields = ("message", "author__username", "listing__animal__name")
    autocomplete_fields = ("listing", "author")
