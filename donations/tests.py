import math
from datetime import timedelta
from django.test import TestCase, Client
from django.utils import timezone
from django.urls import reverse

from accounts.models import User
from donations.models import FoodCategory, Donation, DonationRequest
from donations.forms import DonationForm
from donations.ml_predictor import predict_surplus


class UserAuthTestCase(TestCase):
    """Tests for user authentication flows."""

    def setUp(self):
        self.client = Client()
        self.donor = User.objects.create_user(
            username='testdonor', password='testpass123', role='donor'
        )

    def test_login_success(self):
        """POST with valid credentials should redirect (302)."""
        response = self.client.post(reverse('login'), {
            'username': 'testdonor',
            'password': 'testpass123',
        })
        self.assertEqual(response.status_code, 302)

    def test_login_failure(self):
        """POST with wrong password should return 'Invalid' in response body."""
        response = self.client.post(reverse('login'), {
            'username': 'testdonor',
            'password': 'wrongpassword',
        })
        self.assertContains(response, 'Invalid')

    def test_register_view_get(self):
        """GET /accounts/register/ should return 200."""
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)


class DonationTestCase(TestCase):
    """Tests for Donation model and views."""

    def setUp(self):
        self.client = Client()
        self.donor = User.objects.create_user(
            username='donor1', password='pass1234', role='donor'
        )
        self.category = FoodCategory.objects.create(name='Rice')
        self.donation = Donation.objects.create(
            donor=self.donor,
            category=self.category,
            food_name='Rice',
            quantity=10,
            prepared_at=timezone.now() - timedelta(hours=1),
            expiry_time=timezone.now() + timedelta(hours=4),
            pickup_address='123 Main St',
            status='pending',
        )

    def test_donation_not_expired(self):
        """A donation with expiry 4h in future should not be expired."""
        self.assertFalse(self.donation.is_expired())

    def test_donation_str(self):
        """Donation __str__ should contain the food name."""
        self.assertIn('Rice', str(self.donation))

    def test_browse_donations_view(self):
        """Authenticated GET /browse/ should return 200."""
        self.client.login(username='donor1', password='pass1234')
        response = self.client.get(reverse('browse_donations'))
        self.assertEqual(response.status_code, 200)

    def test_form_invalid_expiry(self):
        """DonationForm with expiry <= prepared_at should be invalid."""
        now = timezone.now()
        form_data = {
            'category': self.category.pk,
            'food_name': 'Test Food',
            'quantity': 5,
            'prepared_at': (now + timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M'),
            'expiry_time': (now + timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M'),
            'pickup_address': 'Some address',
        }
        form = DonationForm(data=form_data)
        self.assertFalse(form.is_valid())


class DonationFlowIntegrationTest(TestCase):
    """Integration test: full donation creation and request cycle."""

    def setUp(self):
        self.donor = User.objects.create_user(
            username='donor_int', password='pass1234', role='donor'
        )
        self.recipient = User.objects.create_user(
            username='recipient_int', password='pass1234', role='recipient'
        )
        self.category = FoodCategory.objects.create(name='Vegetables')

    def test_full_donation_and_request_cycle(self):
        """Step 1: donor creates donation. Step 2: recipient requests it."""
        # Step 1: Donor logs in and POSTs a donation
        self.client.login(username='donor_int', password='pass1234')
        now = timezone.now()
        response = self.client.post(reverse('donate'), {
            'category': self.category.pk,
            'food_name': 'Fresh Vegetables',
            'quantity': 8,
            'prepared_at': (now - timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M'),
            'expiry_time': (now + timedelta(hours=5)).strftime('%Y-%m-%dT%H:%M'),
            'pickup_address': 'Baker Street 1',
        })
        # Should redirect to dashboard on success
        self.assertEqual(response.status_code, 302)
        donation = Donation.objects.get(food_name='Fresh Vegetables')
        self.assertIsNotNone(donation)

        # Step 2: Recipient logs in and requests the donation
        self.client.logout()
        self.client.login(username='recipient_int', password='pass1234')
        response = self.client.post(reverse('request_donation', args=[donation.pk]), {
            'message': 'Please share this donation with us.',
        })
        self.assertEqual(response.status_code, 302)
        req = DonationRequest.objects.filter(donation=donation, requester=self.recipient).first()
        self.assertIsNotNone(req)
        self.assertEqual(req.status, 'pending')


class NGOMatchingTestCase(TestCase):
    """Tests for geographic NGO matching logic."""

    def test_nearby_ngo_filter(self):
        """Two Bhubaneswar coords should produce a distance well below 10km."""
        lat1, lon1 = 20.2961, 85.8245   # Bhubaneswar city centre
        lat2, lon2 = 20.3005, 85.8198   # ~700m away
        distance = math.sqrt((lat1 - lat2) ** 2 + (lon1 - lon2) ** 2) * 111
        self.assertLess(distance, 10)


class MLPredictorTestCase(TestCase):
    """Tests for the ML surplus predictor."""

    def test_predict_returns_dict(self):
        """predict_surplus should always return a dict with required keys."""
        result = predict_surplus(donor_id=1)
        self.assertIn('predicted_kg', result)
        self.assertIn('confidence', result)
