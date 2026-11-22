
from decimal import Decimal

from django.db import models
from django.conf import settings

from restaurants.models import Restaurant
from food_menu.models import FoodItem, FoodAddon


class Order(models.Model):

    ORDER_TYPE_CHOICES = [
        ('pickup', 'Pickup'),
        ('delivery', 'Delivery'),
        ('dine_in', 'Dine In'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='orders'
    )

    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.PROTECT,
        related_name='orders'
    )

    customer_name = models.CharField(
        max_length=150,
        blank=True,
        default=''
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        default=''
    )

    delivery_address = models.TextField(
        blank=True,
        default=''
    )

    order_type = models.CharField(
        max_length=20,
        choices=ORDER_TYPE_CHOICES
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def update_total(self):

        total = Decimal('0.00')

        for item in self.items.prefetch_related('addons').all():

            addon_total = sum(
                (addon.price for addon in item.addons.all()),
                Decimal('0.00')
            )

            total += (item.price + addon_total) * item.quantity

        self.total_amount = total
        self.save(update_fields=['total_amount'])

    def __str__(self):
        return f"Order #{self.id} - {self.customer}"


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    food_item = models.ForeignKey(
        FoodItem,
        on_delete=models.PROTECT,
        related_name='order_items'
    )

    item_name = models.CharField(max_length=150)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    quantity = models.PositiveIntegerField(default=1)

    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        editable=False,
        default=0
    )

    def save(self, *args, **kwargs):

        self.subtotal = self.price * self.quantity

        update_fields = kwargs.get('update_fields')

        if update_fields is not None:
            kwargs['update_fields'] = set(update_fields) | {'subtotal'}

        super().save(*args, **kwargs)

        self.order.update_total()

    def delete(self, *args, **kwargs):

        order = self.order

        result = super().delete(*args, **kwargs)

        order.update_total()

        return result

    def __str__(self):
        return f"{self.item_name} x {self.quantity}"


class OrderItemAddon(models.Model):

    order_item = models.ForeignKey(
        OrderItem,
        on_delete=models.CASCADE,
        related_name='addons'
    )

    food_addon = models.ForeignKey(
        FoodAddon,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    name = models.CharField(max_length=100)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def save(self, *args, **kwargs):

        super().save(*args, **kwargs)

        self.order_item.order.update_total()

    def delete(self, *args, **kwargs):

        order = self.order_item.order

        result = super().delete(*args, **kwargs)

        order.update_total()

        return result

    def __str__(self):
        return f"{self.name} - ₹{self.price}"
