from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from .models import Cliente, Vehiculo, Servicio, DetalleServicio


def create_cliente(
    nombre='Juan',
    apellido='Pérez',
    cedula='12345678',
    telefono='3001234567',
    email='juan@test.com',
    direccion='Calle 10 #5-20',
):
    return Cliente.objects.create(
        nombre=nombre,
        apellido=apellido,
        cedula=cedula,
        telefono=telefono,
        email=email,
        direccion=direccion,
    )


def create_vehiculo(
    cliente,
    placa='ABC123',
    marca='Chevrolet',
    modelo='Spark GT',
    anio=2022,
    tipo='auto',
    kilometraje=15000,
):
    return Vehiculo.objects.create(
        cliente=cliente,
        placa=placa,
        marca=marca,
        modelo=modelo,
        anio=anio,
        tipo=tipo,
        kilometraje=kilometraje,
    )


def create_servicio(
    vehiculo,
    descripcion_problema='Cambio de aceite y filtros',
    estado='pendiente',
):
    return Servicio.objects.create(
        vehiculo=vehiculo,
        descripcion_problema=descripcion_problema,
        estado=estado,
    )


def create_detalle(
    servicio,
    descripcion='Aceite 10W40',
    cantidad=1,
    costo_unitario=Decimal('85000.00'),
):
    return DetalleServicio.objects.create(
        servicio=servicio,
        descripcion=descripcion,
        cantidad=cantidad,
        costo_unitario=costo_unitario,
    )


class ClienteModelTest(TestCase):
    def setUp(self):
        self.cliente = create_cliente()

    def test_cliente_str(self):
        self.assertEqual(str(self.cliente), 'Juan Pérez')

    def test_cliente_creation(self):
        self.assertEqual(Cliente.objects.count(), 1)

    def test_cedula_unique(self):
        with self.assertRaises(Exception):
            Cliente.objects.create(
                nombre='Maria',
                apellido='Lopez',
                cedula='12345678',
                telefono='3009999999'
            )


class VehiculoModelTest(TestCase):
    def setUp(self):
        self.cliente = create_cliente(email='')
        self.vehiculo = create_vehiculo(self.cliente)

    def test_vehiculo_str(self):
        self.assertEqual(str(self.vehiculo), 'ABC123 - Chevrolet Spark GT (2022)')

    def test_vehiculo_creation(self):
        self.assertEqual(Vehiculo.objects.count(), 1)

    def test_vehiculo_related_cliente(self):
        self.assertEqual(self.cliente.vehiculos.count(), 1)


class ServicioModelTest(TestCase):
    def setUp(self):
        self.cliente = create_cliente(email='')
        self.vehiculo = create_vehiculo(self.cliente)
        self.servicio = create_servicio(self.vehiculo)

    def test_servicio_str(self):
        expected = f"Orden #{self.servicio.pk} - ABC123 (pendiente)"
        self.assertEqual(str(self.servicio), expected)

    def test_default_estado(self):
        self.assertEqual(self.servicio.estado, 'pendiente')


class DetalleServicioModelTest(TestCase):
    def setUp(self):
        self.cliente = create_cliente(email='')
        self.vehiculo = create_vehiculo(self.cliente)
        self.servicio = create_servicio(self.vehiculo, descripcion_problema='Cambio de aceite')
        self.detalle = create_detalle(self.servicio)

    def test_detalle_str(self):
        self.assertEqual(str(self.detalle), 'Aceite 10W40 x1')


class ClienteViewsTest(TestCase):
    def setUp(self):
        self.cliente = create_cliente(
            nombre='Maria',
            apellido='Lopez',
            cedula='87654321',
            telefono='3009876543',
            email='maria@test.com',
        )

    def test_cliente_list_view(self):
        response = self.client.get(reverse('cliente_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Maria')
        self.assertTemplateUsed(response, 'taller/cliente_list.html')

    def test_cliente_detail_view(self):
        response = self.client.get(reverse('cliente_detail', args=[self.cliente.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Maria')

    def test_cliente_create_view(self):
        response = self.client.post(reverse('cliente_create'), {
            'nombre': 'Carlos',
            'apellido': 'Gomez',
            'cedula': '11111111',
            'telefono': '3001111111',
            'email': 'carlos@test.com',
            'direccion': 'Av Principal'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Cliente.objects.count(), 2)

    def test_cliente_update_view(self):
        response = self.client.post(reverse('cliente_update', args=[self.cliente.pk]), {
            'nombre': 'Maria Updated',
            'apellido': 'Lopez',
            'cedula': '87654321',
            'telefono': '3009876543',
            'email': 'maria@test.com',
            'direccion': 'Nueva Direccion'
        })
        self.assertEqual(response.status_code, 302)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.nombre, 'Maria Updated')

    def test_cliente_delete_view(self):
        response = self.client.post(reverse('cliente_delete', args=[self.cliente.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Cliente.objects.count(), 0)


class VehiculoViewsTest(TestCase):
    def setUp(self):
        self.cliente = create_cliente(email='')
        self.vehiculo = create_vehiculo(self.cliente)

    def test_vehiculo_list_view(self):
        response = self.client.get(reverse('vehiculo_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ABC123')

    def test_vehiculo_search(self):
        response = self.client.get(reverse('vehiculo_list'), {'q': 'Chevrolet'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ABC123')

    def test_vehiculo_create_view(self):
        response = self.client.post(reverse('vehiculo_create'), {
            'cliente': self.cliente.pk,
            'placa': 'XYZ789',
            'marca': 'Renault',
            'modelo': 'Logan',
            'anio': 2023,
            'tipo': 'auto',
            'kilometraje': 0
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Vehiculo.objects.count(), 2)


class ServicioViewsTest(TestCase):
    def setUp(self):
        self.cliente = create_cliente(email='')
        self.vehiculo = create_vehiculo(self.cliente)
        self.servicio = create_servicio(
            self.vehiculo,
            descripcion_problema='Frenos dañados',
            estado='en_proceso',
        )

    def test_servicio_list_view(self):
        response = self.client.get(reverse('servicio_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ABC123')

    def test_servicio_filter_by_estado(self):
        response = self.client.get(reverse('servicio_list'), {'estado': 'en_proceso'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ABC123')

    def test_servicio_detail_view(self):
        response = self.client.get(reverse('servicio_detail', args=[self.servicio.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Frenos dañados')


class IndexViewTest(TestCase):
    def test_index_view(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'taller/index.html')
        self.assertContains(response, 'Panel de Control')


class DetalleServicioViewsTest(TestCase):
    def setUp(self):
        self.cliente = create_cliente(email='')
        self.vehiculo = create_vehiculo(self.cliente)
        self.servicio = create_servicio(
            self.vehiculo,
            descripcion_problema='Diagnóstico de ruidos en suspensión',
        )

    def test_detalle_create_actualiza_costo_total(self):
        response1 = self.client.post(reverse('detalle_create', args=[self.servicio.pk]), {
            'descripcion': 'Mano de obra',
            'cantidad': 2,
            'costo_unitario': '15000.00',
        })
        self.assertEqual(response1.status_code, 302)

        response2 = self.client.post(reverse('detalle_create', args=[self.servicio.pk]), {
            'descripcion': 'Repuesto',
            'cantidad': 1,
            'costo_unitario': '50000.00',
        })
        self.assertEqual(response2.status_code, 302)

        self.servicio.refresh_from_db()
        self.assertEqual(self.servicio.detalles.count(), 2)
        self.assertEqual(self.servicio.costo_total, Decimal('80000.00'))

    def test_servicio_detail_muestra_detalles(self):
        create_detalle(
            self.servicio,
            descripcion='Filtro de aire',
            cantidad=1,
            costo_unitario=Decimal('12000.00'),
        )
        response = self.client.get(reverse('servicio_detail', args=[self.servicio.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Filtro de aire')
