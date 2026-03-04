from django.urls import path
from . import views

urlpatterns = [
    path('add/<slug:slug>/', views.add_to_cart, name='add_to_cart'),
    path('', views.view_cart, name='view_cart'),
    path('clear/', views.clear_cart, name='clear_cart'),
    path('remove/<slug:slug>/', views.remove_from_cart, name='remove_from_cart'),
    path('increase/<slug:slug>/', views.increase_quantity, name='increase_quantity'),
    path('decrease/<slug:slug>/', views.decrease_quantity, name='decrease_quantity'),

]