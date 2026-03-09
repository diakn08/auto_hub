from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, TemplateView, UpdateView
from django.urls import reverse_lazy
from django.db.models import Q
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .models import Car, CarImage, CarReport
from .forms import CarForm, CustomUserCreationForm


class CarListView(ListView):
    """List view for cars with filtering via GET parameters"""
    model = Car
    template_name = 'cars/car_list.html'
    context_object_name = 'cars'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Car.objects.filter(status='available').select_related('seller')
        
        # Get filter parameters from GET request
        brand = self.request.GET.get('brand')
        car_model = self.request.GET.get('model')
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        min_year = self.request.GET.get('min_year')
        max_year = self.request.GET.get('max_year')
        transmission = self.request.GET.get('transmission')
        engine_type = self.request.GET.get('engine_type')
        country = self.request.GET.get('country')
        
        # Apply filters
        if brand:
            queryset = queryset.filter(brand__icontains=brand)
        if car_model:
            queryset = queryset.filter(model__icontains=car_model)
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        if min_year:
            queryset = queryset.filter(year__gte=min_year)
        if max_year:
            queryset = queryset.filter(year__lte=max_year)
        if transmission:
            queryset = queryset.filter(transmission=transmission)
        if engine_type:
            queryset = queryset.filter(engine_type=engine_type)
        if country:
            queryset = queryset.filter(country__icontains=country)
            
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['brands'] = Car.objects.filter(status='available').values_list('brand', flat=True).distinct()
        context['countries'] = Car.objects.filter(status='available').values_list('country', flat=True).distinct()
        return context


class CarDetailView(DetailView):
    """Detail view for a single car"""
    model = Car
    template_name = 'cars/car_detail.html'
    context_object_name = 'car'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get car images
        context['images'] = self.object.images.all()
        context['primary_image'] = self.object.images.filter(is_primary=True).first() or self.object.images.first()
        return context


class CarCreateView(LoginRequiredMixin, CreateView):
    """Create view for adding a new car listing"""
    model = Car
    form_class = CarForm
    template_name = 'cars/car_form.html'
    success_url = reverse_lazy('cars:list')
    
    def form_valid(self, form):
        # Set the seller to the current user
        form.instance.seller = self.request.user
        response = super().form_valid(form)
        
        # Handle multiple images
        images = self.request.FILES.getlist('images') or form.files.getlist('images')
        if not images:
            cleaned = form.cleaned_data.get('images')
            if cleaned:
                images = cleaned if isinstance(cleaned, list) else [cleaned]
        for i, image in enumerate(images):
            CarImage.objects.create(
                car=self.object,
                image=image,
                is_primary=(i == 0)
            )
        if images:
            messages.success(self.request, 'Объявление опубликовано, фото загружены.')
        else:
            messages.warning(self.request, 'Объявление опубликовано без фото.')
        return response

    def form_invalid(self, form):
        messages.error(self.request, 'Не удалось сохранить объявление. Проверьте ошибки формы.')
        return super().form_invalid(form)


class CarUpdateView(LoginRequiredMixin, UpdateView):
    """Update view for editing a car listing"""
    model = Car
    form_class = CarForm
    template_name = 'cars/car_form.html'
    
    def get_success_url(self):
        return reverse_lazy('cars:detail', kwargs={'pk': self.object.pk})
    
    def get_queryset(self):
        # Only allow the seller to edit their own cars
        return Car.objects.filter(seller=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['existing_images'] = self.object.images.all()
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        new_images = self.request.FILES.getlist('images') or form.files.getlist('images')
        if not new_images:
            cleaned = form.cleaned_data.get('images')
            if cleaned:
                new_images = cleaned if isinstance(cleaned, list) else [cleaned]
        if new_images:
            has_primary = self.object.images.filter(is_primary=True).exists()
            for index, image in enumerate(new_images):
                CarImage.objects.create(
                    car=self.object,
                    image=image,
                    is_primary=(not has_primary and index == 0),
                )
            messages.success(self.request, 'Фото успешно добавлены.')
        else:
            messages.info(self.request, 'Изменения сохранены без новых фото.')
        return response

    def form_invalid(self, form):
        messages.error(self.request, 'Не удалось обновить объявление. Проверьте ошибки формы.')
        return super().form_invalid(form)


def car_search(request):
    """Search view for cars"""
    query = request.GET.get('q')
    cars = []
    
    if query:
        cars = Car.objects.filter(
            Q(brand__icontains=query) | 
            Q(model__icontains=query) |
            Q(description__icontains=query),
            status='available'
        )
    
    return render(request, 'cars/car_search.html', {'cars': cars, 'query': query})


class RegisterView(CreateView):
    """Registration view for new users"""
    form_class = CustomUserCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('home')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class HomeView(ListView):
    """Home view showing featured cars"""
    model = Car
    template_name = 'home.html'
    context_object_name = 'cars'
    
    def get_queryset(self):
        return Car.objects.filter(status='available').order_by('-created_at')[:6]


def profile(request):
    """User profile view"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Get user's cars (if seller)
    my_listings = Car.objects.filter(seller=request.user)
    
    # Get user's orders (if buyer)
    from orders.models import Order
    my_orders = Order.objects.filter(buyer=request.user)
    
    return render(request, 'registration/profile.html', {
        'my_listings': my_listings,
        'my_orders': my_orders,
    })
@login_required
def request_report(request, pk):
    """View to request a car history report"""
    car = get_object_or_404(Car, pk=pk)
    
    # Check if report already exists for this user and car
    report, created = CarReport.objects.get_or_create(
        car=car,
        buyer=request.user,
        defaults={'status': 'pending'}
    )
    
    if created:
        # In a real app, you might trigger a worker or payment flow here
        pass
        
    return redirect('cars:detail', pk=car.pk)
