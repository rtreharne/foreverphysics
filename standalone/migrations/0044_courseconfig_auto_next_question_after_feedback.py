from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ("standalone", "0043_questionbankitem_archived_status_and_metadata"),
    ]

    operations = [
        migrations.AddField(
            model_name="courseconfig",
            name="auto_generate_next_question_after_feedback",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="courseconfig",
            name="auto_next_question_wait_mean_seconds",
            field=models.FloatField(
                default=5.0,
                validators=[django.core.validators.MinValueValidator(0.0), django.core.validators.MaxValueValidator(300.0)],
            ),
        ),
    ]
