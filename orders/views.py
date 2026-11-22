
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404

from food_menu.models import FoodItem, FoodAddon
from restaurants.models import Restaurant

from .models import Order, OrderItem, OrderItemAddon


def parse_cart_key(cart_key):
    try:
        food_part, addon_part = str(cart_key).split('_', 1)
        food_id = int(food_part)

        if addon_part == 'none':
            addon_ids = []
        else:
            addon_ids = [int(value) for value in addon_part.split('-')]

        return food_id, addon_ids

    except (ValueError, TypeError):
        return None, []


def get_checkout_data(request):
    cart_data = request.session.get('cart', {})
    cart_items = cart_data.get('items', {})
    restaurant_id = cart_data.get('restaurant_id')

    if not cart_items or not restaurant_id:
        return None, [], Decimal('0.00'), 'Your cart is empty.'

    restaurant = Restaurant.objects.filter(
        id=restaurant_id,
        is_active=True
    ).first()

    if restaurant is None:
        return None, [], Decimal('0.00'), 'This restaurant is unavailable.'

    products = []
    grand_total = Decimal('0.00')

    for cart_key, raw_quantity in cart_items.items():
        food_id, addon_ids = parse_cart_key(cart_key)

        try:
            quantity = int(raw_quantity)
        except (ValueError, TypeError):
            return None, [], Decimal('0.00'), 'Invalid cart quantity. Please check your cart.'

        if food_id is None or quantity <= 0:
            return None, [], Decimal('0.00'), 'Invalid cart item. Please check your cart.'

        food = FoodItem.objects.filter(
            id=food_id,
            restaurant=restaurant,
            is_available=True
        ).first()

        if food is None:
            return None, [], Decimal('0.00'), 'A food item is no longer available. Please check your cart.'

        addons = list(FoodAddon.objects.filter(
            id__in=addon_ids,
            food_item=food,
            is_available=True
        ).order_by('id'))

        if len(addons) != len(set(addon_ids)):
            return None, [], Decimal('0.00'), 'A selected add-on is unavailable. Please check your cart.'

        addon_total = sum(
            (addon.price for addon in addons),
            Decimal('0.00')
        )

        unit_price = food.price + addon_total
        subtotal = unit_price * quantity
        grand_total += subtotal

        products.append({
            'food': food,
            'addons': addons,
            'quantity': quantity,
            'unit_price': unit_price,
            'subtotal': subtotal,
        })

    return restaurant, products, grand_total, None


@login_required(login_url='login')
def checkout(request):
    restaurant, products, grand_total, error = get_checkout_data(request)

    if error:
        messages.error(request, error)
        return redirect('cart')

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        delivery_address = request.POST.get('delivery_address', '').strip()
        order_type = request.POST.get('order_type', '').strip()

        valid_order_types = [
            choice[0] for choice in Order.ORDER_TYPE_CHOICES
        ]

        if not customer_name or not phone:
            messages.error(request, 'Please enter your name and phone number.')
            return redirect('checkout')

        if order_type not in valid_order_types:
            messages.error(request, 'Please select a valid order type.')
            return redirect('checkout')

        if order_type == 'delivery' and not delivery_address:
            messages.error(request, 'Please enter your delivery address.')
            return redirect('checkout')

        # Recheck cart data immediately before saving the order.
        restaurant, products, grand_total, error = get_checkout_data(request)

        if error:
            messages.error(request, error)
            return redirect('cart')

        with transaction.atomic():
            order = Order.objects.create(
                customer=request.user,
                restaurant=restaurant,
                customer_name=customer_name,
                phone=phone,
                delivery_address=(
                    delivery_address if order_type == 'delivery' else ''
                ),
                order_type=order_type,
                total_amount=grand_total,
            )

            for product in products:
                food = product['food']

                order_item = OrderItem.objects.create(
                    order=order,
                    food_item=food,
                    item_name=food.name,
                    price=food.price,
                    quantity=product['quantity'],
                )

                for addon in product['addons']:
                    OrderItemAddon.objects.create(
                        order_item=order_item,
                        food_addon=addon,
                        name=addon.name,
                        price=addon.price,
                    )

            order.update_total()

        request.session.pop('cart', None)
        request.session.modified = True

        messages.success(
            request,
            'Your order has been placed successfully!'
        )

        return redirect('order_success', order_id=order.id)

    user = request.user

    context = {
        'restaurant': restaurant,
        'products': products,
        'grand_total': grand_total,
        'customer_name': user.get_full_name() or user.username,
        'phone': user.phone_number,
    }

    return render(request, 'orders/checkout.html', context)


@login_required(login_url='login')
def order_success(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        customer=request.user
    )

    return render(request, 'orders/order_success.html', {
        'order': order
    })


# MY ORDERS PAGE
@login_required(login_url='login')
def my_orders(request):
    orders = Order.objects.filter(
        customer=request.user
    ).select_related(
        'restaurant'
    ).order_by('-created_at')

    return render(request, 'orders/my_orders.html', {
        'orders': orders
    })
