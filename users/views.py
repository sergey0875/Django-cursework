import secrets

from django.conf import settings
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import UpdateView, ListView
from django.views.generic.edit import CreateView

from .forms import UserRegisterForm, UserProfileForm
from .models import CustomUser


class RegisterView(CreateView):
    model = CustomUser
    form_class = UserRegisterForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False  # Запрещает вход до подтверждения почты
        token = secrets.token_hex(16)
        user.token = token
        user.save()

        self.send_verification_email(user.email, token)
        return super().form_valid(form)

    def send_verification_email(self, user_email, token):
        host = self.request.get_host()
        url = f'http://{host}/users/email-confirm/{token}/'
        subject = 'Подтверждение регистрации в сервисе рассылок'
        message = f'Спасибо за регистрацию! Для активации аккаунта перейдите по ссылке: {url}'
        send_mail(subject, message, settings.EMAIL_HOST_USER, [user_email])


def email_verification(request, token):
    user = get_object_or_404(CustomUser, token=token)
    user.is_active = True
    user.token = None
    user.save()
    return redirect(reverse('users:login'))


class UserUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = UserProfileForm
    template_name = 'users/customuser_form.html'
    success_url = reverse_lazy('mailinglist:home')

    def get_object(self, queryset=None):
        return self.request.user


#  Функционал менеджера

class UserListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = CustomUser
    template_name = 'users/user_list.html'
    permission_required = 'users.can_view_all_users'


@login_required
@permission_required('users.can_block_user', raise_exception=True)
def toggle_user_block(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    if not user.is_superuser:
        user.is_active = not user.is_active
        user.save()
    return redirect('users:user_list')

