from rest_framework import serializers

from doctors.serializers import DoctorSerializer
from .models import PatientDoctorMapping


class MappingSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.name", read_only=True)
    doctor_details = DoctorSerializer(source="doctor", read_only=True)

    class Meta:
        model = PatientDoctorMapping
        fields = ("id", "patient", "patient_name", "doctor", "doctor_details", "assigned_at")
        read_only_fields = ("id", "assigned_at")

    def validate_patient(self, patient):
        # Users may only assign doctors to their own patients.
        if patient.created_by_id != self.context["request"].user.id:
            raise serializers.ValidationError("Patient not found.")
        return patient
