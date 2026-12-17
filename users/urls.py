from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from django.views.generic import TemplateView

from .views import ProfileView, RegistrationView

app_name = "users"

urlpatterns = [
    path("register/", RegistrationView.as_view(), name="register"),
    path("registered/", TemplateView.as_view(template_name="users/registered.html"),
         name="registered"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("login/", auth_views.LoginView.as_view(template_name="users/login.html"),
         name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page=reverse_lazy("listings:index")),
         name="logout"),
    path("password-change/", auth_views.PasswordChangeView.as_view(
        template_name="users/password_change_form.html",
        success_url=reverse_lazy("users:password_change_done"),
    ), name="password_change"),
    path("password-change/done/", auth_views.PasswordChangeDoneView.as_view(
        template_name="users/password_change_done.html",
    ), name="password_change_done"),
    path("password-reset/", auth_views.PasswordResetView.as_view(
        template_name="users/password_reset_form.html",
        email_template_name="users/password_reset_email.txt",
        subject_template_name="users/password_reset_subject.txt",
        success_url=reverse_lazy("users:password_reset_done"),
    ), name="password_reset"),
    path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(
        template_name="users/password_reset_done.html",
    ), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name="users/password_reset_confirm.html",
        success_url=reverse_lazy("users:password_reset_complete"),
    ), name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(
        template_name="users/password_reset_complete.html",
    ), name="password_reset_complete"),
]
