
from decimal import Decimal

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Prefetch

from .models import Category, FoodItem, FoodAddon
from restaurants.models import Restaurant


def home(request):
    restaurants = Restaurant.objects.filter(is_active=True)

    categories = Category.objects.filter(
        is_active=True,
        restaurant__is_active=True
    )

    available_addons = FoodAddon.objects.filter(is_available=True)

    food_items = FoodItem.objects.filter(
        is_available=True,
        restaurant__is_active=True
    ).select_related(
        'restaurant', 'category'
    ).prefetch_related(
        Prefetch('addons', queryset=available_addons)
    )

    for food in food_items:
        # IMPORTANT: Keep this as a Python list, not a JSON string.
        food.addons_data = [
            {
                'id': addon.id,
                'name': addon.name,
                'price': str(addon.price),
            }
            for addon in food.addons.all()
        ]

        food.addons_script_id = f'addons-{food.id}'

    cart = request.session.get('cart', {})
    cart_items = cart.get('items', {})

    cart_count = 0
    for quantity in cart_items.values():
        try:
            cart_count += max(0, int(quantity))
        except (ValueError, TypeError):
            continue

    context = {
        'restaurants': restaurants,
        'categories': categories,
        'food_items': food_items,
        'cart_count': cart_count,
    }

    return render(request, 'food_menu/home.html', context)


def make_cart_key(food_id, addon_ids):
    addon_part = '-'.join(str(addon_id) for addon_id in addon_ids)
    return f'{food_id}_{addon_part or "none"}'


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
        try:
            return int(cart_key), []
        except (ValueError, TypeError):
            return None, []


def add_to_cart(request, food_id):
    if request.method != 'POST':
        return redirect('home')

    food = get_object_or_404(
        FoodItem,
        id=food_id,
        is_available=True,
        restaurant__is_active=True
    )

    cart = request.session.get('cart')

    if not cart:
        cart = {
            'restaurant_id': food.restaurant_id,
            'items': {}
        }

    if cart.get('restaurant_id') != food.restaurant_id:
        messages.error(
            request,
            'Your cart contains items from another restaurant. '
            'Please clear your cart first.'
        )
        return redirect(request.META.get('HTTP_REFERER', 'home'))

    selected_ids = request.POST.getlist('addons')

    valid_addons = FoodAddon.objects.filter(
        id__in=selected_ids,
        food_item=food,
        is_available=True
    ).order_by('id')

    addon_ids = [addon.id for addon in valid_addons]

    cart_key = make_cart_key(food.id, addon_ids)
    items = cart.setdefault('items', {})

    try:
        current_quantity = int(items.get(cart_key, 0))
    except (ValueError, TypeError):
        current_quantity = 0

    items[cart_key] = current_quantity + 1

    request.session['cart'] = cart
    request.session.modified = True

    messages.success(request, f'{food.name} added to cart!')

    return redirect(request.META.get('HTTP_REFERER', 'home'))


def cart(request):
    cart_data = request.session.get('cart', {})
    cart_items = cart_data.get('items', {})

    cart_products = []
    grand_total = Decimal('0.00')
    valid_items = {}

    for cart_key, raw_quantity in cart_items.items():
        food_id, addon_ids = parse_cart_key(cart_key)

        try:
            quantity = int(raw_quantity)
        except (ValueError, TypeError):
            continue

        if food_id is None or quantity <= 0:
            continue

        food = FoodItem.objects.filter(
            id=food_id,
            restaurant_id=cart_data.get('restaurant_id'),
            is_available=True,
            restaurant__is_active=True
        ).select_related('restaurant', 'category').first()

        if food is None:
            continue

        addons = list(FoodAddon.objects.filter(
            id__in=addon_ids,
            food_item=food,
            is_available=True
        ).order_by('id'))

        valid_addon_ids = [addon.id for addon in addons]
        normalized_key = make_cart_key(food.id, valid_addon_ids)

        addon_total = sum(
            (addon.price for addon in addons),
            Decimal('0.00')
        )

        unit_price = food.price + addon_total
        subtotal = unit_price * quantity
        grand_total += subtotal

        if normalized_key in valid_items:
            valid_items[normalized_key] += quantity
        else:
            valid_items[normalized_key] = quantity

        cart_products.append({
            'food': food,
            'addons': addons,
            'quantity': quantity,
            'unit_price': unit_price,
            'subtotal': subtotal,
            'cart_key': normalized_key,
        })

    if valid_items != cart_items:
        if valid_items:
            cart_data['items'] = valid_items
            request.session['cart'] = cart_data
        else:
            request.session.pop('cart', None)

        request.session.modified = True

    context = {
        'cart_products': cart_products,
        'grand_total': grand_total,
    }

    return render(request, 'food_menu/cart.html', context)


def update_cart(request, cart_key):
    if request.method != 'POST':
        return redirect('cart')

    cart_data = request.session.get('cart', {})
    items = cart_data.get('items', {})

    if cart_key not in items:
        return redirect('cart')

    try:
        quantity = int(items[cart_key])
    except (ValueError, TypeError):
        quantity = 0

    action = request.POST.get('action')

    if action == 'increase':
        quantity += 1
    elif action == 'decrease':
        quantity -= 1

    if quantity <= 0:
        items.pop(cart_key, None)
    else:
        items[cart_key] = quantity

    if items:
        cart_data['items'] = items
        request.session['cart'] = cart_data
    else:
        request.session.pop('cart', None)

    request.session.modified = True
    return redirect('cart')


def remove_from_cart(request, cart_key):
    if request.method != 'POST':
        return redirect('cart')

    cart_data = request.session.get('cart', {})
    items = cart_data.get('items', {})

    items.pop(cart_key, None)

    if items:
        cart_data['items'] = items
        request.session['cart'] = cart_data
    else:
        request.session.pop('cart', None)

    request.session.modified = True
    messages.success(request, 'Item removed from cart.')

    return redirect('cart')


def clear_cart(request):
    if request.method != 'POST':
        return redirect('cart')

    request.session.pop('cart', None)
    request.session.modified = True

    messages.success(request, 'Your cart has been cleared.')
    return redirect('cart')
