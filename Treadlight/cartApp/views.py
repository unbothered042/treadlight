from django.shortcuts import render, redirect, get_object_or_404
from productApp.models import Product
from django.contrib import messages

#Create your views here.



def add_to_cart(request, slug):
    product = Product.objects.get(slug=slug)
    cart = request.session.get('cart', {})

    # If item already in cart
    if slug in cart:
        # Check stock before adding
        if cart[slug]['quantity'] < product.stock:
            cart[slug]['quantity'] += 1
        else:
            messages.warning(request, f"Only {product.stock} items available in stock.")
    else:

        # Add new entry
        cart[slug] = {
            'name': product.name,
            'price': float(product.price),
            'quantity': 1,
            'slug': product.slug
        }
    request.session['cart'] = cart
    request.session.modified = True
    referer = request.META.get('HTTP_REFERER', '/')
    return redirect(referer)


def view_cart(request):
    # get raw cart from session (cart keys = product slugs)
    cart = request.session.get("cart", {})
    cart_items = []
    total = 0.0

    # iterate through session cart and build items for template
    for slug, item in cart.items():
        try:
            product = Product.objects.get(slug=slug)
        except Product.DoesNotExist:
            # remove missing product from cart and continue

            cart.pop(slug, None)
            request.session["cart"] = cart
            continue

        quantity = int(item.get("quantity", 0))
        price = float(item.get("price", 0.0))
        subtotal = quantity * price
        total += subtotal
        cart_items.append({
            "product": product,    
            "slug": slug,
            "name": item.get("name", product.name),
            "price": price,
            "quantity": quantity,
            "subtotal": subtotal,   
        })

    # ensure session was updated if items removed
    request.session["cart"] = cart
    request.session.modified = True

    context = {
        "cart_items": cart_items,
        "total": total,  
    }
    return render(request, "cart/cart.html", context)


def remove_from_cart(request, slug):
    cart = request.session.get('cart', {})
    if slug in cart:
        del cart[slug]

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('view_cart')



def clear_cart(request):
    request.session['cart'] = {}
    request.session.modified = True
    return redirect('view_cart')

def increase_quantity(request, slug):
    cart = request.session.get('cart', {})
    if slug in cart:
        product = Product.objects.get(slug=slug)
        if cart[slug]['quantity'] < product.stock:
            cart[slug]['quantity'] += 1
        else:
            messages.warning(request, f"Only {product.stock} items available in stock.")

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('view_cart')


def decrease_quantity(request, slug):
    cart = request.session.get('cart', {})
    if slug in cart:
        if cart[slug]['quantity'] > 1:
            cart[slug]['quantity'] -= 1
        else:
            del cart[slug]

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('view_cart')