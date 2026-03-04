from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile

class SignupForm(UserCreationForm):

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2',
        ]

class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
        ]

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'address',
            'phone',
            'passport',
            'role',
        ]

    def __init__(self, *args, **kwargs):
        # Extract the current logged-in user
        current_user = kwargs.pop('current_user', None)
        super().__init__(*args, **kwargs)
        
        # Check if the CURRENT USER is staff/superuser (Django's built-in permissions)
        is_current_user_admin = False
        if current_user:
            # Check if user is staff or superuser
            is_current_user_admin = current_user.is_staff or current_user.is_superuser
        
        # Only disable 'role' field if current user is NOT staff/admin
        if not is_current_user_admin:
            self.fields['role'].disabled = True
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        
        # Sync Django's is_staff with profile role
        if profile.role == 'admin':
            profile.user.is_staff = True
        else:
            profile.user.is_staff = False
        
        if commit:
            profile.user.save()
            profile.save()
        
        return profile
