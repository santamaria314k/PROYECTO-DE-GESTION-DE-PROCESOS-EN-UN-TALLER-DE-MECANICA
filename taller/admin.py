from django.contrib import admin
from .models import Cliente, Vehiculo, Servicio, DetalleServicio


class DetalleServicioInline(admin.TabularInline):
    model = DetalleServicio
    extra = 1


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'apellido', 'cedula', 'telefono', 'email')
    search_fields = ('nombre', 'apellido', 'cedula')
    list_filter = ('fecha_registro',)


@admin.register(Vehiculo)
class VehiculoAdmin(admin.ModelAdmin):
    list_display = ('placa', 'marca', 'modelo', 'anio', 'cliente', 'tipo')
    search_fields = ('placa', 'marca', 'modelo')
    list_filter = ('tipo', 'marca')
    list_select_related = ('cliente',)


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ('pk', 'vehiculo', 'estado', 'fecha_ingreso', 'costo_total')
    list_filter = ('estado', 'fecha_ingreso')
    search_fields = ('vehiculo__placa', 'descripcion_problema')
    inlines = [DetalleServicioInline]
    date_hierarchy = 'fecha_ingreso'


@admin.register(DetalleServicio)
class DetalleServicioAdmin(admin.ModelAdmin):
    list_display = ('descripcion', 'cantidad', 'costo_unitario', 'servicio')
    list_filter = ('servicio',)
