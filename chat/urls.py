from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.ConversationListView.as_view(), name='conversations'),
    path('conversation/<int:pk>/', views.ConversationDetailView.as_view(), name='detail'),
    # both names point to same view so templates can use either
    path('create/', views.create_conversation, name='create'),
    path('message/<int:conversation_id>/send/', views.send_message, name='send'),
    path('message/<int:conversation_id>/', views.get_messages, name='messages'),
]
