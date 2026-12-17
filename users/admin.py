from django import forms
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm

from listings.admin import ListingInline

from .forms import UniqueEmailMixin


User = get_user_model()


class UserAdminCreationForm(UniqueEmailMixin, AdminUserCreationForm):
    email = forms.EmailField(label="Электронная почта")

    class Meta(AdminUserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class UserAdminChangeForm(UniqueEmailMixin, UserChangeForm):
    email = forms.EmailField(label="Электронная почта")

    class Meta(UserChangeForm.Meta):
        model = User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    inlines = [ListingInline]
    form = UserAdminChangeForm
    add_form = UserAdminCreationForm
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("Контактные данные", {"fields": ("email",)}),
    )
