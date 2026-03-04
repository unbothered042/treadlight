from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Payment
from orderApp.models import Order
from .forms import PaymentForm
from django.utils import timezone
import uuid

# Create your views here.

@login_required
def payment_page(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    
    # Check authorization
    if order.user != request.user:
        messages.error(request, 'You are not authorized to pay for this order.')
        return redirect('order_list')
    
    # Check if already paid
    if order.is_paid:
        messages.info(request, 'This order has already been paid.')
        return redirect('order_detail', order_id=order.id)
    
    # Check if payment already exists
    try:
        payment = Payment.objects.get(order=order)
    except Payment.DoesNotExist:
        payment = None
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment_method = form.cleaned_data['payment_method']
            
            # Create or update payment
            if payment:
                payment.payment_method = payment_method
                payment.status = 'pending'
            else:
                payment = Payment(
                    order=order,
                    user=request.user,
                    amount=order.total_amount,
                    payment_method=payment_method,
                )
            
            # Generate transaction ID
            payment.transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
            
            # Handle different payment methods
            if payment_method == 'card':
                # In production, integrate with payment gateway (Paystack, Flutterwave, etc.)
                card_number = request.POST.get('card_number', '')
                if card_number:
                    payment.card_last4 = card_number[-4:]
                payment.status = 'completed'
                
            elif payment_method == 'bank_transfer':
                # User will transfer manually and provide reference
                bank_reference = request.POST.get('bank_reference', '')
                payment.bank_reference = bank_reference
                payment.status = 'pending'
                
            elif payment_method == 'cash':
                # Cash on delivery
                payment.status = 'pending'
            
            payment.save()
            
            # Update order if payment completed
            if payment.status == 'completed':
                order.is_paid = True
                order.payment_date = timezone.now()
                order.status = 'processing'
                order.save()
                messages.success(request, 'Payment successful! Your order is being processed.')
                return redirect('payment_success', payment_id=payment.id)
            else:
                messages.info(request, 'Payment initiated. Please complete the payment process.')
                return redirect('payment_pending', payment_id=payment.id)
    else:
        initial_data = {}
        if payment:
            initial_data['payment_method'] = payment.payment_method
        form = PaymentForm(initial=initial_data)
    
    context = {
        'form': form,
        'order': order,
        'payment': payment,
    }
    return render(request, 'payment/payment_page.html', context)


@login_required
def payment_success(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)
    
    # Check authorization
    if payment.user != request.user:
        messages.error(request, 'You are not authorized to view this payment.')
        return redirect('order_list')
    
    context = {
        'payment': payment,
    }
    return render(request, 'payment/payment_success.html', context)


@login_required
def payment_pending(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)
    
    # Check authorization
    if payment.user != request.user:
        messages.error(request, 'You are not authorized to view this payment.')
        return redirect('order_list')
    
    context = {
        'payment': payment,
    }
    return render(request, 'payment/payment_pending.html', context)


@login_required
def payment_list(request):
    if request.user.is_staff:
        payments = Payment.objects.all()
    else:
        payments = Payment.objects.filter(user=request.user)
    
    # Filters
    status = request.GET.get('status')
    payment_method = request.GET.get('payment_method')
    
    if status:
        payments = payments.filter(status=status)
    
    if payment_method:
        payments = payments.filter(payment_method=payment_method)
    
    context = {
        'payments': payments,
    }
    return render(request, 'payment/payment_list.html', context)


@login_required
def verify_payment(request, payment_id):
    if not request.user.is_staff:
        messages.error(request, 'You are not authorized to verify payments.')
        return redirect('payment_list')
    
    payment = get_object_or_404(Payment, id=payment_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'approve':
            payment.status = 'completed'
            payment.order.is_paid = True
            payment.order.payment_date = timezone.now()
            payment.order.status = 'processing'
            payment.order.save()
            messages.success(request, 'Payment verified and approved.')
            
        elif action == 'reject':
            payment.status = 'failed'
            messages.warning(request, 'Payment rejected.')
        
        payment.save()
    
    return redirect('payment_list')