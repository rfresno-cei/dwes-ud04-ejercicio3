from datetime import date
import shutil
from django.test import Client, TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.urls import reverse

from mascotaapp.forms import MascotaForm
from mascotaapp.models import Duenyo, Mascota

# Create your tests here.
class MascotaTest(TestCase):
    def test_correct_mascota(self):
        mascota = Mascota.objects.create(
            nombre = 'Trueno',
            raza = 'Pitbull',
            fecha_nacimiento = date(2008, 5, 12),
            peso = 12,
            vacunado = False,
            tipo = 'PE'
        )
        mascota.full_clean()
        self.assertEqual(mascota.nombre, 'Trueno')
        self.assertEqual(mascota.tipo, 'PE')
        self.assertEqual(mascota.fecha_nacimiento, date (2008, 5, 12))
        self.assertEqual(mascota.peso, 12)
    
    def test_peso_incorrecto(self):
        mascota = Mascota.objects.create(
            nombre = 'Trueno',
            raza = 'Pitbull',
            fecha_nacimiento = date(2008, 5, 12),
            peso = 210,
            vacunado = False,
            tipo = 'PE'
        )
        with self.assertRaises(Exception):
            mascota.full_clean()
    
    def test_vacuna_incorrecta(self):
        mascota = Mascota.objects.create(
            nombre = 'Trueno',
            raza = 'Pitbull',
            fecha_nacimiento = date(2008, 5, 12),
            peso = 12,
            vacunado = True,
            tipo = 'PE'
        )
        with self.assertRaises(Exception):
            mascota.full_clean()
    
    def test_vacuna_futura(self):
        mascota = Mascota.objects.create(
            nombre = 'Trueno',
            raza = 'Pitbull',
            fecha_nacimiento = date(2008, 5, 12),
            peso = 12,
            vacunado = True,
            tipo = 'PE',
            ultima_vacuna = date(2007, 1, 1)
        )
        with self.assertRaises(Exception):
            mascota.full_clean()
    
    def test_duenyo(self):
        mascota = Mascota.objects.create(
            nombre = 'Trueno',
            raza = 'Pitbull',
            fecha_nacimiento = date(2008, 5, 12),
            peso = 12,
            vacunado = False,
            tipo = 'PE'
        )
        duenyo = Duenyo.objects.create(
            nombre = 'Miguel',
            apellidos = 'Nechita'
        )
        mascota.duenyos.add(duenyo)
        mascota.full_clean()
        self.assertEqual(mascota.nombre, 'Trueno')
        self.assertEqual(mascota.tipo, 'PE')
        self.assertEqual(mascota.fecha_nacimiento, date (2008, 5, 12))
        self.assertEqual(mascota.peso, 12)
        self.assertIn(duenyo, mascota.duenyos.all())
    
    def test_subir_foto(self):
        foto = SimpleUploadedFile(
            name='trueno.jpg',
            content=b'kakjdhaiudsh',
            content_type='image/jpeg'
        )
        mascota = Mascota(
            nombre = 'Trueno',
            raza = 'Pitbull',
            fecha_nacimiento = date(2008, 5, 12),
            peso = 12,
            vacunado = False,
            tipo = 'PE',
            foto = foto
        )
        mascota.full_clean()
        self.assertEqual(mascota.nombre, 'Trueno')
        self.assertEqual(mascota.tipo, 'PE')
        self.assertEqual(mascota.fecha_nacimiento, date (2008, 5, 12))
        self.assertEqual(mascota.peso, 12)
        self.assertEqual(mascota.foto.name, 'trueno.jpg')
    
@override_settings(MEDIA_ROOT='pruebas')
class MascotaFormTest(TestCase):
    def test_mascota_correcta(self):
        form = MascotaForm({
            'nombre': 'Bobby',
            'raza': 'Bull terrier',
            'fecha_nacimiento': date(2020, 5, 4),
            'peso': 10,
            'vacunado': False,
            'tipo': 'PE'
        })
        self.assertTrue(form.is_valid())
        mascota = form.save()
        self.assertEqual(mascota.nombre, 'Bobby')
        self.assertEqual(mascota.fecha_nacimiento, date(2020, 5, 4))
        self.assertFalse(mascota.vacunado)
    
    def test_nombre_mas_20_caracteres(self):
        form = MascotaForm({
            'nombre': 'Bobbyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy',
            'raza': 'Bull terrier',
            'fecha_nacimiento': date(2020, 5, 4),
            'peso': 10,
            'vacunado': False,
            'tipo': 'PE'
        })
        self.assertFalse(form.is_valid())
        self.assertIn('nombre', form.errors)
        self.assertIn('El nombre de la mascota no puede tener más de 20 caracteres', form.errors['nombre'])
    
    def test_peso_incorrecto(self):
        form = MascotaForm({
            'nombre': 'Bobby',
            'raza': 'Bull terrier',
            'fecha_nacimiento': date(2020, 5, 4),
            'peso': 300,
            'vacunado': False,
            'tipo': 'PE'
        })
        self.assertFalse(form.is_valid())
        self.assertIn('peso', form.errors)
        self.assertIn('El peso debe estar entre 10 gramos y 200 kilos', form.errors['peso'])
    
    def test_sin_ultima_vacuna(self):
        form = MascotaForm({
            'nombre': 'Bobby',
            'raza': 'Bull terrier',
            'fecha_nacimiento': date(2020, 5, 4),
            'peso': 10,
            'vacunado': True,
            'tipo': 'PE'
        })
        self.assertFalse(form.is_valid())
        self.assertIn('ultima_vacuna', form.errors)
        self.assertIn('Por favor, introduce la fecha de la última vacuna', form.errors['ultima_vacuna'])
    
    def test_ultima_vacuna_incorrecta(self):
        form = MascotaForm({
            'nombre': 'Bobby',
            'raza': 'Bull terrier',
            'fecha_nacimiento': date(2020, 5, 4),
            'peso': 10,
            'vacunado': True,
            'tipo': 'PE',
            'ultima_vacuna': date(2010, 3, 6)
        })
        self.assertFalse(form.is_valid())
        self.assertIn('ultima_vacuna', form.errors)
        self.assertIn('La fecha de la última vacunación debe ser posterior a la fecha de nacimiento', form.errors['ultima_vacuna'])
    
    def test_duenyo(self):
        duenyo = Duenyo.objects.create(
            nombre = 'Miguel',
            apellidos = 'Pérez'
        )
        form = MascotaForm({
            'nombre': 'Bobby',
            'raza': 'Bull terrier',
            'fecha_nacimiento': date(2020, 5, 4),
            'peso': 10,
            'vacunado': False,
            'tipo': 'PE',
            'duenyos': [duenyo.id]
        })
        self.assertTrue(form.is_valid())
        mascota = form.save()
        self.assertEqual(mascota.nombre, 'Bobby')
        self.assertEqual(mascota.fecha_nacimiento, date(2020, 5, 4))
        self.assertFalse(mascota.vacunado)
        self.assertIn(duenyo, mascota.duenyos.all())
    
    def test_foto(self):
        fake_file = SimpleUploadedFile(
            name = 'bobby.jpg',
            content = b'knjaskjsakjdkjakj',
            content_type = 'image/jpeg'
        )
        form = MascotaForm({
            'nombre': 'Bobby',
            'raza': 'Bull terrier',
            'fecha_nacimiento': date(2020, 5, 4),
            'peso': 10,
            'vacunado': False,
            'tipo': 'PE'
        }, {
            'foto': fake_file
        })
        self.assertTrue(form.is_valid())
        mascota = form.save()
        self.assertEqual(mascota.nombre, 'Bobby')
        self.assertEqual(mascota.fecha_nacimiento, date(2020, 5, 4))
        self.assertFalse(mascota.vacunado)
        self.assertEqual(mascota.foto.name, 'fotitos/bobby.jpg')
        shutil.rmtree('pruebas')

class MascotaViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user_vet = User.objects.create_user(username='vet', password='vet')
        self.user_other = User.objects.create_user(username='other', password='other')
        self.vet_group = Group.objects.create(name='Veterinario')
        content_type = ContentType.objects.get_for_model(Mascota)
        add_perm = Permission.objects.get(codename='add_mascota', content_type=content_type)
        change_perm = Permission.objects.get(codename='change_mascota', content_type=content_type)
        delete_perm = Permission.objects.get(codename='delete_mascota', content_type=content_type)
        view_perm = Permission.objects.get(codename='view_mascota', content_type=content_type)
        self.vet_group.permissions.add(add_perm)
        self.vet_group.permissions.add(change_perm)
        self.vet_group.permissions.add(delete_perm)
        self.vet_group.permissions.add(view_perm)
        self.user_vet.groups.add(self.vet_group)
        self.mascota = Mascota.objects.create(
            nombre = 'Trueno',
            raza = 'Pitbull',
            fecha_nacimiento = date(2008, 5, 12),
            peso = 12,
            vacunado = False,
            tipo = 'PE'
        )
    
    def test_miform_vet(self):
        self.client.login(username='vet', password='vet')
        url = reverse('miform')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_miform_other(self):
        self.client.login(username='other', password='other')
        url = reverse('miform')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
    
    def test_list_vet(self):
        self.client.login(username='vet', password='vet')
        url = reverse('mascota_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_list_other(self):
        self.client.login(username='other', password='other')
        url = reverse('mascota_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_edit_vet(self):
        self.client.login(username='vet', password='vet')
        url = reverse('mascota_edit', kwargs={'pk': self.mascota.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_edit_other(self):
        self.client.login(username='other', password='other')
        url = reverse('mascota_edit', kwargs={'pk': 1})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
    
    def test_delete_vet(self):
        self.client.login(username='vet', password='vet')
        url = reverse('mascota_delete', kwargs={'pk': 1})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_delete_other(self):
        self.client.login(username='other', password='other')
        url = reverse('mascota_delete', kwargs={'pk': 1})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
    
    def test_detail_vet(self):
        self.client.login(username='vet', password='vet')
        url = reverse('detail', kwargs={'pk': 1})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_detail_other(self):
        self.client.login(username='other', password='other')
        url = reverse('detail', kwargs={'pk': 1})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
    
    def test_temaoscuro_vet(self):
        self.client.login(username='vet', password='vet')
        url = reverse('temaoscuro')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
    
    def test_temaoscuro_other(self):
        self.client.login(username='other', password='other')
        url = reverse('temaoscuro')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
    
    def test_temaamarillo_vet(self):
        self.client.login(username='vet', password='vet')
        url = reverse('temaamarillo')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
    
    def test_temaamarillo_other(self):
        self.client.login(username='other', password='other')
        url = reverse('temaamarillo')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
    
    def test_borracookie_vet(self):
        self.client.login(username='vet', password='vet')
        url = reverse('borracookie')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
    
    def test_borracookie_other(self):
        self.client.login(username='other', password='other')
        url = reverse('borracookie')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)