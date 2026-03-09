from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.auth import get_user_model
User = get_user_model()
from .models import Conversation, Message
from cars.models import Car


class ConversationListView(LoginRequiredMixin, ListView):
    """List view for user's conversations"""
    model = Conversation
    template_name = 'chat/conversation_list.html'
    context_object_name = 'conversations'
    
    def get_queryset(self):
        return Conversation.objects.filter(
            participants=self.request.user
        ).prefetch_related('participants', 'messages')


class ConversationDetailView(LoginRequiredMixin, DetailView):
    """Detail view for a single conversation with messages"""
    model = Conversation
    template_name = 'chat/conversation_detail.html'
    context_object_name = 'conversation'
    
    def get_queryset(self):
        return Conversation.objects.filter(
            participants=self.request.user
        ).prefetch_related('participants', 'messages')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['messages'] = self.object.messages.all().order_by('timestamp')
        return context


@login_required
def create_conversation(request):
    """Create a new conversation with a seller or related to an order.

    Accepts either POST or GET data. The caller may provide ``seller_id`` and
    ``car_id`` directly, or alternatively an ``order`` id which is used to
    resolve the seller/car pair from an existing order belonging to the
    requesting user.
    """

    seller = None
    car = None
    seller_id = None
    car_id = None

    if request.method == 'POST':
        seller_id = request.POST.get('seller_id')
        car_id = request.POST.get('car_id')
        order_id = request.POST.get('order')
        if order_id and (not seller_id or not car_id):
            from orders.models import Order
            try:
                order_obj = Order.objects.get(id=order_id, buyer=request.user)
                seller = order_obj.car.seller
                car = order_obj.car
            except Order.DoesNotExist:
                pass
    else:
        seller_id = request.GET.get('seller_id')
        car_id = request.GET.get('car')
        order_id = request.GET.get('order')
        if order_id:
            from orders.models import Order
            try:
                order_obj = Order.objects.get(id=order_id, buyer=request.user)
                seller = order_obj.car.seller
                car = order_obj.car
            except Order.DoesNotExist:
                pass

    # if we still don't have seller/car but ids were provided, fetch them
    if seller_id and not seller:
        seller = get_object_or_404(User, id=seller_id)
    if car_id and not car:
        car = get_object_or_404(Car, id=car_id)

    if not seller or not car:
        # nothing we can do; send user back to referring page
        return redirect(request.META.get('HTTP_REFERER', '/'))

    conversation = Conversation.objects.filter(
        participants=request.user
    ).filter(
        participants=seller
    ).filter(
        car=car
    ).first()

    if not conversation:
        conversation = Conversation.objects.create(car=car)
        conversation.participants.add(request.user, seller)
        conversation.save()

    return redirect('chat:detail', pk=conversation.id)


@login_required
@require_POST
def send_message(request, conversation_id):
    """AJAX endpoint to send a message"""
    conversation = get_object_or_404(
        Conversation, 
        id=conversation_id, 
        participants=request.user
    )
    
    content = request.POST.get('content')
    if content:
        message = Message.objects.create(
            conversation=conversation,
            sender=request.user,
            content=content
        )
        return JsonResponse({
            'status': 'success',
            'message': {
                'content': message.content,
                'sender': message.sender.username,
                'timestamp': message.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            }
        })
    
    return JsonResponse({'status': 'error', 'message': 'Content is required'}, status=400)


@login_required
def get_messages(request, conversation_id):
    """AJAX endpoint to get messages for a conversation"""
    conversation = get_object_or_404(
        Conversation, 
        id=conversation_id, 
        participants=request.user
    )
    
    messages = conversation.messages.all().order_by('timestamp')
    
    return JsonResponse({
        'messages': [{
            'content': m.content,
            'sender': m.sender.username,
            'timestamp': m.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        } for m in messages]
    })
