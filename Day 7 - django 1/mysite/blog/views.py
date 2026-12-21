from django.shortcuts import render, redirect
from .models import Post, Category, Comment
# Create your views here.
def index(request):
    queryset= Post.objects.all()
    return render(request, 'index.html', context={'posts': queryset})

def create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        if name and description:
            Category.objects.create(name=name, description=description)
            return redirect('index')
    return render(request, 'create.html', context={'error_message': "Please fill the values"})