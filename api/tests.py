from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase

from .models import Post


User = get_user_model()


class ApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="post-owner",
            password="secure-pass-123",
        )
        self.other_user = User.objects.create_user(
            username="other-user",
            password="secure-pass-456",
        )
        self.post = Post.objects.create(
            title="Existing post",
            content="Readable by everyone",
            owner=self.owner,
        )

    def test_jwt_token_pair_and_authenticated_me(self):
        response = self.client.post(
            "/api/token/",
            {"username": self.owner.username, "password": "secure-pass-123"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {response.data['access']}"
        )
        me_response = self.client.get("/api/me/")
        self.assertEqual(me_response.status_code, 200)
        self.assertEqual(me_response.data["username"], self.owner.username)

    def test_jwt_lifetimes_and_logout_blacklists_refresh_token(self):
        self.assertEqual(
            settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"],
            timedelta(minutes=15),
        )
        self.assertEqual(
            settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"],
            timedelta(days=7),
        )
        token_response = self.client.post(
            "/api/token/",
            {"username": self.owner.username, "password": "secure-pass-123"},
            format="json",
        )
        refresh_token = token_response.data["refresh"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}"
        )
        logout_response = self.client.post(
            "/api/logout/",
            {"refresh": refresh_token},
            format="json",
        )
        self.client.credentials()
        refresh_response = self.client.post(
            "/api/token/refresh/",
            {"refresh": refresh_token},
            format="json",
        )

        self.assertEqual(logout_response.status_code, 200)
        self.assertEqual(refresh_response.status_code, 401)

    def test_anonymous_can_read_but_cannot_create_posts(self):
        list_response = self.client.get("/api/posts/")
        create_response = self.client.post(
            "/api/posts/",
            {"title": "Anonymous", "content": "Should not be created"},
            format="json",
        )

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(create_response.status_code, 401)
        self.assertEqual(Post.objects.count(), 1)

    def test_authenticated_create_sets_owner_and_other_user_cannot_edit(self):
        self.client.force_authenticate(user=self.owner)
        create_response = self.client.post(
            "/api/posts/",
            {"title": "My post", "content": "Created with the API"},
            format="json",
        )

        self.assertEqual(create_response.status_code, 201)
        created_post = Post.objects.get(title="My post")
        self.assertEqual(created_post.owner, self.owner)
        self.assertEqual(create_response.data["owner"], self.owner.username)

        self.client.force_authenticate(user=self.other_user)
        update_response = self.client.patch(
            f"/api/posts/{self.post.id}/",
            {"title": "Changed by someone else"},
            format="json",
        )
        delete_response = self.client.delete(f"/api/posts/{self.post.id}/")

        self.assertEqual(update_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Existing post")

    def test_registration_requires_eight_character_password(self):
        short_password_response = self.client.post(
            "/api/register/",
            {"username": "short-password-user", "password": "short"},
            format="json",
        )
        self.assertEqual(short_password_response.status_code, 400)
        self.assertNotIn("short-password-user", User.objects.values_list("username", flat=True))

        response = self.client.post(
            "/api/register/",
            {"username": "new-user", "password": "long-enough-password"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)
        self.assertTrue(User.objects.get(username="new-user").check_password("long-enough-password"))

    def test_me_requires_authentication(self):
        response = self.client.get("/api/me/")
        self.assertEqual(response.status_code, 401)

    def test_moderator_can_delete_any_post_but_cannot_edit_it(self):
        moderator = User.objects.create_user(
            username="moderator-user",
            password="secure-pass-789",
        )
        moderator_group, _ = Group.objects.get_or_create(name="moderator")
        moderator.groups.add(moderator_group)
        self.client.force_authenticate(user=moderator)

        update_response = self.client.patch(
            f"/api/posts/{self.post.id}/",
            {"title": "Changed by moderator"},
            format="json",
        )
        delete_response = self.client.delete(f"/api/posts/{self.post.id}/")

        self.assertEqual(update_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 204)
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())
