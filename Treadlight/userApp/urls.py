from django.urls import path
from .views import SignupView, profileview, editprofileview, allUsersview, homeview

urlpatterns = [
    path('', homeview, name='home'),
    path('signup/', SignupView.as_view(), name='signup'),
    path('profile/<int:id>/', profileview, name='profile'),
    path('profile/edit/<int:id>/', editprofileview, name='editprofile'),
    path('users/', allUsersview, name='allusers'),
]