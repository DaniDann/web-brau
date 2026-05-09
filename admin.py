from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Room, RoomImage, Reservation, ContactMessage
# Esto permite al administrador ver y gestionar todo
admin.site.register(CustomUser)
admin.site.register(Room)
admin.site.register(RoomImage)
admin.site.register(Reservation)
admin.site.register(ContactMessage)

# 1. Visualizar todos los usuarios registrados
admin.site.register(CustomUser, UserAdmin)

# 2. Agregar imágenes de habitación directamente desde la vista de la habitación (CRUD en cascada)
class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 4 # Permite subir 4 imágenes simultáneamente

# 3. Modificar, agregar o eliminar habitaciones
@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_per_night', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
    inlines = [RoomImageInline] # Adjunta las imágenes al formulario de la habitación

# 4. Visualizar todos los comentarios enviados por los clientes
@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at')
    readonly_fields = ('name', 'email', 'message', 'created_at') # Evita que se alteren los comentarios

# Panel de reservaciones
@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'check_in', 'check_out', 'total_price', 'created_at')
    list_filter = ('check_in',)