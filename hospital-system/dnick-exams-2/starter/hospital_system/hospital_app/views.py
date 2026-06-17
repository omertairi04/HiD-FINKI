from django.shortcuts import render, redirect
from django.utils import timezone

from hospital_app.models import Doctor, Examination, Patient


# Create your views here.

def index(request):
    doctors = Doctor.objects.all()
    context = {'doctors': doctors}
    return render(request,"index.html", context)


def details(request, id):
    doctor = Doctor.objects.get(id=id)
    today = timezone.now().date()

    examinations = Examination.objects.filter(doctor=doctor)

    past = examinations.filter(term__date__lt=today)
    todays = examinations.filter(term__date=today)
    future = examinations.filter(term__date__gt=today)
    patients = Patient.objects.all()  # add this
    context = {
        'doctor': doctor,
        'past': past,
        'todays': todays,
        'future': future,
        'patients': patients
    }
    return render(request, "details.html", context)


def add(request, id):
    doctor = Doctor.objects.get(id=id)

    if request.method == "POST":
        description = request.POST.get("description")
        status = request.POST.get("status")
        term = request.POST.get("datetime")
        note = request.POST.get("note")
        patient_id = request.POST.get("patient")

        patient = Patient.objects.get(id=patient_id)

        Examination.objects.create(
            description=description,
            status=status,
            term=term,
            note=note,
            patient=patient,
            doctor=doctor
        )
        return redirect('details', id=id)

    patients = Patient.objects.all()
    context = {
        'doctor': doctor,
        'patients': patients
    }
    return render(request, "add.html", context)