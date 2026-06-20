from django.contrib import admin
from .models import AISuggestion


@admin.register(AISuggestion)
class AISuggestionAdmin(admin.ModelAdmin):
    list_display = ('profile', 'requested_by', 'created_at')
    list_filter = ('created_at',)