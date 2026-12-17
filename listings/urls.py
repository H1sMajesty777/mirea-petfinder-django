from django.urls import path

from . import views

app_name = "listings"
urlpatterns = [
    path("", views.ListingsView.as_view(), name="index"),
    path("mine/", views.MyListingsView.as_view(), name="mine"),
    path("new/", views.ListingCreateView.as_view(), name="create"),
    path("<int:pk>/", views.ListingDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.ListingUpdateView.as_view(), name="update"),
    path("<int:pk>/close/", views.close_listing, name="close"),
    path("<int:pk>/reply/", views.ReplyView.as_view(), name="reply"),
    path("animals/", views.AnimalListView.as_view(), name="animals"),
    path("animals/<int:pk>/", views.AnimalDetailView.as_view(), name="animal"),
]
