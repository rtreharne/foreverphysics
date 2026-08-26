from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import connections


class Command(BaseCommand):
    help = "Compare model counts and primary keys between a source database and the target database."

    def add_arguments(self, parser):
        parser.add_argument("--source", default="legacy_sqlite")
        parser.add_argument("--target", default="default")

    def handle(self, *args, **options):
        source = options["source"]
        target = options["target"]
        unknown = [alias for alias in (source, target) if alias not in connections]
        if unknown:
            raise CommandError(f"Unknown database alias(es): {', '.join(unknown)}")
        if source == target:
            raise CommandError("Source and target database aliases must be different.")

        mismatches = []
        for model in apps.get_app_config("standalone").get_models():
            source_pks = list(model._default_manager.using(source).order_by("pk").values_list("pk", flat=True))
            target_pks = list(model._default_manager.using(target).order_by("pk").values_list("pk", flat=True))
            label = model._meta.label
            if source_pks != target_pks:
                mismatches.append(f"{label}: source={len(source_pks)}, target={len(target_pks)}")
            else:
                self.stdout.write(f"{label}: {len(source_pks)} row(s)")

        if mismatches:
            raise CommandError("Database copy verification failed:\n" + "\n".join(mismatches))
        self.stdout.write(self.style.SUCCESS("Database copy verification passed."))
