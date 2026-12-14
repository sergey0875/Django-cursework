from django.views.decorators.cache import cache_page
from  django.urls import path

from mailinglist.views import RecipientCreateView, RecipientDeleteView, RecipientDetailView, RecipientListView, \
        RecipientUpdateView, MessageCreateView, MessageDeleteView, MessageDetailView, MessageUpdateView, \
        MessageListView, MailinglistCreateView, MailinglistDeleteView, MailinglistDetailView, MailinglistListView, \
        MailinglistUpdateView, HomeView, StartMailingView, AttemptListView, disable_mailing

app_name = 'mailing'


urlpatterns = [
path('', HomeView.as_view(), name='home'),
path('mailinglist/<int:pk>/disable/', disable_mailing, name='disable_mailing'),

path('recipient/create/', RecipientCreateView.as_view(), name = 'recipient'),
path('recipient/delete/<int:pk>/', RecipientDeleteView.as_view(), name = 'recipient_delete'),
path('recipient/<int:pk>/', RecipientDetailView.as_view(), name = 'recipient_detail'),
path('recipient/', RecipientListView.as_view(), name = 'recipient_list'),
path('recipient/update/<int:pk>/', RecipientUpdateView.as_view(), name = 'recipient_update'),


path('message/create/', MessageCreateView.as_view(), name = 'message'),
path('message/delete/<int:pk>/', MessageDeleteView.as_view(), name = 'message_delete'),
path('message/<int:pk>/', MessageDetailView.as_view(), name = 'message_detail'),
path('message/',cache_page(60)(MessageListView.as_view()), name = 'message_list'), # Кеширование главной страницы на 60 сек
path('message/update/<int:pk>/', MessageUpdateView.as_view(), name = 'message_update'),


path('mailinglist/create/', MailinglistCreateView.as_view(), name = 'mailinglist_create'),
path('mailinglist/delete/<int:pk>/', MailinglistDeleteView.as_view(), name = 'mailinglist_delete'),
path('mailinglist/<int:pk>/', MailinglistDetailView.as_view(), name = 'mailinglist_detail'),
path('mailinglist/', MailinglistListView.as_view(), name = 'mailinglist_list'),
path('mailinglist/update/<int:pk>/', MailinglistUpdateView.as_view(), name = 'mailinglist_update'),

path('', HomeView.as_view(), name='home'),
path('mailinglist/<int:pk>/start/', StartMailingView.as_view(), name='mailinglist_start'),
path('attempts/', AttemptListView.as_view(), name='attempt_list'),

        ]