from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse


def health_check(request):
    return JsonResponse({'status': 'ok'})


urlpatterns = [
    path('admin/', admin.site.urls),
    path('health/', health_check),
    path('api/auth/', include('accounts.urls')),
    path('api/players/', include('playerdata.urls')),
    path('api/analytics/', include('analytics.urls')),
    path('api/advisor/', include('advisor.urls')),
]
