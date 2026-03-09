from django import template

register = template.Library()

@register.filter
def filter_user(queryset, user):
    if not user.is_authenticated:
        return None
    return queryset.filter(buyer=user).first()
