from django.urls import path

from . import views

urlpatterns = [
    path("", views.IndexView.as_view(), name="home"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path("verify-email/", views.VerifyEmailView.as_view(), name="verify_email"),
    path("profile/", views.ProfileRedirectView.as_view()),
    path("profile/<str:username>/", views.ProfileView.as_view(), name="profile"),
    path("profile/<str:username>/update/", views.ProfileUpdateView.as_view(), name="update_profile"),
    path("profile/<str:username>/image_update/", views.ProfileImageUploadView.as_view(), name="profile_image"),
    path("chat/<str:username>/", views.ChatView.as_view(), name="chat"),
]