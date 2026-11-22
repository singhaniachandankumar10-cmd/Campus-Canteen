
from django.db import models
from django.core.exceptions import ValidationError
from restaurants.models import Restaurant


class Category(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name='categories'
    )

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"


class FoodItem(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name='food_items'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='food_items'
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    image = models.ImageField(
        upload_to='food_items/',
        blank=True,
        null=True
    )

    is_vegetarian = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()

        if (
            self.restaurant_id
            and self.category_id
            and self.category.restaurant_id != self.restaurant_id
        ):
            raise ValidationError({
                'category': (
                    'This category does not belong '
                    'to the selected restaurant.'
                )
            })

    def __str__(self):
        return self.name


class FoodAddon(models.Model):
    food_item = models.ForeignKey(
        FoodItem,
        on_delete=models.CASCADE,
        related_name='addons'
    )

    name = models.CharField(max_length=100)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.food_item.name} - {self.name}"
