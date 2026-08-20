import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the configured OfferKi superuser when it does not exist."

    def handle(self, *args, **options):
        username = os.getenv("DJANGO_SUPERUSER_USERNAME", "").strip()
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD", "")
        email = os.getenv("DJANGO_SUPERUSER_EMAIL", "").strip()
        sync_password = os.getenv("DJANGO_SUPERUSER_SYNC_PASSWORD", "False").lower() in {"1", "true", "yes", "on"}

        if not username or not password:
            self.stdout.write("Admin bootstrap skipped; username or password is not configured.")
            return

        user_model = get_user_model()
        user, created = user_model.objects.get_or_create(username=username, defaults={"email": email})
        changed_fields = []

        if not user.is_staff:
            user.is_staff = True
            changed_fields.append("is_staff")
        if not user.is_superuser:
            user.is_superuser = True
            changed_fields.append("is_superuser")
        if email and user.email != email:
            user.email = email
            changed_fields.append("email")
        if created or sync_password:
            user.set_password(password)
            changed_fields.append("password")

        if changed_fields:
            user.save()

        action = "created" if created else "synchronized" if sync_password else "verified"
        self.stdout.write(self.style.SUCCESS(f'Admin account "{username}" {action}.'))
