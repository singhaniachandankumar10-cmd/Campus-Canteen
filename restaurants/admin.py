from django.contrib import admin
from .models import Restaurant


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'phone_number',
        'email',
        'is_active',
        'created_at',
    )

    search_fields = ('name', 'phone_number')

    list_filter = ('is_active',)

    prepopulated_fields = {
        'slug': ('name',)
    }