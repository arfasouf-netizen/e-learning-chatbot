from rest_framework import serializers
from .models import Notification

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'user', 'message', 'type', 'lien', 'lu', 'date_creation']
        read_only_fields = ['user', 'date_creation']