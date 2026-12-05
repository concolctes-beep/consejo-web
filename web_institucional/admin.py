from django.contrib import admin
from .models import Circunscripcion, Noticia, AlertaEmergente, Autoridad, Reglamento, Institucional

@admin.register(Circunscripcion)
class CircunscripcionAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'autoridad_local', 'telefono', 'email')
    search_fields = ('nombre', 'autoridad_local')
    list_filter = ('nombre',)

@admin.register(Noticia)
class NoticiaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'fecha_publicacion')
    search_fields = ('titulo', 'contenido')
    list_filter = ('fecha_publicacion',)
    date_hierarchy = 'fecha_publicacion'  # Agrega una barra de navegación por fechas arriba

# Pegá esto abajo de todo para habilitar el formulario interactivo:
@admin.register(AlertaEmergente)
class AlertaEmergenteAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'activo', 'fecha_creacion')
    list_editable = ('activo',)  # Esto te permite prender/apagar el cartel con un clic en el listado
    search_fields = ('titulo', 'contenido')


# Dejá tus registros viejos como están y pegá esta configuración abajo de todo:

@admin.register(Autoridad)
class AutoridadAdmin(admin.ModelAdmin):
    list_display = ('cargo', 'nombre_completo', 'orden_visual')
    list_editable = ('orden_visual',)
    search_fields = ('nombre_completo', 'cargo')

@admin.register(Reglamento)
class ReglamentoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'fecha_subida')
    search_fields = ('titulo',)

@admin.register(Institucional)
class InstitucionalAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'fecha_actualizacion')


from .models import AbogadoMatriculado

@admin.register(AbogadoMatriculado)
class AbogadoMatriculadoAdmin(admin.ModelAdmin):
    # Columnas prolijas que va a ver la secretaria en su pantalla
    list_display = ('nombre_completo', 'matricula', 'circunscripcion', 'correo_electronico', 'esta_validado', 'fecha_registro')
    
    # Filtros rápidos a la derecha para separar por ciudad o estado de cuenta
    list_filter = ('circunscripcion', 'esta_validado', 'fecha_registro')
    
    # Buscador inteligente en tiempo real arriba de todo
    search_fields = ('nombre_completo', 'matricula', 'correo_electronico')
    
    # Permite a la secretaria validar o congelar cuentas desde la lista sin entrar al registro
    list_editable = ('esta_validado',)

from .models import (
    EncuestaSemestral, PreguntaEncuesta, OpcionRespuesta, 
    ParticipacionSemestral, VotoRespuesta
)


class OpcionInline(admin.TabularInline):
    model = OpcionRespuesta
    extra = 3  # Muestra 3 renglones listos para cargar opciones en cada pregunta


@admin.register(PreguntaEncuesta)
class PreguntaEncuestaAdmin(admin.ModelAdmin):
    list_display = ('orden', 'texto_pregunta', 'encuesta')
    list_filter = ('encuesta',)
    inlines = [OpcionInline]


class PreguntaInline(admin.TabularInline):
    model = PreguntaEncuesta
    extra = 1
    show_change_link = True  # Permite entrar con un clic a cargarle sus opciones


@admin.register(EncuestaSemestral)
class EncuestaSemestralAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'fecha_apertura', 'fecha_cierre', 'activa')
    list_editable = ('activa',)
    inlines = [PreguntaInline]


@admin.register(ParticipacionSemestral)
class ParticipacionSemestralAdmin(admin.ModelAdmin):
    list_display = ('abogado', 'encuesta', 'fecha_participacion')
    list_filter = ('encuesta', 'fecha_participacion')
    search_fields = ('abogado__nombre_completo', 'abogado__matricula')


@admin.register(VotoRespuesta)
class VotoRespuestaAdmin(admin.ModelAdmin):
    list_display = ('encuesta', 'pregunta', 'opcion', 'circunscripcion', 'fecha_voto')
    list_filter = ('encuesta', 'circunscripcion', 'pregunta')

from .models import EstadoPadronCircunscripcion, RegistroVisita

@admin.register(EstadoPadronCircunscripcion)
class EstadoPadronCircunscripcionAdmin(admin.ModelAdmin):
    list_display = ('circunscripcion', 'padron_remitido', 'fecha_actualizacion')
    list_editable = ('padron_remitido',)

@admin.register(RegistroVisita)
class RegistroVisitaAdmin(admin.ModelAdmin):
    list_display = ('seccion', 'ubicacion', 'fecha')
    list_filter = ('seccion', 'fecha', 'ubicacion')
    readonly_fields = ('seccion', 'ubicacion', 'fecha')
