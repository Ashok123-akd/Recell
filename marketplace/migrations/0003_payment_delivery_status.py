from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("marketplace", "0002_payment")]

    operations = [
        migrations.AddField(
            model_name="payment",
            name="delivery_status",
            field=models.CharField(
                choices=[
                    ("payment_pending", "Payment awaiting verification"),
                    ("processing", "Preparing your order"),
                    ("dispatched", "Out for delivery"),
                    ("delivered", "Delivered"),
                ],
                default="payment_pending",
                max_length=20,
            ),
        ),
    ]
