from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product
from .forms import ProductForm
from django.core.paginator import Paginator

# Create your views here.



def product_list(request):
    products = Product.objects.all()
    query = request.GET.get('query')
    gender = request.GET.get('gender')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    sort = request.GET.get('sort')

    # SEARCH FILTER
    if query:
        products = products.filter(name__icontains=query)

    # GENDER FILTER
    if gender:
        products = products.filter(gender=gender)

    # PRICE RANGE FILTER
    if min_price:
        products = products.filter(price__gte=min_price)

    if max_price:
        products = products.filter(price__lte=max_price)

    # SORTING
    if sort == "low-high":
        products = products.order_by('price')
    elif sort == "high-low":
        products = products.order_by('-price')
    elif sort == "newest":
        products = products.order_by('-id')
    elif sort == "oldest":
        products = products.order_by('id')

    paginator = Paginator(products, 12) 
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)

    context = {
        'products': products,
    }
    return render(request, 'product/product_list.html', context)

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'product/product_detail.html', {'product': product})


@login_required
def add_product(request):
    if not request.user.is_staff:
        messages.error(request, 'You are not authorized to add products.')
        return redirect('product_list')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully.')
            return redirect('product_list')

    else:
        form = ProductForm()
    return render(request, 'product/add_product.html', {'form': form})


@login_required
def edit_product(request, slug):
    if not request.user.is_staff:
        messages.error(request, "You are not authorized to edit products.")
        return redirect('product_list')
    product = get_object_or_404(Product, slug=slug)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully.")
            return redirect('product_detail', slug=product.slug)
    else:
        form = ProductForm(instance=product)
    return render(request, 'product/edit_product.html', {'form': form, 'product': product})


@login_required
def delete_product(request, slug):
    if not request.user.is_staff:
        messages.error(request, "You are not authorized to delete products.")
        return redirect('product_list')

    product = get_object_or_404(Product, slug=slug)
    product.delete()
    messages.success(request, "Product deleted successfully.")
    return redirect('product_list')

