from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.views import (
    TokenBlacklistView,
    TokenObtainPairView,
    TokenRefreshView,
)
from drf_spectacular.utils import extend_schema, extend_schema_view
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)


@extend_schema_view(
    post=extend_schema(
        tags=["Аутентификация"],
        summary="Завершить сессию",
    ),
)
class LogoutView(TokenBlacklistView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]


@extend_schema_view(
    post=extend_schema(
        tags=["Аутентификация"],
        summary="Получить пару JWT-токенов",
    ),
)
class TaggedTokenObtainPairView(TokenObtainPairView):
    pass


@extend_schema_view(
    post=extend_schema(
        tags=["Аутентификация"],
        summary="Обновить access-токен",
    ),
)
class TaggedTokenRefreshView(TokenRefreshView):
    pass


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
    path("api/token/", TaggedTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TaggedTokenRefreshView.as_view(), name="token_refresh"),
    path("api/logout/", LogoutView.as_view(), name="logout"),
    path("api/", include("api.urls")),
]
