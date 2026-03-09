from django.db.models import Prefetch, Q
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import UserPassesTestMixin
from django.urls import reverse_lazy
from .models import Order
from .forms import OrderForm, ManagerOrderUpdateForm


class OrderListView(LoginRequiredMixin, ListView):
    """List view for orders"""
    model = Order
    template_name = 'orders/order_list.html'
    context_object_name = 'orders'
    paginate_by = 10

    def get_queryset(self):
        return (
            Order.objects
            .filter(buyer=self.request.user)
            .select_related('car', 'car__seller')
            .prefetch_related(Prefetch('status_updates', to_attr='prefetched_status_updates'))
        )


class OrderDetailView(LoginRequiredMixin, DetailView):
    """Detail view for a single order"""
    model = Order
    template_name = 'orders/order_detail.html'
    context_object_name = 'order'

    def get_queryset(self):
        return (
            Order.objects
            .filter(buyer=self.request.user)
            .select_related('car', 'car__seller')
            .prefetch_related('status_updates')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_updates'] = self.object.status_updates.all()[:12]
        return context


class OrderCreateView(LoginRequiredMixin, CreateView):
    """Create view for placing an order"""
    model = Order
    form_class = OrderForm
    template_name = 'orders/order_form.html'
    success_url = reverse_lazy('orders:list')

    def dispatch(self, request, *args, **kwargs):
        car_id = request.GET.get('car') or request.POST.get('car')
        if car_id:
            from cars.models import Car
            car = Car.objects.filter(pk=car_id).select_related('seller').first()
            if car and car.seller_id == request.user.id:
                messages.error(request, 'Нельзя оформить заказ на собственный автомобиль.')
                return redirect('cars:detail', pk=car.pk)
        return super().dispatch(request, *args, **kwargs)

    def _selected_car_id(self):
        if self.request.method == 'POST':
            return self.request.POST.get('car')
        return self.request.GET.get('car')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user

        # if a car is specified in the query string, pre-select it
        car_id = self._selected_car_id()
        if car_id and self.request.method == 'GET':
            kwargs.setdefault('initial', {})['car'] = car_id
        return kwargs

    def get_context_data(self, **kwargs):
        # pass car object to the template so we can display it
        context = super().get_context_data(**kwargs)
        car_id = self._selected_car_id()
        if car_id:
            from cars.models import Car
            context['car'] = Car.objects.filter(pk=car_id).first()
        return context

    def form_valid(self, form):
        form.instance.buyer = self.request.user
        messages.success(self.request, 'Order created successfully.')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Please fix the form errors and submit again.')
        return super().form_invalid(form)


def simulate_payment(request, order_id):
    """Simulate payment for an order"""
    order = get_object_or_404(Order, id=order_id, buyer=request.user)

    if request.method == 'POST':
        # Simulate payment - in real app, integrate with Stripe
        order.payment_status = 'paid'
        order.status = 'processing'
        order.save()

        # Update car status to pending so seller knows it has been purchased
        order.car.status = 'pending'
        order.car.save()

        return redirect('orders:detail', pk=order.id)

    return render(request, 'orders/simulate_payment.html', {'order': order})


class ManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Allow only manager/admin users."""

    def test_func(self):
        user = self.request.user
        return user.is_superuser or user.is_staff or getattr(user, 'role', '') == 'admin'


class ManagerOrderListView(ManagerRequiredMixin, ListView):
    model = Order
    template_name = 'orders/manager_order_list.html'
    context_object_name = 'orders'
    paginate_by = 20

    def get_queryset(self):
        queryset = (
            Order.objects
            .select_related('buyer', 'car', 'car__seller')
            .prefetch_related('status_updates')
        )
        status = self.request.GET.get('status', '').strip()
        payment_status = self.request.GET.get('payment_status', '').strip()
        query = self.request.GET.get('q', '').strip()

        if status:
            queryset = queryset.filter(status=status)
        if payment_status:
            queryset = queryset.filter(payment_status=payment_status)
        if query:
            search_q = (
                Q(buyer__username__icontains=query) |
                Q(car__brand__icontains=query) |
                Q(car__model__icontains=query)
            )
            if query.isdigit():
                search_q = search_q | Q(id=int(query))
            queryset = queryset.filter(search_q)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = Order.STATUS_CHOICES
        context['payment_choices'] = Order.PAYMENT_STATUS
        context['stats'] = {
            'all': Order.objects.count(),
            'pending': Order.objects.filter(status='pending').count(),
            'processing': Order.objects.filter(status='processing').count(),
            'completed': Order.objects.filter(status='completed').count(),
        }
        return context


class ManagerOrderDetailView(ManagerRequiredMixin, DetailView):
    model = Order
    template_name = 'orders/manager_order_detail.html'
    context_object_name = 'order'

    def get_queryset(self):
        return (
            Order.objects
            .select_related('buyer', 'car', 'car__seller')
            .prefetch_related('status_updates')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_updates'] = self.object.status_updates.all()[:20]
        context['form'] = kwargs.get('form') or ManagerOrderUpdateForm(instance=self.object)
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = ManagerOrderUpdateForm(request.POST, instance=self.object)
        if form.is_valid():
            order = form.save()
            if order.status == 'completed':
                order.car.status = 'sold'
            elif order.status == 'cancelled':
                order.car.status = 'available'
            else:
                order.car.status = 'pending'
            order.car.save(update_fields=['status'])
            messages.success(request, 'Order has been updated.')
            return redirect('orders:manager_detail', pk=order.pk)

        messages.error(request, 'Please fix form errors.')
        context = self.get_context_data(form=form)
        return self.render_to_response(context)
