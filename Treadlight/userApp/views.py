from django.shortcuts import render, get_object_or_404, redirect
from django.views import generic
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import SignupForm, ProfileForm, UserForm
from .models import Profile
from productApp.models import Product

# Create your views here.

def homeview(request):
    products = Product.objects.filter(stock__gt=0).order_by('-created_at')[:6]
    return render(request, 'home.html', {'products': products})

# def homeview(request):
#     """Homepage with featured products"""
#     products = Product.objects.filter(stock__gt=0).order_by('-created_at')[:12]
#     context = {
#         'products': products,
#     }
#     return render(request, 'home.html', context)

class SignupView(generic.CreateView):
    form_class= SignupForm
    success_url= reverse_lazy('login')
    template_name= "registration/signup.html"


@login_required
def profileview(request, id):
    profile = Profile.objects.get(user_id= id)
    return render(request, 'profile.html', context={'profile': profile})



@login_required
def editprofileview(request, id):
    user = get_object_or_404(User, id=id)
    profile = get_object_or_404(Profile, user_id=id)

    if request.method == "POST":
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile, current_user=request.user) 
        user_form = UserForm(request.POST, instance=user)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile updated successfully.")
        else:
            messages.error(request, "Error occurred while updating profile. Please check form")
            
        return redirect('profile', id)

    else:
        profile_form = ProfileForm(instance=profile, current_user=request.user) 
        user_form = UserForm(instance=user)

        return render(request, template_name='editprofile.html', context={'user_form': user_form, 'profile_form': profile_form})

@login_required
def allUsersview(request):
    users = User.objects.all()
    return render(request, 'allUsers.html', context={'users': users})