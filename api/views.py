from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import Post
from .permissions import IsOwnerOrReadOnly
from .serializers import PostSerializer, RegistrationSerializer, UserSerializer


@extend_schema_view(
    post=extend_schema(
        tags=["Аутентификация"],
        summary="Зарегистрировать пользователя",
    ),
)
class RegistrationView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]


@extend_schema_view(
    get=extend_schema(
        tags=["Профиль"],
        summary="Получить свой профиль",
    ),
)
class MeView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


@extend_schema_view(
    retrieve=extend_schema(tags=["Публикации"]),
    update=extend_schema(tags=["Публикации"]),
    partial_update=extend_schema(tags=["Публикации"]),
    destroy=extend_schema(tags=["Публикации"]),
)
class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("owner").all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    @extend_schema(
        tags=["Публикации"],
        summary="Получить список публикаций",
        description="Публичный список публикаций в порядке от новых к старым.",
        responses=PostSerializer(many=True),
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        tags=["Публикации"],
        summary="Создать публикацию",
        description="Автор назначается автоматически по JWT-токену.",
        request=PostSerializer,
        responses={201: PostSerializer},
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
