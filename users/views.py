from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView
from django.contrib.auth import login
from django.http import JsonResponse
from .models import Profile
from django.contrib.auth.models import User
import uuid

from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .forms import RegistroForm


class CustomLoginView(LoginView):
    template_name = 'users/login.html'

def qr_login_view(request):
    # This view would generate a temporary session token for QR login
    # For now, let's just show a mockup or a simple implementation
    temp_token = uuid.uuid4()
    request.session['qr_auth_token'] = str(temp_token)
    return render(request, 'users/qr_login.html', {'token': temp_token})

def qr_login_status(request, token):
    # Check if this token has been "authorized" by a logged-in user
    # In a real app, you'd have a model `QRLoginRequest`
    # For this demo, let's simulate it.
    return JsonResponse({'status': 'pending'})

# Logic to "authorize" a QR from a mobile device (requires being logged in)
def authorize_qr(request, token):
    if request.user.is_authenticated:
        # Save authorization in DB/Cache
        return JsonResponse({'status': 'authorized'})
    return JsonResponse({'status': 'error'}, status=403)


def register_view(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)  # <-- Usamos tu nuevo formulario con Email
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'¡Cuenta creada con éxito para {username}! Ya puedes iniciar sesión.')
            return redirect('login')
    else:
        form = RegistroForm()  # <-- Usamos tu nuevo formulario con Email
    
    return render(request, 'users/register.html', {'form': form})
