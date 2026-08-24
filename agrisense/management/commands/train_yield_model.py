from django.core.management.base import BaseCommand

from agrisense.services.yield_prediction import train_and_save_yield_model


class Command(BaseCommand):
    help = "Train the yield prediction model from crop history."

    def handle(self, *args, **options):
        model_path, record_count = train_and_save_yield_model()
        self.stdout.write(
            self.style.SUCCESS(
                f"Yield model trained on {record_count} records and saved to {model_path}."
            )
        )
