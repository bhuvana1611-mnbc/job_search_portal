from django.shortcuts import render, redirect
from .models import Company, Candidate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout, authenticate
from .forms import ApplyForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import time

# Home page
def home(request):
    companies = Company.objects.all()
    has_company = Company.objects.filter(user=request.user).exists() if request.user.is_authenticated else False
    return render(request, 'home.html', {'companies': companies, 'has_company': has_company})

# HR dashboard - only for users who have a company
@login_required(login_url='login')
def hr_view(request):
    has_company = Company.objects.filter(user=request.user).exists()
    if has_company:
        company = Company.objects.get(user=request.user)
        candidates = Candidate.objects.filter(company=company)
        return render(request, 'hr.html', {
            'candidates': candidates,
            'has_permission': True,
            'has_company': True
        })
    else:
        messages.error(request, "🚫 You don't have permission to view HR dashboard.")
        return redirect('home')

# Login
def loginUser(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        portal_type = request.POST.get('portal_type')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            if portal_type == 'hr':
                return redirect('hr')
            elif portal_type == 'jobseeker':
                return redirect('jobseeker')
            elif portal_type == 'admin':
                return redirect('/admin/')
            else:
                messages.error(request, 'Invalid portal type selected.')
        else:
            messages.error(request, 'Invalid username or password.')
        return redirect('login')
    return render(request, 'login.html')

# Logout
def logoutUser(request):
    logout(request)
    return redirect('login')

# Register user - auto create company (makes them HR)
def registerUser(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        currUser = form.save()
        Company.objects.create(user=currUser, name=currUser.username)
        messages.success(request, 'Registration successful! You can now login.')
        return redirect('login')
    elif request.method == 'POST':
        messages.error(request, 'Registration failed. Please check the form.')

    return render(request, 'register.html', {'form': form})

# Apply page
@login_required(login_url='login')
def applyPage(request):
    success = False
    form = ApplyForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        instance = form.save(commit=False)
        uploaded_file = request.FILES.get('resume')
        if uploaded_file:
            timestamp = int(time.time())
            ext = uploaded_file.name.split('.')[-1]
            new_filename = f"{request.user.username}_{timestamp}.{ext}"
            uploaded_file.name = new_filename
            instance.resume = uploaded_file

        instance.save()

        # Optional: link to HR's own company if exists
        hr_company = Company.objects.filter(user=request.user).first()
        if hr_company:
            instance.company.add(hr_company)

        success = True
        form = ApplyForm()
    elif request.method == 'POST':
        print(form.errors)

    has_company = Company.objects.filter(user=request.user).exists() if request.user.is_authenticated else False
    return render(request, 'apply.html', {'form': form, 'success': success, 'has_company': has_company})

# Jobseeker view
def jobseeker_view(request):
    companies = Company.objects.all()
    has_company = Company.objects.filter(user=request.user).exists() if request.user.is_authenticated else False
    return render(request, 'Jobseeker.html', {'companies': companies, 'has_company': has_company})

# About page
def about_view(request):
    return render(request, 'about.html')

# Navbar view (optional helper)
def navbar_view(request):
    has_company = Company.objects.filter(user=request.user).exists() if request.user.is_authenticated else False
    return render(request, 'navbar.html', {'has_company': has_company})

def main_view(request):
    return render(request, 'main.html')
