from django.urls import path
from . import views

urlpatterns = [
    path('', views.payment_list, name='payment_list'),
    path('order/<int:order_id>/', views.payment_page, name='payment_page'),
    path('success/<int:payment_id>/', views.payment_success, name='payment_success'),
    path('pending/<int:payment_id>/', views.payment_pending, name='payment_pending'),
    path('verify/<int:payment_id>/', views.verify_payment, name='verify_payment'),
]