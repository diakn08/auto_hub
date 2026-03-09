from django.urls import path
from . import views

app_name = 'cars'

urlpatterns = [
    path('', views.CarListView.as_view(), name='list'),
    path('car/<int:pk>/', views.CarDetailView.as_view(), name='detail'),
    path('car/new/', views.CarCreateView.as_view(), name='create'),
    path('car/<int:pk>/edit/', views.CarUpdateView.as_view(), name='update'),
    path('car/<int:pk>/report/', views.request_report, name='request_report'),
    path('search/', views.car_search, name='search'),
]
