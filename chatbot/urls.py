from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.chat, name='chat'),
    path('send/', views.send_message, name='send_message'),
    path('teach/', views.teach_bot, name='teach_bot'),
    path('reset/', views.reset_history, name='reset_history'),
     path('feedback/', views.feedback_message, name='feedback_message'),
]