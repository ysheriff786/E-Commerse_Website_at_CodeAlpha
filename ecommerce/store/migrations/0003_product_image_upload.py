from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('store', '0002_product_is_featured_product_rating_and_more'),
    ]

    operations = [
        migrations.RenameField(
            model_name='product',
            old_name='image',
            new_name='image_url',
        ),
        migrations.AlterField(
            model_name='product',
            name='image_url',
            field=models.URLField(
                blank=True,
                help_text='Optional: used when no image is uploaded (for example, the seeded catalog photos).',
                max_length=500,
                verbose_name='Image URL fallback',
            ),
        ),
        migrations.AddField(
            model_name='product',
            name='image',
            field=models.ImageField(blank=True, upload_to='products/'),
        ),
    ]
