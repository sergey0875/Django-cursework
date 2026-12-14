from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from .views import RegisterView, UserUpdateView, email_verification, UserListView, toggle_user_block

app_name = 'users'

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', RegisterView.as_view(), name='register'),
    path('profile/', UserUpdateView.as_view(), name='users_update'),
    path('email-confirm/<str:token>/', email_verification, name='email-confirm'),

    # Управление пользователями (для менеджера)
    path('list/', UserListView.as_view(), name='user_list'),
    path('block/<int:pk>/', toggle_user_block, name='toggle_user_block'),

    # Восстановление пароля
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='users/password_reset_form.html',
        email_template_name='users/password_reset_email.html',
        from_email='Serggg1205@yandex.ru',
        success_url=reverse_lazy('users:password_reset_done')
    ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='users/password_reset_done.html'
    ), name='password_reset_done'),
    path('password-reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='users/password_reset_confirm.html',
        success_url=reverse_lazy('users:password_reset_complete')
    ), name='password_reset_complete'),
    path('password-reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='users/password_reset_complete.html'
    ), name='password_reset_complete'),
]
