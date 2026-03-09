from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views
from cars import views as cars_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', cars_views.HomeView.as_view(), name='home'),
    path('cars/', include('cars.urls', namespace='cars')),
    path('ads/', include('ads.urls', namespace='ads')),
    path('orders/', include('orders.urls', namespace='orders')),
    path('chat/', include('chat.urls', namespace='chat')),
    
    # Authentication URLs
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(template_name='registration/logged_out.html'), name='logout'),
    path('accounts/register/', cars_views.RegisterView.as_view(), name='register'),
    path('accounts/profile/', cars_views.profile, name='profile'),
]

# during development serve media files uploaded by users
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
