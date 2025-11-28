from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username").strip()
        password = request.POST.get("password").strip()

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # Redirect based on role
            if user.role == "admin":
                return redirect("/admin/")  # Or your admin dashboard URL
            elif user.role == "accountant":
                return redirect("payroll:accountant_dashboard")
            else:
                messages.error(request, "No dashboard assigned for this user.")
                return redirect("users_auth:login")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "users_auth/login.html")

def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect("users_auth:login")
