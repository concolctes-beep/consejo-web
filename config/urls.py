from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse
from django.contrib.sitemaps import Sitemap
from django.contrib.sitemaps.views import sitemap
from django.urls import reverse
from web_institucional.views import (
    inicio, detalle_noticia, autoridades, reglamentos_view, 
    mision_funcion_view, registro_observatorio_oculto, validar_observatorio,
    acceso_encuesta, votar_encuesta, resultados_encuesta, monitoreo_autoridades
)

class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'
    def items(self):
        return ['inicio', 'autoridades', 'reglamentos', 'mision_funcion']
    def location(self, item):
        return reverse(item)

def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Sitemap: https://consejosuperior.org.ar",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")

def ping_view(request):
    return HttpResponse("OK", content_type="text/plain")

urlpatterns = [
    path('ping/', ping_view, name='ping'),
    path('admin/', admin.site.urls),
    path('robots.txt', robots_txt),
    path('sitemap.xml', sitemap, {'sitemaps': {'static': StaticViewSitemap}}),
    path('', inicio, name='inicio'),
    path('noticia/<int:noticia_id>/', detalle_noticia, name='detalle_noticia'),
    path('autoridades/', autoridades, name='autoridades'),
    path('reglamentos/', reglamentos_view, name='reglamentos'),
    path('mision-funcion/', mision_funcion_view, name='mision_funcion'),
    path('observatorio/registro/', registro_observatorio_oculto, name='registro_observatorio_oculto'),
    path('observatorio/validar/<int:abogado_id>/', validar_observatorio, name='validar_observatorio'),
    path('observatorio/encuesta/', acceso_encuesta, name='acceso_encuesta'),
    path('observatorio/votar/', votar_encuesta, name='votar_encuesta'),
    path('observatorio/resultados/<int:encuesta_id>/', resultados_encuesta, name='resultados_encuesta'),
    path('observatorio/seguimiento/', monitoreo_autoridades, name='monitoreo_autoridades'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
