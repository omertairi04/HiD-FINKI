from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

SPECIALTY = [
    ('CARDIOLOGIST', 'CARDIOLOGIST'),
    ('DERMATOLOGIST', 'DERMATOLOGIST'),
    ('NEUROLOGIST', 'NEUROLOGIST'),
]

EXAMINATION_TYPES = [
    ('CARDIOLOGY', 'CARDIOLOGY'),
    ('DERMATOLOGY', 'DERMATOLOGY'),
    ('NEUROLOGY', 'NEUROLOGY'),
]

STATUS = [
    ('SCHEDULED', 'SCHEDULED'),
    ('IN PROGRESS', 'IN PROGRESS'),
    ('COMPLETED', 'COMPLETED'),
]

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    speciality = models.CharField(max_length=100, choices=SPECIALTY)
    image = models.ImageField(upload_to='doctors/')
    institution = models.CharField(max_length=100)
    success_examinations = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)

    def __str__(self):
        return f'Doctor: {self.first_name} {self.last_name}'

    class Meta:
        ordering = ['last_name', 'first_name']
        unique_together = ['first_name', 'last_name', 'institution']

    def clean(self):
        # Ensure success_examinations doesn't go negative (though PositiveIntegerField prevents this)
        if self.success_examinations < 0:
            raise ValidationError({'success_examinations': 'Cannot be negative'})

class Patient(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    birth_date = models.DateField()
    gender = models.CharField(max_length=100)
    email = models.EmailField(unique=True)

    def __str__(self):
        return f'Patient: {self.first_name} {self.last_name}'

    class Meta:
        ordering = ['last_name', 'first_name']
        unique_together = ['first_name', 'last_name', 'birth_date']



class Examination(models.Model):
    type = models.CharField(max_length=100, choices=EXAMINATION_TYPES)
    description = models.TextField()
    status = models.CharField(max_length=100, choices=STATUS)
    term = models.DateTimeField()
    note = models.TextField(blank=True, null=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT, related_name='examinations')
    assistants = models.ManyToManyField(Doctor, related_name='examination_assistants')
    patient = models.ForeignKey(Patient, on_delete=models.PROTECT, related_name='examinations')

    def __str__(self):
        return f'Examination: {self.type} {self.patient.first_name} {self.patient.last_name}'

    class Meta:
        ordering = ['term']

    def save(self, *args, **kwargs):
        if self.term:
            if self.term < timezone.now() and self.status == 'SCHEDULED':
                self.status = 'COMPLETED'
            elif self.term > timezone.now() and self.status == 'IN PROGRESS':
                self.status = 'SCHEDULED'

        super().save(*args, **kwargs)