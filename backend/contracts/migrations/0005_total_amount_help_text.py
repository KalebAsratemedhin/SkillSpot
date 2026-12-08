import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('contracts', '0004_currency_default_usd'),
    ]

    operations = [
        migrations.AlterField(
            model_name='contract',
            name='total_amount',
            field=models.DecimalField(
                decimal_places=2,
                help_text='Total contract amount (fixed price); 0 for hourly contracts',
                max_digits=10,
                validators=[django.core.validators.MinValueValidator(0)],
            ),
        ),
    ]
