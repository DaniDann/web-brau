from django.db import models
from django.contrib.auth.models import AbstractUser

# Paso 2: Modelo de usuario personalizado
class CustomUser(AbstractUser):
    # Django ya cifra la contraseña y maneja la sesión automáticamente
    email = models.EmailField(unique=True)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    def __str__(self):
        return self.email

# Paso 1 y 3: Módulo de Habitaciones
class Room(models.fields.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    cover_image = models.ImageField(upload_to='rooms/covers/')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class RoomImage(models.Model):
    room = models.ForeignKey(Room, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='rooms/carousel/')

# Módulo de Reservaciones
class Reservation(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    rooms = models.ManyToManyField(Room)
    check_in = models.DateField()
    check_out = models.DateField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    # Aquí podrías añadir campos de estado (Pagada, Pendiente, etc.)

# Módulo Contáctanos (Comentarios)
class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)