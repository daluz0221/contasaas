from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Tenant


class UserModelTests(TestCase):
    def test_user_uses_email_as_login_identifier(self):
        user = get_user_model().objects.create_user(
            email="cliente@example.com",
            password="test-password",
        )

        self.assertEqual(user.email, "cliente@example.com")
        self.assertEqual(user.USERNAME_FIELD, "email")
        self.assertNotIn("username", [field.name for field in user._meta.fields])

    def test_superuser_flags_are_required(self):
        user = get_user_model().objects.create_superuser(
            email="admin@example.com",
            password="test-password",
        )

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)


class TenantFoundationTests(TestCase):
    def test_client_user_can_belong_to_one_tenant(self):
        tenant = Tenant.objects.create(name="Contaluz")
        user = get_user_model().objects.create_user(
            email="cliente@contaluz.test",
            password="test-password",
            tenant=tenant,
        )

        self.assertEqual(user.tenant, tenant)
        self.assertEqual(list(tenant.users.all()), [user])

    def test_two_tenants_can_coexist_for_isolation_tests(self):
        tenant_a = Tenant.objects.create(name="Contaluz")
        tenant_b = Tenant.objects.create(name="Otro contador")

        self.assertNotEqual(tenant_a.pk, tenant_b.pk)
        self.assertNotEqual(tenant_a.slug, tenant_b.slug)
