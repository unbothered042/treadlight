from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order, OrderItem
from productApp.models import Product
from .forms import OrderForm
from django.core.paginator import Paginator

# Create your views here.

@login_required
def order_list(request):
    if request.user.is_staff:
        # Admin sees all orders
        orders = Order.objects.all()
    else:
        # Regular user sees only their orders
        orders = Order.objects.filter(user=request.user)
    
    # Filters
    status = request.GET.get('status')
    sort = request.GET.get('sort')
    
    if status:
        orders = orders.filter(status=status)
    
    # Sorting
    if sort == 'newest':
        orders = orders.order_by('-created_at')
    elif sort == 'oldest':
        orders = orders.order_by('created_at')
    elif sort == 'high-low':
        orders = orders.order_by('-total_amount')
    elif sort == 'low-high':
        orders = orders.order_by('total_amount')
    
    paginator = Paginator(orders, 10)
    page_number = request.GET.get('page')
    orders = paginator.get_page(page_number)
    
    context = {
        'orders': orders,
    }
    return render(request, 'order/order_list.html', context)


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    
    # Check authorization
    if not request.user.is_staff and order.user != request.user:
        messages.error(request, 'You are not authorized to view this order.')
        return redirect('order_list')
    
    return render(request, 'order/order_detail.html', {'order': order})


@login_required
def create_order(request):
    cart = request.session.get('cart', {})
    
    if not cart:
        messages.warning(request, 'Your cart is empty.')
        return redirect('view_cart')
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            # Calculate total
            total = 0.0
            for slug, item in cart.items():
                quantity = int(item.get('quantity', 0))
                price = float(item.get('price', 0.0))
                total += quantity * price
            
            # Create order
            order = form.save(commit=False)
            order.user = request.user
            order.total_amount = total
            order.save()
            
            # Create order items and update stock
            for slug, item in cart.items():
                try:
                    product = Product.objects.get(slug=slug)
                    quantity = int(item.get('quantity', 0))
                    
                    # Check stock availability
                    if product.stock < quantity:
                        messages.error(request, f'Insufficient stock for {product.name}')
                        order.delete()
                        return redirect('view_cart')
                    
                    # Create order item
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        price=item.get('price', 0.0),
                        quantity=quantity
                    )
                    
                    # Reduce stock
                    product.stock -= quantity
                    product.save()
                    
                except Product.DoesNotExist:
                    continue
            
            # Clear cart
            request.session['cart'] = {}
            request.session.modified = True
            
            messages.success(request, 'Order placed successfully!')
            return redirect('order_detail', order_id=order.id)
    else:
        form = OrderForm()
    
    # Calculate cart items for display
    cart_items = []
    total = 0.0
    
    for slug, item in cart.items():
        try:
            product = Product.objects.get(slug=slug)
        except Product.DoesNotExist:
            continue
        
        quantity = int(item.get('quantity', 0))
        price = float(item.get('price', 0.0))
        subtotal = quantity * price
        total += subtotal
        
        cart_items.append({
            'product': product,
            'name': item.get('name'),
            'price': price,
            'quantity': quantity,
            'subtotal': subtotal,
        })
    
    context = {
        'form': form,
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'order/create_order.html', context)


@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    
    # Check authorization
    if not request.user.is_staff and order.user != request.user:
        messages.error(request, 'You are not authorized to cancel this order.')
        return redirect('order_list')
    
    # Only pending orders can be cancelled
    if order.status != 'pending':
        messages.error(request, 'Only pending orders can be cancelled.')
        return redirect('order_detail', order_id=order.id)
    
    # Restore stock
    for item in order.items.all():
        if item.product:
            item.product.stock += item.quantity
            item.product.save()
    
    order.status = 'cancelled'
    order.save()
    
    messages.success(request, 'Order cancelled successfully.')
    return redirect('order_detail', order_id=order.id)


@login_required
def update_order_status(request, order_id):
    if not request.user.is_staff:
        messages.error(request, 'You are not authorized to update order status.')
        return redirect('order_list')
    
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save()
            messages.success(request, 'Order status updated successfully.')
        else:
            messages.error(request, 'Invalid status.')
    
    return redirect('order_detail', order_id=order.id)