from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import ListingFilterForm, ListingForm, ResponseForm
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


class MyListingsView(LoginRequiredMixin, ListingsView):
    page_title = "Мои объявления"

    def get_queryset(self):
        return super().get_queryset().filter(author=self.request.user)


class ListingDetailView(DataMixin, DetailView):
    queryset = Listing.objects.with_related()
    template_name = "listings/detail.html"
    context_object_name = "entry"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["replies"] = self.object.responses.select_related("author")
        context.setdefault("reply_form", ResponseForm())
        context["can_close"] = self.object.status == Listing.Status.OPEN and (
            self.request.user.pk == self.object.author_id
            or self.request.user.has_perm("listings.moderate_listing")
        )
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


@login_required
@require_POST
def close_listing(request, pk):
    entry = get_object_or_404(Listing, pk=pk)
    can_moderate = request.user.has_perm("listings.moderate_listing")
    if entry.author_id != request.user.pk and not can_moderate:
        raise PermissionDenied
    Listing.objects.open().filter(pk=entry.pk).update(
        status=Listing.Status.CLOSED, updated_at=timezone.now(),
    )
    return redirect(entry)


class ReplyView(LoginRequiredMixin, ListingDetailView):
    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        self.object = get_object_or_404(self.get_queryset().open(), pk=kwargs["pk"])
        form = ResponseForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.listing = self.object
            reply.author = request.user
            reply.save()
            return redirect(self.object)
        return self.render_to_response(self.get_context_data(reply_form=form))
