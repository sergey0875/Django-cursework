from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from .models import MailingAttempt


def send_mailing(mailing):
    """Запускает отправку писем для конкретной рассылки и сохраняет попытки."""
    now = timezone.now()
    mailing.update_status()

    if not (mailing.start_time <= now <= mailing.end_time):
        return False, "Рассылка не может быть запущена: текущее время не входит в интервал отправки."

    recipients = mailing.recipients.all()
    if not recipients.exists():
        return False, "У рассылки нет ни одного получателя."

    success_count = 0
    error_count = 0

    for recipient in recipients:
        try:
            send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient.email],
                fail_silently=False,
            )
            MailingAttempt.objects.create(
                status=MailingAttempt.STATUS_SUCCESS,
                server_response=f"Письмо успешно отправлено на {recipient.email}",
                mailing=mailing,
            )
            success_count += 1
        except Exception as e:
            MailingAttempt.objects.create(
                status=MailingAttempt.STATUS_FAILED,
                server_response=str(e),
                mailing=mailing,
            )
            error_count += 1

    return True, f"Отправка завершена. Успешно: {success_count}, с ошибкой: {error_count}."
