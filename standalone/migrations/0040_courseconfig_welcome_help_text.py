from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("standalone", "0039_blockresource"),
    ]

    operations = [
        migrations.AddField(
            model_name="courseconfig",
            name="welcome_help_text",
            field=models.TextField(blank=True),
        ),
    ]
