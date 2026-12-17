from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from listings.admin import ListingInline

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "first_name", "last_name", "email", "is_staff")
    search_fields = ("username", "first_name", "last_name", "email")
    inlines = [ListingInline]
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("Контакты", {"fields": ("email", "first_name", "last_name")}),
    )
