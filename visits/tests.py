from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import ResidentProfile, Visit


class VisitorWorkflowTests(TestCase):
    def setUp(self):
        self.resident = User.objects.create_user(
            username='resident',
            password='resident-pass-123',
            first_name='Riley',
            last_name='Resident',
        )
        self.resident.resident_profile.unit_number = 'A-12'
        self.resident.resident_profile.save()
        self.security = User.objects.create_user(
            username='gate',
            password='security-pass-123',
        )
        self.security.resident_profile.role = ResidentProfile.Role.SECURITY
        self.security.resident_profile.save()
        self.supervisor = User.objects.create_user(
            username='supervisor',
            password='supervisor-pass-123',
        )
        self.supervisor.resident_profile.role = ResidentProfile.Role.SUPERVISOR
        self.supervisor.resident_profile.save()
        self.visit = Visit.objects.create(
            visitor_name='Jordan Visitor',
            visitor_phone='555-0100',
            resident=self.resident,
            recorded_by=self.security,
            purpose='Delivery',
            expected_at=timezone.now() + timedelta(hours=1),
        )

    def test_resident_can_approve_own_request_and_gate_can_record_movement(self):
        self.client.force_login(self.resident)
        response = self.client.post(reverse('respond_to_visit', args=[self.visit.pk]), {
            'decision': Visit.Status.APPROVED,
            'response': 'Please let them in.',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.visit.refresh_from_db()
        self.assertEqual(self.visit.status, Visit.Status.APPROVED)
        self.assertIsNotNone(self.visit.responded_at)

        self.client.force_login(self.security)
        response = self.client.post(reverse('check_in', args=[self.visit.pk]))
        self.assertRedirects(response, reverse('dashboard'))
        self.visit.refresh_from_db()
        self.assertEqual(self.visit.status, Visit.Status.CHECKED_IN)
        self.assertIsNotNone(self.visit.checked_in_at)

        response = self.client.post(reverse('check_out', args=[self.visit.pk]))
        self.assertRedirects(response, reverse('dashboard'))
        self.visit.refresh_from_db()
        self.assertEqual(self.visit.status, Visit.Status.CHECKED_OUT)
        self.assertIsNotNone(self.visit.checked_out_at)

    def test_resident_cannot_respond_to_another_households_visit(self):
        other_resident = User.objects.create_user(username='other-resident')
        self.client.force_login(other_resident)
        response = self.client.post(reverse('respond_to_visit', args=[self.visit.pk]), {
            'decision': Visit.Status.APPROVED,
        })
        self.assertEqual(response.status_code, 404)
        self.visit.refresh_from_db()
        self.assertEqual(self.visit.status, Visit.Status.PENDING)

    def test_only_supervisors_can_search_movement_records(self):
        self.client.force_login(self.security)
        response = self.client.get(reverse('supervisor_search'))
        self.assertEqual(response.status_code, 403)

        self.client.force_login(self.supervisor)
        response = self.client.get(reverse('supervisor_search'), {'q': 'Jordan'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Jordan Visitor')
        self.assertContains(response, 'Unit A-12')

        response = self.client.get(reverse('supervisor_search'), {'q': 'Not a visitor'})
        self.assertNotContains(response, 'Jordan Visitor')

    def test_gate_cannot_check_in_until_resident_approves(self):
        self.client.force_login(self.security)
        response = self.client.post(reverse('check_in', args=[self.visit.pk]))
        self.assertRedirects(response, reverse('dashboard'))
        self.visit.refresh_from_db()
        self.assertEqual(self.visit.status, Visit.Status.PENDING)
        self.assertIsNone(self.visit.checked_in_at)

    def test_visit_creation_is_available_only_to_gate_staff(self):
        self.client.force_login(self.resident)
        response = self.client.get(reverse('create_visit'))
        self.assertEqual(response.status_code, 403)

        self.client.force_login(self.security)
        response = self.client.get(reverse('create_visit'))
        self.assertEqual(response.status_code, 200)
