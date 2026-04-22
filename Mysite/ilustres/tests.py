from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from payments.models import UserProfile
from .models import IlustresModel
from .forms import IlustresForm


class AgregarViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', email='test@test.com', password='pass')
        self.profile, _ = UserProfile.objects.get_or_create(user=self.user)
        self.profile.tokens = 0
        self.profile.save()
        self.url = reverse('ilustres:agregar')

    def test_redirect_to_payments_when_no_tokens(self):
        self.client.login(username='testuser', password='pass')
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse('payments:select_package'))

    def test_form_accessible_with_tokens(self):
        self.profile.tokens = 5
        self.profile.save()
        self.client.login(username='testuser', password='pass')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_token_deducted_and_personaje_saved(self):
        self.profile.tokens = 3
        self.profile.save()
        self.client.login(username='testuser', password='pass')
        self.client.post(self.url, {
            'src_image': 'https://example.com/image.jpg',
            'nombre_completo_iluste': 'Test Personaje',
            'descripcion_ilustre': 'Una descripción de prueba.',
        })
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.tokens, 2)
        self.assertEqual(IlustresModel.objects.filter(nombre_completo_iluste='Test Personaje').count(), 1)

    def test_token_not_deducted_on_invalid_form(self):
        self.profile.tokens = 3
        self.profile.save()
        self.client.login(username='testuser', password='pass')
        self.client.post(self.url, {
            'src_image': 'not-a-url',
            'nombre_completo_iluste': '',
            'descripcion_ilustre': '',
        })
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.tokens, 3)


class IlustresFormTests(TestCase):
    def _form(self, url):
        return IlustresForm(data={
            'src_image': url,
            'nombre_completo_iluste': 'Test',
            'descripcion_ilustre': 'Descripción',
        })

    def test_valid_https_url(self):
        self.assertTrue(self._form('https://example.com/image.jpg').is_valid())

    def test_valid_http_url(self):
        self.assertTrue(self._form('http://example.com/image.jpg').is_valid())

    def test_javascript_url_rejected(self):
        form = self._form('javascript:alert(1)')
        self.assertFalse(form.is_valid())
        self.assertIn('src_image', form.errors)

    def test_url_without_protocol_rejected(self):
        form = self._form('example.com/image.jpg')
        self.assertFalse(form.is_valid())
        self.assertIn('src_image', form.errors)
