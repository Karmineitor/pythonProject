"""
URL configuration for Mysite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from django.contrib.sitemaps.views import sitemap
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from home.views import github_webhook
from ilustres.sitemaps import IlustresStaticSitemap, PollsStaticSitemap

sitemaps = {
    'ilustres': IlustresStaticSitemap,
    'polls': PollsStaticSitemap,
}

urlpatterns = [
    path("webhook/", github_webhook, name="github_webhook"),
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain")),
    path("sitemap.xml", sitemap, {'sitemaps': sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    path("", include("home.urls")),
    path("ilustres/obras/", include("polls.urls")),
    path("ilustres/", include("ilustres.urls")),
    path('admin/', admin.site.urls),
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path('docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('accounts/', include('allauth.urls')),
    path('payments/', include('payments.urls')),
    path('reserva_ya/', include('reserva_ya.urls')),
    path('vacantes/', include('vacantes.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
