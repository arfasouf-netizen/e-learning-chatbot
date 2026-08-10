from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.chat_view, name='chat'),
    path('api/response/', views.chat_response, name='chat_response'),
    path('enseigner/', views.teach_bot, name='teach_bot'),

 path('api/upload/', views.upload_file, name='upload_file'),
 ]