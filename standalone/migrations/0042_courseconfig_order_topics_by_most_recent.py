from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("standalone", "0041_anonymouscoursefeedbackresponse"),
    ]

    operations = [
        migrations.AddField(
            model_name="courseconfig",
            name="order_topics_by_most_recent",
            field=models.BooleanField(default=True),
        ),
    ]
