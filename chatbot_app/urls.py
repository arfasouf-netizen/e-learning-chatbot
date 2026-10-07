from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.chat_view, name='chat'),
    path('api/response/', views.chat_response, name='chat_response'),
    path('api/upload/', views.upload_file, name='upload_file'),
    path('api/feedback/', views.feedback, name='feedback'),
    path('export/<str:format_type>/', views.export_conversation, name='export_conversation'),
    path('enseigner/', views.teach_bot, name='teach_bot'),
]

# chatbot/urls.py
from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.chat, name='chat'),
]