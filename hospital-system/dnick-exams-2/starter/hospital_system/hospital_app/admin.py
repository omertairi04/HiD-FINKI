from django.contrib import admin
from django.db.models import Q

from .models import Doctor, Patient, Examination

class DoctorAdmin(admin.ModelAdmin):

    def has_add_permission(self, request, obj=None):
        if request.user.is_authenticated and request.user.is_superuser:
            return True
        return False

class PatientAdmin(admin.ModelAdmin):

    def has_add_permission(self, request, obj=None):
        if request.user.is_authenticated and request.user.is_superuser:
            return True
        return False

    def delete_model(self, request, obj):
        Examination.objects.filter(doctor=obj,
                                   status="SCHEDULED").delete()

        Examination.objects.filter(doctor=obj,
                                   status="IN PROGRESS").update(note="Patient record missing – appointment preserved for audit purposes")

        super().delete_model(request, obj)

class ExaminationAdmin(admin.ModelAdmin):

    def has_add_permission(self, request, obj=None):
        if request.user.is_superuser or hasattr(request.user, 'doctor'):
            return True
        return False

    def save_model(self, request, obj, form, change):
        doctor = Doctor.objects.get(user=request.user)
        if doctor:
            obj.doctor = doctor
        else:
            obj.doctor = request.user

        if change:
            old = Examination.objects.get(pk=obj.id)
            if old.status == "IN PROGRESS" and obj.status == "COMPLETED":
                doctor.success_examinations += 1
                doctor.save()

        return super().save_model(request, obj, form, change)

    def has_change_permission(self, request, obj=None):
        if request.user.is_superuser or hasattr(request.user, 'doctor'):
            return True
        return False

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        doctor = Doctor.objects.get(user=request.user)
        if doctor:
            return qs.filter(
                Q(doctor=doctor) | Q(assistants=doctor)
            )
        return qs

admin.site.register(Doctor, DoctorAdmin)
admin.site.register(Patient, PatientAdmin)
admin.site.register(Examination, ExaminationAdmin)