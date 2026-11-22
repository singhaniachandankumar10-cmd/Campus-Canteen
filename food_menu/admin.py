
from django.contrib import admin
from django.utils.html import format_html

from .models import Category, FoodItem, FoodAddon


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant')


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'restaurant',
        'category',
        'price',
        'is_vegetarian',
        'is_available',
        'image_preview',
    )

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="70" height="70" '
                'style="object-fit: cover; border-radius: 8px;" />',
                obj.image.url
            )
        return "No Image"

    image_preview.short_description = "Image"


@admin.register(FoodAddon)
class FoodAddonAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'food_item',
        'price',
        'is_available',
    )
    list_filter = ('is_available',)
    search_fields = ('name', 'food_item__name')
