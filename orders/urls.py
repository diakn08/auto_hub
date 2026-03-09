from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.OrderListView.as_view(), name='list'),
    path('create/', views.OrderCreateView.as_view(), name='create'),
    path('manager/', views.ManagerOrderListView.as_view(), name='manager_list'),
    path('manager/<int:pk>/', views.ManagerOrderDetailView.as_view(), name='manager_detail'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='detail'),
    path('<int:order_id>/simulate_payment/', views.simulate_payment, name='simulate_payment'),
]
