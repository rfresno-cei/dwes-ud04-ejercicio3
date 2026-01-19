from datetime import date
import shutil
from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile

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