from unittest.mock import patch, MagicMock
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import UserProfile, TokenTransaction


class StripeWebhookTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', email='test@test.com', password='pass')
        self.profile, _ = UserProfile.objects.get_or_create(user=self.user)
        self.profile.tokens = 0
        self.profile.save()
        self.url = reverse('payments:stripe_webhook')

    def _make_event(self, payment_status='paid', token_amount='10', session_id='cs_test_123'):
        mock_session = MagicMock()
        mock_session.payment_status = payment_status
        mock_session.metadata = {'user_id': str(self.user.id), 'token_amount': token_amount}
        mock_session.id = session_id
        mock_session.amount_total = 1000
        mock_event = MagicMock()
        mock_event.type = 'checkout.session.completed'
        mock_event.data.object = mock_session
        return mock_event

    @patch('stripe.Webhook.construct_event')
    def test_tokens_credited_on_paid_session(self, mock_construct):
        mock_construct.return_value = self._make_event(payment_status='paid')
        response = self.client.post(self.url, data='{}', content_type='application/json',
                                    HTTP_STRIPE_SIGNATURE='sig_test')
        self.assertEqual(response.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.tokens, 10)

    @patch('stripe.Webhook.construct_event')
    def test_tokens_not_credited_on_unpaid_session(self, mock_construct):
        mock_construct.return_value = self._make_event(payment_status='unpaid')
        response = self.client.post(self.url, data='{}', content_type='application/json',
                                    HTTP_STRIPE_SIGNATURE='sig_test')
        self.assertEqual(response.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.tokens, 0)

    @patch('stripe.Webhook.construct_event')
    def test_invalid_signature_returns_400(self, mock_construct):
        import stripe
        mock_construct.side_effect = stripe.error.SignatureVerificationError('invalid', 'sig')
        response = self.client.post(self.url, data='{}', content_type='application/json',
                                    HTTP_STRIPE_SIGNATURE='bad_sig')
        self.assertEqual(response.status_code, 400)

    @patch('stripe.Webhook.construct_event')
    def test_duplicate_session_not_credited_twice(self, mock_construct):
        mock_construct.return_value = self._make_event(session_id='cs_test_dup')
        self.client.post(self.url, data='{}', content_type='application/json',
                         HTTP_STRIPE_SIGNATURE='sig_test')
        mock_construct.return_value = self._make_event(session_id='cs_test_dup')
        self.client.post(self.url, data='{}', content_type='application/json',
                         HTTP_STRIPE_SIGNATURE='sig_test')
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.tokens, 10)
        self.assertEqual(TokenTransaction.objects.filter(stripe_session_id='cs_test_dup').count(), 1)
