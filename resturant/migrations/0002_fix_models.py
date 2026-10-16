# Generated manually to fix models

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('resturant', '0001_initial'),
    ]

    operations = [
        # Change Food.price from IntegerField to DecimalField
        migrations.AlterField(
            model_name='food',
            name='price',
            field=models.DecimalField(decimal_places=2, max_digits=10),
        ),
        # Make image optional
        migrations.AlterField(
            model_name='food',
            name='image',
            field=models.ImageField(blank=True, null=True, upload_to='images/resturant'),
        ),
        # Add related_name to CartItem.cart
        migrations.AlterField(
            model_name='cartitem',
            name='cart',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='items',
                to='resturant.cart'
            ),
        ),
        # Add unique_together
        migrations.AlterUniqueTogether(
            name='cartitem',
            unique_together={('cart', 'food')},
        ),
    ]
