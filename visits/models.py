from django.conf import settings
from django.db import models


class ResidentProfile(models.Model):
    class Role(models.TextChoices):
        RESIDENT = 'resident', 'Resident'
        SECURITY = 'security', 'Gate security'
        SUPERVISOR = 'supervisor', 'Security supervisor'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resident_profile',
    )
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.RESIDENT)
    unit_number = models.CharField(max_length=32, blank=True)
    phone = models.CharField(max_length=32, blank=True)

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} ({self.get_role_display()})'


class Visit(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Awaiting resident'
        APPROVED = 'approved', 'Approved'
        DECLINED = 'declined', 'Declined'
        CHECKED_IN = 'checked_in', 'On site'
        CHECKED_OUT = 'checked_out', 'Checked out'

    visitor_name = models.CharField(max_length=120)
    visitor_phone = models.CharField(max_length=32, blank=True)
    visitor_id_reference = models.CharField(max_length=64, blank=True)
    resident = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='visits',
    )
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='recorded_visits',
    )
    purpose = models.CharField(max_length=240)
    expected_at = models.DateTimeField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    requested_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_out_at = models.DateTimeField(null=True, blank=True)
    resident_response = models.CharField(max_length=240, blank=True)

    class Meta:
        ordering = ['-requested_at']

    def __str__(self):
        return f'{self.visitor_name} visiting {self.resident.username}'
