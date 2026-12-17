from django.contrib.auth.views import LoginView
from django.urls import path

from . import views

app_name = "pages"
urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("sign-in/", LoginView.as_view(template_name="pages/sign_in.html"), name="sign_in"),
]
