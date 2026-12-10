"""Management command to seed the FitFlip demo account."""
from django.core.management.base import BaseCommand
from accounts.demo import seed_demo_account


class Command(BaseCommand):
    help = "Seed the FitFlip demo account with sample wardrobe, AI settings, and wear history."

    def handle(self, *args, **options):
        user = seed_demo_account()
        self.stdout.write(
            self.style.SUCCESS(f"Demo account ready: {user.email} (user_id={user.user_id})")
        )
