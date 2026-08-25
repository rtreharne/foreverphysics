from django.db import migrations, models
import django.db.models.deletion
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ("standalone", "0040_courseconfig_welcome_help_text"),
    ]

    operations = [
        migrations.CreateModel(
            name="AnonymousCourseFeedbackResponse",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("prompt_key", models.CharField(max_length=80)),
                ("prompt_order", models.PositiveSmallIntegerField()),
                ("prompt_type", models.CharField(choices=[("likert", "Likert"), ("waq", "Written answer")], max_length=20)),
                ("prompt_text_snapshot", models.TextField()),
                (
                    "likert_value",
                    models.PositiveSmallIntegerField(
                        blank=True,
                        null=True,
                        validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)],
                    ),
                ),
                ("text_response", models.TextField(blank=True)),
                ("skipped", models.BooleanField(default=False)),
                ("flow_version", models.CharField(default="course-feedback-v1", max_length=40)),
                ("submitted_at", models.DateTimeField(auto_now_add=True)),
                (
                    "course",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="anonymous_feedback_responses",
                        to="standalone.course",
                    ),
                ),
            ],
            options={
                "ordering": ["-submitted_at", "-pk"],
            },
        ),
    ]
