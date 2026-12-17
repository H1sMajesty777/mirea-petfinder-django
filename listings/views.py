from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import ListingFilterForm, ListingForm
from .models import Animal, Listing
from .query import filter_entries, statistics


class DataMixin:
    page_title = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.page_title
        return context


class ListingsView(DataMixin, ListView):
    template_name = "listings/index.html"
    context_object_name = "entries"
    page_title = "Объявления"
    paginate_by = 6

    def get_queryset(self):
        self.filter_form = ListingFilterForm(self.request.GET)
        values = self.filter_form.cleaned_data if self.filter_form.is_valid() else {}
        return filter_entries(Listing.objects.with_related(), values)

    def paginate_queryset(self, queryset, page_size):
        paginator = self.get_paginator(queryset, page_size)
        page = paginator.get_page(self.request.GET.get(self.page_kwarg))
        return paginator, page, page.object_list, page.has_other_pages()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(filter_form=self.filter_form, stats=statistics())
        return context


class ListingDetailView(DataMixin, DetailView):
    queryset = Listing.objects.with_related()
    template_name = "listings/detail.html"
    context_object_name = "entry"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["replies"] = self.object.responses.select_related("author")
        return context


class AnimalListView(DataMixin, ListView):
    model = Animal
    template_name = "listings/animals.html"
    context_object_name = "animals"
    page_title = "Животные"


class AnimalDetailView(DetailView):
    model = Animal
    template_name = "listings/animal.html"


class ListingFormViewMixin(DataMixin):
    form_class = ListingForm
    template_name = "listings/form.html"
    model = Listing

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = (
            self.object.get_absolute_url() if self.object else reverse("listings:index")
        )
        return context

    def form_valid(self, form):
        try:
            with transaction.atomic():
                return super().form_valid(form)
        except IntegrityError:
            conflict = Listing.objects.open().filter(
                animal=form.instance.animal, kind=form.instance.kind,
            ).exclude(pk=form.instance.pk)
            if form.instance.status != Listing.Status.OPEN or not conflict.exists():
                raise
            form.add_error(None, "Для этого животного уже есть открытое объявление такого типа.")
            return self.form_invalid(form)


class ListingCreateView(LoginRequiredMixin, ListingFormViewMixin, CreateView):
    page_title = "Новое объявление"

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class ListingUpdateView(LoginRequiredMixin, ListingFormViewMixin, UpdateView):
    page_title = "Редактировать объявление"

    def get_queryset(self):
        return super().get_queryset().filter(author=self.request.user)
