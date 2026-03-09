from django.urls import path
from . import views

app_name = 'ads'

urlpatterns = [
    path('', views.ad_list, name='ad_list'),
    path('ad/<int:ad_id>/', views.ad_detail, name='ad_detail'),
    path('ad/new/', views.ad_create, name='ad_create'),
    path('ad/<int:ad_id>/edit/', views.ad_update, name='ad_edit'),
    path('ad/<int:ad_id>/delete/', views.ad_delete, name='ad_delete'),
]
