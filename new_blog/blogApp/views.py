from django.shortcuts import render
from .models import Blog

# Create your views here.

def blogview(request):
    # blogs = Blog.objects.all()
    blogs = Blog.objects.all().order_by('-created_at')
    # blogs = Blog.objects.filter(id=1)
    # blogs = Blog.objects.filter(author=1)
    # blogs = Blog.objects.get(id=1)
    # print(blogs)

    return render(request, "blog.html", context={'blogs': blogs})