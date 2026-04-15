from django.shortcuts import render, redirect
from .models import *
from django.contrib.auth import authenticate
from django.http import HttpResponse

# Create your views here.

def landing(request):
    if request.method == "POST":
        data = request.POST
        username = data.get('username')
        password = data.get('password')

        user = HR.objects.filter(username=username).first()
        if user is not None:
            if user.password == password:
                return redirect("/dashboard/")
            else:
                return HttpResponse("Wrong password", status=401)
        else:
            return HttpResponse("User not found.", status=401)
        
    return render(request, "HR/login.html")

def register(request):
    if request.method == "POST":
        data = request.POST
        HR.objects.create(
            username = data.get('username'),
            password = data.get('password')
        )
        return redirect("/")
    return render(request, "HR/register.html")
    
def forget(request):
    if request.method == "POST":
        data = request.POST
        user = HR.objects.filter(username=data.get('username')).first()
        if user is not None:
            return redirect(f"/reset?username={user.username}")
        else:
            return HttpResponse("User not found", status=401)
    return render(request, "HR/forget.html")

def reset(request):
    if request.method == "POST":
        data = request.POST
        username = request.GET.get('username')
        password = data.get('password')
        confirm_password = data.get('confirmPassword')
        if password == confirm_password:
            HR.objects.filter(username=username).update(password=confirm_password)
            return redirect("/")
        else:
            return HttpResponse("Passwords are not matching.", status=401)
    return render(request, "HR/reset.html")