from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MeView, PostViewSet, RegistrationView


router = DefaultRouter()
router.register("posts", PostViewSet, basename="post")

urlpatterns = [
    path("register/", RegistrationView.as_view(), name="register"),
    path("me/", MeView.as_view(), name="me"),
    path("", include(router.urls)),
]
