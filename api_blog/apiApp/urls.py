from django.urls import path, re_path, include
from . import views as vw
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register(r'blog-viewset', vw.BlogViewSet, basename='blogviewset')

urlpatterns = [
    path('blogs/', vw.blog_list),
    path('blogs/<int:id>/', vw.blog_detail),
    re_path(r'^blog-apiview(?:/(?P<id>\d+))?/$', vw.BlogAPIView.as_view()),
    re_path(r'^blog-view(?:/(?P<pk>\d+))?/$', vw.BlogView.as_view()),
    re_path(r'^blog-mixin(?:/(?P<pk>\d+))?/$', vw.BlogMixinView.as_view()),
    path('', include(router.urls)),


]
