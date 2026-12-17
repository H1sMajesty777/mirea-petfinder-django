from django.urls import path

from . import views

app_name = "listings"
urlpatterns = [
    path("", views.listings, name="index"),
    path("new/", views.create, name="create"),
    path("<int:pk>/", views.detail, name="detail"),
    path("<int:pk>/edit/", views.update, name="update"),
    path("animals/", views.animals, name="animals"),
    path("animals/<int:pk>/", views.animal, name="animal"),
]
