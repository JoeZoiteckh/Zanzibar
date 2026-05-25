from rest_framework import serializers

from core.models import UserReview, ContactUs
from core.utils import send_contact_us_email
class UserReviewSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField(format='%m-%d-%Y', required=False)
    class Meta:
        model = UserReview
        fields = ['id', 'name', 'designation', 'description', 'rating', 'image', 'created_at']
        extra_kwargs = {
            "created_at": {"required": False},
            "id": {"required": False},
        }

class ContactUsSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    created_at = serializers.SerializerMethodField()

    class Meta:
        model = ContactUs
        fields = ['id', 'name', 'email', 'phone', 'status', 'status_display', 'message', 'created_at']
        extra_kwargs = {
            "created_at": {"required": False},
            "status": {"required": False},
        }

    def get_created_at(self, obj):
        
        return f"{obj.created_at:%d %b, %Y}"
    
    def create(self, validated_data):
        obj:ContactUs = super().create(validated_data)
        # Send email notification to admin
        send_contact_us_email(
            name=obj.name,
            email=obj.email,
            phone=obj.phone,
            message=obj.message,
            subject=f"New Contact Us Message from {obj.name}"
        )
        return obj
        
