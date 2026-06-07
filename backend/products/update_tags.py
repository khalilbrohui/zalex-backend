# management/commands/update_tags.py

from django.core.management.base import BaseCommand
from products.models import Tag


class Command(BaseCommand):
    help = "Update tags dynamically based on certain criteria"

    def handle(self, *args, **kwargs):
        # Example: Update tags based on product count
        # You can replace this with your dynamic criteria
        tags = {
            "Bestseller": "Products that are bestsellers.",
            "New Arrival": "Recently added products.",
            # Add more dynamic tags based on your criteria
        }

        for name, description in tags.items():
            tag, created = Tag.objects.update_or_create(
                name=name, defaults={"description": description}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created tag: {tag.name}"))
            else:
                self.stdout.write(self.style.SUCCESS(f"Updated tag: {tag.name}"))
