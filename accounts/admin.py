
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'username',
        'first_name',
        'last_name',
        'email',
        'phone_number',
        'is_staff',
        'is_active',
    )

    fieldsets = UserAdmin.fieldsets + (
        ('Additional Information', {
            'fields': ('phone_number',)
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Personal Information', {
            'fields': (
                'first_name',
                'last_name',
                'email',
            )
        }),
        ('Additional Information', {
            'fields': ('phone_number',)
        }),
    )
