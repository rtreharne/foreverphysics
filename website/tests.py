import importlib.util
import os
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import DatabaseError
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from standalone.models import Course, CourseConfig, CourseDemoAccess
from standalone.management.commands.export_legacy_data import replace_postgres_forbidden_nuls
from website.views import OCR_PHYSICS_COURSE_SLUG


class HealthCheckTests(TestCase):
    def test_health_check_reports_database_ready(self):
        response = self.client.get(reverse("website:health"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    @patch("website.views.connection.cursor", side_effect=DatabaseError("database unavailable"))
    def test_health_check_reports_database_failure_without_details(self, _cursor):
        response = self.client.get(reverse("website:health"))

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "unavailable"})
        self.assertNotContains(response, "database unavailable", status_code=503)


class LegacyDataExportTests(TestCase):
    def test_postgresql_forbidden_nuls_are_replaced_recursively_and_counted(self):
        replacement_counter = [0]

        result = replace_postgres_forbidden_nuls(
            {"text": "one\x00two", "nested": ["safe", {"value": "\x00"}]},
            replacement_counter,
        )

        self.assertEqual(result, {"text": "one\ufffdtwo", "nested": ["safe", {"value": "\ufffd"}]})
        self.assertEqual(replacement_counter, [2])


class RootHomepageTests(TestCase):
    def create_ocr_demo_course(self, *, demo_enabled=False):
        teacher = get_user_model().objects.create_user(
            username="ocrteacher",
            email="ocrteacher@example.com",
            password="password123",
            role="teacher",
        )
        course = Course.objects.create(
            teacher=teacher,
            title="A-Level Physics OCR",
            slug=OCR_PHYSICS_COURSE_SLUG,
            summary="OCR Physics demo course.",
        )
        CourseConfig.objects.create(course=course, demo_enabled=demo_enabled)
        access = CourseDemoAccess.objects.create(course=course)
        return course, access

    def test_root_renders_demo_landing_for_unauthenticated_users(self):
        _course, access = self.create_ocr_demo_course()

        response = self.client.get(reverse("website:home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "website/home.html")
        self.assertContains(response, "ForeverPhysics")
        self.assertContains(response, "Infinite A-Level physics practice")
        self.assertContains(response, "Immediate feedback and support")
        self.assertContains(response, "Step-by-step help when you get stuck")
        self.assertContains(response, "Opening OCR Physics demo", html=False)
        self.assertContains(response, 'data-home-loader', html=False)
        self.assertContains(response, f'data-redirect-url="{reverse("standalone:demo_practice", args=[access.token])}"', html=False)
        self.assertContains(response, 'data-delay-ms="15000"', html=False)
        self.assertNotContains(response, 'data-home-cta', html=False)
        self.assertNotContains(response, "Infinite A-Level Physics practice with instant feedback.")
        self.assertNotContains(response, "Sign in")
        self.assertNotContains(response, "Open dashboard")

    def test_root_renders_same_demo_landing_for_authenticated_users(self):
        _course, access = self.create_ocr_demo_course()
        user = get_user_model().objects.create_user(
            username="teacher",
            email="teacher@example.com",
            password="password123",
            role="teacher",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("website:home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "website/home.html")
        self.assertContains(response, "ForeverPhysics")
        self.assertContains(response, "Opening OCR Physics demo", html=False)
        self.assertContains(response, f'data-redirect-url="{reverse("standalone:demo_practice", args=[access.token])}"', html=False)
        self.assertContains(response, 'data-delay-ms="15000"', html=False)
        self.assertNotContains(response, 'data-home-cta', html=False)
        self.assertNotContains(response, "Open dashboard")
        self.assertNotContains(response, "Sign in")

    def test_root_enables_demo_mode_for_existing_ocr_course(self):
        course, access = self.create_ocr_demo_course(demo_enabled=False)

        response = self.client.get(reverse("website:home"))

        self.assertEqual(response.status_code, 200)
        course.config.refresh_from_db()
        self.assertTrue(course.config.demo_enabled)
        self.assertContains(response, f'data-redirect-url="{reverse("standalone:demo_practice", args=[access.token])}"', html=False)

    def test_root_returns_404_when_ocr_course_is_missing(self):
        response = self.client.get(reverse("website:home"))

        self.assertEqual(response.status_code, 404)


class AdminBootstrapCommandTests(TestCase):
    @patch.dict(
        os.environ,
        {
            "DJANGO_ADMIN_USERNAME": "renderadmin",
            "DJANGO_ADMIN_PASSWORD": "super-secret-pass",
        },
        clear=False,
    )
    def test_ensure_admin_user_creates_superuser(self):
        call_command("ensure_admin_user")

        user = get_user_model().objects.get(username="renderadmin")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password("super-secret-pass"))

    @patch.dict(
        os.environ,
        {
            "DJANGO_ADMIN_USERNAME": "renderadmin",
            "DJANGO_ADMIN_PASSWORD": "new-secret-pass",
        },
        clear=False,
    )
    def test_ensure_admin_user_updates_existing_superuser_password(self):
        user = get_user_model().objects.create_superuser(
            username="renderadmin",
            email="old@example.com",
            password="old-pass",
        )

        call_command("ensure_admin_user")

        user.refresh_from_db()
        self.assertTrue(user.check_password("new-secret-pass"))


class SettingsConfigurationTests(TestCase):
    def test_media_root_can_be_configured_with_environment_variable(self):
        settings_path = Path(__file__).resolve().parent.parent / "config" / "settings.py"
        spec = importlib.util.spec_from_file_location("config_settings_media_root_test", settings_path)
        module = importlib.util.module_from_spec(spec)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)

        with patch.dict(os.environ, {"MEDIA_ROOT": "/tmp/foreverphysics-media-test"}, clear=False):
            spec.loader.exec_module(module)

        self.assertEqual(module.MEDIA_ROOT, "/tmp/foreverphysics-media-test")

    def test_database_url_selects_postgresql_and_keeps_legacy_sqlite_readable(self):
        settings_path = Path(__file__).resolve().parent.parent / "config" / "settings.py"
        spec = importlib.util.spec_from_file_location("config_settings_database_url_test", settings_path)
        module = importlib.util.module_from_spec(spec)
        self.assertIsNotNone(spec.loader)

        with patch.dict(
            os.environ,
            {
                "DATABASE_URL": "postgresql://foreverphysics:secret@postgres.internal:5432/foreverphysics",
                "LEGACY_SQLITE_PATH": "/tmp/legacy-foreverphysics.sqlite3",
            },
            clear=False,
        ):
            spec.loader.exec_module(module)

        self.assertEqual(module.DATABASES["default"]["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(module.DATABASES["default"]["HOST"], "postgres.internal")
        self.assertTrue(module.DATABASES["default"]["CONN_HEALTH_CHECKS"])
        self.assertEqual(module.DATABASES["legacy_sqlite"]["ENGINE"], "django.db.backends.sqlite3")
        self.assertEqual(module.DATABASES["legacy_sqlite"]["NAME"], "/tmp/legacy-foreverphysics.sqlite3")
