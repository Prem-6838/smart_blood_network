from .models import ChatNotification


def notification_count(request):
    if not request.user.is_authenticated:
        return {'unread_notification_count': 0}

    return {
        'unread_notification_count': ChatNotification.objects.filter(
            user=request.user,
            is_read=False,
        ).count()
    }
