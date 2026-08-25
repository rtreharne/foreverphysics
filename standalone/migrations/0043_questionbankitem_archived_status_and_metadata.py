from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("standalone", "0042_courseconfig_order_topics_by_most_recent"),
    ]

    operations = [
        migrations.AddField(
            model_name="questionbankitem",
            name="archived_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="questionbankitem",
            name="archived_from_status",
            field=models.CharField(blank=True, max_length=20),
        ),
        migrations.AddField(
            model_name="questionbankitem",
            name="objective_text_snapshot",
            field=models.TextField(blank=True),
        ),
        migrations.AlterField(
            model_name="questionbankitem",
            name="status",
            field=models.CharField(
                choices=[
                    ("draft", "Draft"),
                    ("approved", "Approved"),
                    ("flagged", "Flagged"),
                    ("archived", "Archived"),
                ],
                default="draft",
                max_length=20,
            ),
        ),
    ]
