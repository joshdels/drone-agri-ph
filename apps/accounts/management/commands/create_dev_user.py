import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create the documented local-development login account."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Reset the development user's password to DEV_USER_PASSWORD.",
        )

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("create_dev_user is disabled when DEBUG is false.")

        username = os.environ.get("DEV_USER_USERNAME", "admin")
        password = os.environ.get("DEV_USER_PASSWORD", "admin12345!")
        User = get_user_model()
        user, created = User.objects.get_or_create(
            username=username,
            defaults={"is_staff": True, "is_superuser": True},
        )
        if created or options["reset"]:
            user.is_staff = True
            user.is_superuser = True
            user.set_password(password)
            user.save()
            action = "Created" if created else "Reset"
            self.stdout.write(self.style.SUCCESS(f"{action} development user {username}."))
        else:
            self.stdout.write(f"Development user {username} already exists; unchanged.")
