from django.contrib import admin
from mailinglist.models import Recipient, Message, Mailinglist


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = ("id","full_name", "comment")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'body', 'subject')



@admin.register(Mailinglist)
class MailinglistAdmin(admin.ModelAdmin):
    list_display = ("id", "message", "start_time", "end_time", "status")
    list_filter = ("status",)
    readonly_fields = ("status",)
    filter_horizontal = ("recipients",)