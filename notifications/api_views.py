from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Notification
from .serializers import NotificationSerializer

class NotificationViewSet(viewsets.ModelViewSet):
    """
    API pour les notifications
    - GET /api/notifications/ → liste des notifications de l'utilisateur connecté
    - PATCH /api/notifications/{id}/ → marquer une notification comme lue (lu=True)
    - DELETE /api/notifications/{id}/ → supprimer une notification
    """
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'], url_path='non-lues')
    def non_lues(self, request):
        notifications = self.get_queryset().filter(lu=False)
        serializer = self.get_serializer(notifications, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'], url_path='marquer-toutes-lues')
    def marquer_toutes_lues(self, request):
        count = self.get_queryset().filter(lu=False).update(lu=True)
        return Response({'status': 'ok', 'marquees': count})

    @action(detail=False, methods=['get'], url_path='count')
    def count_non_lues(self, request):
        count = self.get_queryset().filter(lu=False).count()
        return Response({'count': count})