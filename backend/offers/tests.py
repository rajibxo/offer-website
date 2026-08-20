from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
)
class AdminAccessTests(TestCase):
    def setUp(self):
        self.username = "admin-test"
        self.password = "test-password-123"
        get_user_model().objects.create_superuser(username=self.username, password=self.password)

    def test_admin_login_reaches_marketplace_dashboard(self):
        response = self.client.post(
            f'{reverse("admin:login")}?next={reverse("admin:index")}',
            {"username": self.username, "password": self.password, "next": reverse("admin:index")},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, "Marketplace overview")
        self.assertContains(response, "Pending review")

    def test_backend_root_is_not_a_second_admin_portal(self):
        self.assertEqual(self.client.get("/").status_code, 404)

    def test_health_check_reaches_the_database(self):
        response = self.client.get(reverse("health_check"))
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"status": "ok"})


class EnsureAdminCommandTests(TestCase):
    @patch.dict(
        "os.environ",
        {
            "DJANGO_SUPERUSER_USERNAME": "configured-admin",
            "DJANGO_SUPERUSER_EMAIL": "admin@example.com",
            "DJANGO_SUPERUSER_PASSWORD": "configured-password-123",
            "DJANGO_SUPERUSER_SYNC_PASSWORD": "True",
        },
    )
    def test_command_creates_and_synchronizes_admin_credentials(self):
        call_command("ensure_admin")
        user = get_user_model().objects.get(username="configured-admin")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password("configured-password-123"))

        user.set_password("out-of-sync-password")
        user.save(update_fields=["password"])
        call_command("ensure_admin")
        user.refresh_from_db()
        self.assertTrue(user.check_password("configured-password-123"))
