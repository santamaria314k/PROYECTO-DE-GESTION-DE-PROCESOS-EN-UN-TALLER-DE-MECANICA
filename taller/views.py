from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from django.utils import timezone
from .models import Cliente, Vehiculo, Servicio, DetalleServicio
from .forms import ClienteForm, VehiculoForm, ServicioForm, DetalleServicioForm


class IndexView(ListView):
    model = Servicio
    template_name = 'taller/index.html'
    context_object_name = 'servicios_recientes'

    def get_queryset(self):
        return Servicio.objects.select_related('vehiculo__cliente').order_by('-fecha_ingreso')[:10]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_clientes'] = Cliente.objects.count()
        context['total_vehiculos'] = Vehiculo.objects.count()
        context['servicios_pendientes'] = Servicio.objects.filter(estado='pendiente').count()
        context['servicios_en_proceso'] = Servicio.objects.filter(estado='en_proceso').count()
        context['ingresos_mes'] = Servicio.objects.filter(
            fecha_ingreso__month=timezone.now().month,
            estado__in=['completado', 'entregado']
        ).aggregate(total=Sum('costo_total'))['total'] or 0
        return context


class ClienteListView(ListView):
    model = Cliente
    template_name = 'taller/cliente_list.html'
    context_object_name = 'clientes'
    paginate_by = 10


class ClienteDetailView(DetailView):
    model = Cliente
    template_name = 'taller/cliente_detail.html'
    context_object_name = 'cliente'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['vehiculos'] = self.object.vehiculos.all()
        return context


class ClienteCreateView(CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'taller/form.html'
    success_url = reverse_lazy('cliente_list')

    def form_valid(self, form):
        messages.success(self.request, 'Cliente creado exitosamente.')
        return super().form_valid(form)


class ClienteUpdateView(UpdateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'taller/form.html'
    success_url = reverse_lazy('cliente_list')

    def form_valid(self, form):
        messages.success(self.request, 'Cliente actualizado exitosamente.')
        return super().form_valid(form)


class ClienteDeleteView(DeleteView):
    model = Cliente
    template_name = 'taller/confirm_delete.html'
    success_url = reverse_lazy('cliente_list')

    def form_valid(self, form):
        messages.success(self.request, 'Cliente eliminado exitosamente.')
        return super().form_valid(form)


class VehiculoListView(ListView):
    model = Vehiculo
    template_name = 'taller/vehiculo_list.html'
    context_object_name = 'vehiculos'
    paginate_by = 10

    def get_queryset(self):
        queryset = Vehiculo.objects.select_related('cliente')
        busqueda = self.request.GET.get('q')
        if busqueda:
            queryset = queryset.filter(placa__icontains=busqueda) | queryset.filter(marca__icontains=busqueda)
        return queryset


class VehiculoDetailView(DetailView):
    model = Vehiculo
    template_name = 'taller/vehiculo_detail.html'
    context_object_name = 'vehiculo'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['servicios'] = self.object.servicios.all()
        return context


class VehiculoCreateView(CreateView):
    model = Vehiculo
    form_class = VehiculoForm
    template_name = 'taller/form.html'
    success_url = reverse_lazy('vehiculo_list')

    def form_valid(self, form):
        messages.success(self.request, 'Vehículo registrado exitosamente.')
        return super().form_valid(form)


class VehiculoUpdateView(UpdateView):
    model = Vehiculo
    form_class = VehiculoForm
    template_name = 'taller/form.html'
    success_url = reverse_lazy('vehiculo_list')

    def form_valid(self, form):
        messages.success(self.request, 'Vehículo actualizado exitosamente.')
        return super().form_valid(form)


class VehiculoDeleteView(DeleteView):
    model = Vehiculo
    template_name = 'taller/confirm_delete.html'
    success_url = reverse_lazy('vehiculo_list')

    def form_valid(self, form):
        messages.success(self.request, 'Vehículo eliminado exitosamente.')
        return super().form_valid(form)


class ServicioListView(ListView):
    model = Servicio
    template_name = 'taller/servicio_list.html'
    context_object_name = 'servicios'
    paginate_by = 10

    def get_queryset(self):
        queryset = Servicio.objects.select_related('vehiculo__cliente')
        estado = self.request.GET.get('estado')
        if estado:
            queryset = queryset.filter(estado=estado)
        return queryset


class ServicioDetailView(DetailView):
    model = Servicio
    template_name = 'taller/servicio_detail.html'
    context_object_name = 'servicio'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['detalles'] = self.object.detalles.all()
        return context


class ServicioCreateView(CreateView):
    model = Servicio
    form_class = ServicioForm
    template_name = 'taller/form.html'
    success_url = reverse_lazy('servicio_list')

    def form_valid(self, form):
        messages.success(self.request, 'Orden de servicio creada exitosamente.')
        return super().form_valid(form)


class ServicioUpdateView(UpdateView):
    model = Servicio
    form_class = ServicioForm
    template_name = 'taller/form.html'
    success_url = reverse_lazy('servicio_list')

    def form_valid(self, form):
        messages.success(self.request, 'Orden de servicio actualizada exitosamente.')
        return super().form_valid(form)


class ServicioDeleteView(DeleteView):
    model = Servicio
    template_name = 'taller/confirm_delete.html'
    success_url = reverse_lazy('servicio_list')

    def form_valid(self, form):
        messages.success(self.request, 'Orden de servicio eliminada exitosamente.')
        return super().form_valid(form)


class DetalleServicioCreateView(CreateView):
    model = DetalleServicio
    form_class = DetalleServicioForm
    template_name = 'taller/form.html'

    def get_success_url(self):
        return reverse_lazy('servicio_detail', kwargs={'pk': self.object.servicio.pk})

    def form_valid(self, form):
        servicio_pk = self.kwargs['servicio_pk']
        form.instance.servicio_id = servicio_pk
        messages.success(self.request, 'Detalle agregado al servicio.')
        resultado = super().form_valid(form)
        servicio = Servicio.objects.get(pk=servicio_pk)
        total = servicio.detalles.aggregate(
            total=Sum(
                ExpressionWrapper(
                    F('cantidad') * F('costo_unitario'),
                    output_field=DecimalField(max_digits=10, decimal_places=2),
                )
            )
        )['total'] or 0
        servicio.costo_total = total
        servicio.save()
        return resultado

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['servicio'] = Servicio.objects.get(pk=self.kwargs['servicio_pk'])
        return context


class DetalleServicioDeleteView(DeleteView):
    model = DetalleServicio
    template_name = 'taller/confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy('servicio_detail', kwargs={'pk': self.object.servicio.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Detalle eliminado.')
        return super().form_valid(form)
