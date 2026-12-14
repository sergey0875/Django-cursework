from django.conf import settings
from django.utils import timezone


from django.core.exceptions import ValidationError
from django.db import models



class Recipient(models.Model):
    email = models.EmailField(unique=True, verbose_name='Email')
    full_name = models.CharField(max_length=255, verbose_name='Ф. И. О.')
    comment = models.TextField(blank=True, null=True, verbose_name='Комментарий')
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Владелец',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = 'Получатель рассылки'
        verbose_name_plural = 'Получатели рассылки'
        ordering = ['full_name']


class Message(models.Model):
    body = models.TextField(verbose_name="Тело письма")
    subject = models.CharField(max_length=255, verbose_name="Тема письма")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Владелец',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.subject


    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['subject']



class Mailinglist(models.Model):

    STATUS_CREATED = "Создана"
    STATUS_STARTED = "Запущена"
    STATUS_COMPLETED = "Завершена"

    STATUS_CHOICES = [
        (STATUS_CREATED, "Создана"),
        (STATUS_STARTED, "Запущена"),
        (STATUS_COMPLETED, "Завершена"),
    ]


    start_time = models.DateTimeField(verbose_name="дата и время начала отправки")
    end_time = models.DateTimeField(verbose_name="дата и время окончания отправки")
    status = models.CharField(max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CREATED,
        verbose_name="статус")
    message = models.ForeignKey(Message, on_delete=models.CASCADE,
        related_name="mailings",
        verbose_name="сообщение")
    recipients = models.ManyToManyField(Recipient,
        related_name="mailings",
        verbose_name="получатели")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Владелец',
        null=True,
        blank=True
    )

    def update_status(self):

        if self.status == self.STATUS_COMPLETED:
            return

        now = timezone.now()
        if now < self.start_time:
            new_status = self.STATUS_CREATED
        elif self.start_time <= now <= self.end_time:
            new_status = self.STATUS_STARTED
        else:
            new_status = self.STATUS_COMPLETED

        if self.status != new_status:
            self.status = new_status
            self.save(update_fields=["status"])

    def clean(self):
        super().clean()
        now = timezone.now()
        if self.start_time and self.start_time < now:
            raise ValidationError({"start_time": "Дата начала рассылки не может быть в прошлом."})
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError({"end_time": "Дата начала должна быть раньше даты окончания."})

    def __str__(self):
        return f"Рассылка #{self.pk} ({self.status})"

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        permissions = [
            ('can_disable_mailing', 'Может отключать рассылки'),
        ]


class MailingAttempt(models.Model):
    STATUS_SUCCESS = "Успешно"
    STATUS_FAILED = "Не успешно"

    STATUS_CHOICES = [
        (STATUS_SUCCESS, "Успешно"),
        (STATUS_FAILED, "Не успешно"),
    ]

    attempt_time = models.DateTimeField(auto_now_add=True, verbose_name="дата и время попытки")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, verbose_name="статус")
    server_response = models.TextField(blank=True, null=True, verbose_name="ответ почтового сервера")
    mailing = models.ForeignKey(
        Mailinglist,
        on_delete=models.CASCADE,
        related_name="attempts",
        verbose_name="рассылка",
    )


    def __str__(self):
        return f"Попытка #{self.pk} ({self.status})"

    class Meta:
        verbose_name = "Попытка рассылки"
        verbose_name_plural = "Попытки рассылок"
        ordering = ["-attempt_time"]
