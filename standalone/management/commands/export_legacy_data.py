import json
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connections


def replace_postgres_forbidden_nuls(value, replacement_counter):
    if isinstance(value, str):
        count = value.count("\x00")
        if count:
            replacement_counter[0] += count
            return value.replace("\x00", "\ufffd")
        return value
    if isinstance(value, list):
        return [replace_postgres_forbidden_nuls(item, replacement_counter) for item in value]
    if isinstance(value, dict):
        return {
            replace_postgres_forbidden_nuls(key, replacement_counter): replace_postgres_forbidden_nuls(
                item, replacement_counter
            )
            for key, item in value.items()
        }
    return value


class Command(BaseCommand):
    help = "Export legacy application data to a PostgreSQL-compatible Django fixture."

    def add_arguments(self, parser):
        parser.add_argument("--source", default="legacy_sqlite")
        parser.add_argument("--output", required=True)

    def handle(self, *args, **options):
        source = options["source"]
        if source not in connections:
            raise CommandError(f"Unknown source database alias: {source}")

        output_path = Path(options["output"]).expanduser().resolve()
        if output_path.exists():
            raise CommandError(f"Refusing to overwrite existing export: {output_path}")
        if not output_path.parent.is_dir():
            raise CommandError(f"Export directory does not exist: {output_path.parent}")

        serialized = StringIO()
        call_command(
            "dumpdata",
            "standalone",
            "auth.group",
            database=source,
            use_natural_foreign_keys=True,
            use_natural_primary_keys=True,
            indent=2,
            stdout=serialized,
            verbosity=0,
        )
        payload = json.loads(serialized.getvalue())
        replacement_counter = [0]
        payload = replace_postgres_forbidden_nuls(payload, replacement_counter)

        with output_path.open("x", encoding="utf-8") as output_file:
            json.dump(payload, output_file, ensure_ascii=False, indent=2)
            output_file.write("\n")

        self.stdout.write(f"Exported {len(payload)} object(s) to {output_path}.")
        if replacement_counter[0]:
            self.stdout.write(
                self.style.WARNING(
                    "Replaced "
                    f"{replacement_counter[0]} PostgreSQL-forbidden NUL character(s) with Unicode replacement markers."
                )
            )
        else:
            self.stdout.write("No PostgreSQL-forbidden NUL characters were found.")
