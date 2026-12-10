from django.urls import path
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework_simplejwt.views import TokenRefreshView

from .views import LoginView, MeView, RegisterView

RefreshView = extend_schema_view(post=extend_schema(tags=["auth"]))(TokenRefreshView)

auth_urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("refresh/", RefreshView.as_view(), name="auth-refresh"),
]

users_urlpatterns = [
    path("me/", MeView.as_view(), name="users-me"),
]
