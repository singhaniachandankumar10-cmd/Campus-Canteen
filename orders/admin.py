
from django.contrib import admin
from .models import Order, OrderItem, OrderItemAddon


class OrderItemAddonInline(admin.TabularInline):
    model = OrderItemAddon
    extra = 0


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

    fields = (
        'food_item',
        'item_name',
        'quantity',
        'price',
        'subtotal',
    )

    readonly_fields = ('subtotal',)

    show_change_link = True


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'customer',
        'customer_name',
        'phone',
        'restaurant',
        'order_type',
        'status',
        'total_amount',
        'created_at',
    )

    list_display_links = ('id',)

    list_editable = ('status',)

    list_filter = (
        'status',
        'order_type',
        'restaurant',
        'created_at',
    )

    search_fields = (
        'id',
        'customer__username',
        'customer__phone_number',
        'customer__first_name',
        'customer__last_name',
        'customer_name',
        'phone',
    )

    date_hierarchy = 'created_at'

    ordering = ('-created_at',)

    list_per_page = 25

    list_select_related = (
        'customer',
        'restaurant',
    )

    exclude = ('total_amount',)

    change_form_template = 'admin/orders/order/change_form.html'

    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = (
        'order',
        'item_name',
        'food_item',
        'price',
        'quantity',
        'subtotal',
    )

    list_filter = (
        'food_item',
        'order__status',
    )

    search_fields = (
        'item_name',
        'order__id',
        'order__customer__username',
    )

    ordering = ('-id',)

    list_per_page = 25

    list_select_related = (
        'order',
        'food_item',
    )

    readonly_fields = ('subtotal',)

    inlines = [OrderItemAddonInline]
