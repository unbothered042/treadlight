from django.shortcuts import render

# Create your views here.

def homeView(request):
    username ="Paul"
    age = 25
    roles =[
        'member',
        'admin',
    ]
    return render(
        request, 
        template_name= 'index.html', 
        context={'name': username,'age': age, 'roles': roles})




def priceView(request):
    
    return render(request, "price.html" )