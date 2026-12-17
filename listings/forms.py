from pathlib import Path

from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import Animal, Listing, Response


class ListingFilterForm(forms.Form):
    kind = forms.ChoiceField(
        label="Тип", choices=[("", "Все"), *Listing.Kind.choices], required=False,
    )
    status = forms.ChoiceField(
        label="Статус", choices=[("", "Все"), *Listing.Status.choices], required=False,
    )
    location = forms.CharField(label="Район", max_length=100, required=False)
    animal = forms.ModelChoiceField(label="Животное", queryset=Animal.objects.all(), required=False)
    author = forms.ModelChoiceField(
        label="Автор", queryset=get_user_model().objects.filter(listings__isnull=False).distinct(),
        required=False,
    )
    observed_on = forms.DateField(
        label="Дата наблюдения", required=False,
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )
    sort = forms.ChoiceField(
        label="Порядок", choices=[("new", "Сначала новые"), ("old", "Сначала старые")],
        required=False,
    )


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ("animal", "kind", "location", "observed_on", "status", "image")
        widgets = {
            "observed_on": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "image": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        }
        help_texts = {
            "location": "Укажите район или ориентир без точного домашнего адреса.",
            "image": "JPEG, PNG или WebP. До 5 МБ.",
        }

    def clean_observed_on(self):
        value = self.cleaned_data["observed_on"]
        if value > timezone.localdate():
            raise forms.ValidationError("Дата наблюдения не может быть в будущем.")
        return value

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if not image or "image" not in self.changed_data:
            return image
        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Размер изображения превышает 5 МБ.")
        valid = {"JPEG": {".jpg", ".jpeg"}, "PNG": {".png"}, "WEBP": {".webp"}}
        if Path(image.name).suffix.lower() not in valid.get(image.image.format, set()):
            raise forms.ValidationError(
                "Выберите изображение JPEG, PNG или WebP с верным расширением."
            )
        return image


class ResponseForm(forms.ModelForm):
    class Meta:
        model = Response
        fields = ("message",)
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}
