from django.contrib import messages
from django.contrib.auth.decorators import permission_required, login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.cache import cache
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, UpdateView, DeleteView, DetailView, ListView, TemplateView

from mailinglist.models import Recipient, Message, Mailinglist, MailingAttempt
from mailinglist.services import send_mailing


class OwnerCreateMixin(LoginRequiredMixin, CreateView):
    """Автоматически привязывает создаваемый объект к текущему пользователю."""
    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class OwnerRequiredMixin(UserPassesTestMixin):
    """Запрещает редактирование и удаление чужих записей (даже Менеджеру)."""
    def test_func(self):
        obj = self.get_object()
        return obj.owner == self.request.user or self.request.user.is_superuser


#  Получатели

class RecipientCreateView(OwnerCreateMixin):
    model = Recipient
    fields = ('email', 'full_name', 'comment')
    success_url = reverse_lazy('mailinglist:recipient_list')


class RecipientUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Recipient
    fields = ('email', 'full_name', 'comment')
    success_url = reverse_lazy('mailinglist:recipient_list')


class RecipientListView(LoginRequiredMixin, ListView):
    model = Recipient

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Managers').exists() or user.is_superuser:
            return Recipient.objects.all()
        return Recipient.objects.filter(owner=user)


class RecipientDetailView(LoginRequiredMixin, DetailView):
    model = Recipient

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Managers').exists() or user.is_superuser:
            return Recipient.objects.all()
        return Recipient.objects.filter(owner=user)


class RecipientDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Recipient
    template_name = 'mailinglist/_confirm_delete.html'
    context_object_name = 'mailinglist'
    success_url = reverse_lazy('mailinglist:recipient_list')


# Сообщения

class MessageCreateView(OwnerCreateMixin):
    model = Message
    fields = ('subject', 'body')
    success_url = reverse_lazy('mailinglist:message_list')


class MessageUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Message
    fields = ('subject', 'body')
    success_url = reverse_lazy('mailinglist:message_list')


class MessageListView(LoginRequiredMixin, ListView):
    model = Message

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Managers').exists() or user.is_superuser:
            return Message.objects.all()
        return Message.objects.filter(owner=user)


class MessageDetailView(LoginRequiredMixin, DetailView):
    model = Message

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Managers').exists() or user.is_superuser:
            return Message.objects.all()
        return Message.objects.filter(owner=user)


class MessageDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Message
    template_name = 'mailinglist/message_confirm_delete.html'
    context_object_name = 'mailinglist'
    success_url = reverse_lazy('mailinglist:message_list')


# Рассылки

class MailinglistCreateView(OwnerCreateMixin):
    model = Mailinglist
    fields = ('start_time', 'end_time', 'message', 'recipients')
    success_url = reverse_lazy('mailinglist:mailinglist_list')


class MailinglistUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Mailinglist
    fields = ('start_time', 'end_time', 'message', 'recipients')
    success_url = reverse_lazy('mailinglist:mailinglist_list')


class MailinglistListView(LoginRequiredMixin, ListView):
    model = Mailinglist

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Managers').exists() or user.is_superuser:
            queryset = Mailinglist.objects.all()
        else:
            queryset = Mailinglist.objects.filter(owner=user)

        for mailing in queryset:
            mailing.update_status()
        return queryset


class MailinglistDetailView(LoginRequiredMixin, DetailView):
    model = Mailinglist

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Managers').exists() or user.is_superuser:
            return Mailinglist.objects.all()
        return Mailinglist.objects.filter(owner=user)

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.update_status()
        return obj


class MailinglistDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Mailinglist
    template_name = 'mailinglist/mailinglist_confirm_delete.html'
    context_object_name = 'mailinglist'
    success_url = reverse_lazy('mailinglist:mailinglist_list')


@login_required
@permission_required('mailinglist.can_disable_mailing', raise_exception=True)
def disable_mailing(request, pk):
    """Отключение рассылки Менеджером."""
    mailing = get_object_or_404(Mailinglist, pk=pk)
    mailing.status = Mailinglist.STATUS_COMPLETED
    mailing.save()

    cache.clear()

    messages.success(request, f'Рассылка "{mailing}" отключена менеджером.')
    return redirect('mailinglist:mailinglist_list')


# Попытки и Главная

class AttemptListView(LoginRequiredMixin, ListView):
    model = MailingAttempt
    template_name = 'mailinglist/attempt_list.html'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Managers').exists() or user.is_superuser:
            return MailingAttempt.objects.all()
        return MailingAttempt.objects.filter(mailing__owner=user)


class HomeView(TemplateView):
    template_name = 'mailinglist/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()

        for mailing in Mailinglist.objects.all():
            mailing.update_status()

        context['total_mailings'] = Mailinglist.objects.count()
        context['active_mailings'] = Mailinglist.objects.filter(
            start_time__lte=now,
            end_time__gte=now,
            status=Mailinglist.STATUS_STARTED,
        ).count()
        context['unique_recipients'] = Recipient.objects.count()

        if self.request.user.is_authenticated:
            user_attempts = MailingAttempt.objects.filter(mailing__owner=self.request.user)
            context['user_successful_attempts'] = user_attempts.filter(status=MailingAttempt.STATUS_SUCCESS).count()
            context['user_failed_attempts'] = user_attempts.filter(status=MailingAttempt.STATUS_FAILED).count()
            context['user_sent_messages'] = context['user_successful_attempts']

        return context


class StartMailingView(LoginRequiredMixin, View):
    def post(self, request, pk):
        mailing = get_object_or_404(Mailinglist, pk=pk, owner=request.user)
        is_sent, result_message = send_mailing(mailing)
        cache.clear()
        if is_sent:
            messages.success(request, result_message)
        else:
            messages.error(request, result_message)
        return redirect('mailinglist:mailinglist_detail', pk=pk)
