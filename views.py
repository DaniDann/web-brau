from .models import Room, Reservation
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.core.mail import send_mail
from django.contrib import messages
from .models import Room, ContactMessage, CustomUser

@login_required # Paso 2: Solo usuarios registrados
def reservaciones(request):
    rooms = Room.objects.filter(is_active=True)
    
    if request.method == 'POST':
        room_ids = request.POST.getlist('rooms')
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        
        # 1. Validar disponibilidad
        # Buscamos reservaciones existentes que se crucen con las fechas solicitadas
        overlap = Reservation.objects.filter(
            rooms__id__in=room_ids,
            check_in__lt=check_out, 
            check_out__gt=check_in
        )
        
        if overlap.exists():
            messages.error(request, "Lo sentimos, una o más habitaciones ya están reservadas en esas fechas.")
            return render(request, 'reservaciones.html', {'rooms': rooms})
        
        # 2. Si hay disponibilidad, procedemos al formulario de pago (simulado)
        # Aquí guardaríamos los datos temporalmente en la sesión
        request.session['temp_reservation'] = {
            'room_ids': room_ids,
            'check_in': check_in,
            'check_out': check_out,
            'email': request.POST.get('email_pago')
        }
        return redirect('pago')

    return render(request, 'reservaciones.html', {'rooms': rooms})

@login_required
def procesar_pago(request):
    data = request.session.get('temp_reservation')
    if request.method == 'POST':
        # Aquí procesarías la tarjeta (número, cvv, etc.)
        # Paso 3: Almacenar en la BD
        nueva_reserva = Reservation.objects.create(
            user=request.user,
            check_in=data['check_in'],
            check_out=data['check_out'],
            total_price=0 # Calcular sumando precios de habitaciones
        )
        nueva_reserva.rooms.set(data['room_ids'])
        
        # Enviar correo de confirmación
        send_mail(
            'Confirmación de Reserva - Quinta Dalam',
            f'Tu reserva para las fechas {data["check_in"]} a {data["check_out"]} ha sido confirmada.',
            'admin@quintadalam.com',
            [data['email']],
            fail_silently=False,
        )
        
        del request.session['temp_reservation'] # Limpiar sesión
        return render(request, 'exito.html')
    
    return render(request, 'pago.html', {'data': data})

def index(request):
    return render(request, 'index.html')

def habitaciones(request):
    rooms = Room.objects.filter(is_active=True).prefetch_related('images')
    return render(request, 'habitaciones.html', {'rooms': rooms})

def conocenos(request):
    return render(request, 'conocenos.html')

def contactanos(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        ContactMessage.objects.create(name=name, email=email, message=message)
        messages.success(request, "¡Gracias! Tu mensaje ha sido enviado.")
        return redirect('contactanos')
    return render(request, 'contactanos.html')

# --- MÓDULOS DE AUTENTICACIÓN ---

def registro(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        nombre = request.POST.get('first_name')
        password = request.POST.get('password')
        # Crear usuario cifrando la contraseña automáticamente con create_user
        user = CustomUser.objects.create_user(email=email, username=email, first_name=nombre, password=password)
        
        # Enviar correo de confirmación
        send_mail(
            'Bienvenido a Quinta Dalam',
            f'Hola {nombre}, tu registro ha sido exitoso.',
            'admin@quintadalam.com',
            [email],
            fail_silently=True,
        )
        login(request, user) # Iniciar sesión automáticamente
        return redirect('index')
    return render(request, 'registro.html')

def iniciar_sesion(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, "Correo o contraseña incorrectos.")
    return render(request, 'login.html')

def cerrar_sesion(request):
    logout(request)
    return redirect('index')

# --- VALIDACIONES AJAX ---

def validate_email(request):
    email = request.GET.get('email', None)
    # Verifica si el correo ya existe o si tiene formato inválido básico
    is_taken = CustomUser.objects.filter(email=email).exists()
    is_valid = '@' in str(email) and '.' in str(email) and not is_taken
    return JsonResponse({'is_valid': is_valid})