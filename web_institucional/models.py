from django.db import models
from django.utils import timezone

class Circunscripcion(models.Model):
    nombre = models.CharField(max_length=100, verbose_name="Nombre de la Circunscripción")
    autoridad_local = models.CharField(max_length=150, verbose_name="Presidente / Autoridad")
    enlace_oficial = models.URLField(verbose_name="Enlace Oficial (Link)", blank=True, null=True)
    direccion = models.CharField(max_length=200, verbose_name="Dirección Física", blank=True)
    telefono = models.CharField(max_length=50, verbose_name="Teléfono de Contacto", blank=True)
    email = models.EmailField(verbose_name="Correo Electrónico", blank=True)

    class Meta:
        verbose_name = "Circunscripción"
        verbose_name_plural = "Circunscripciones"

    def __str__(self):
        return self.nombre


class Noticia(models.Model):
    titulo = models.CharField(max_length=200, verbose_name="Título de la Noticia")
    contenido = models.TextField(verbose_name="Contenido de la Circular / Noticia")
    fecha_publicacion = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Publicación")

    foto_principal = models.ImageField(upload_to='noticias/', verbose_name="Foto Principal", blank=True, null=True)
    fecha_vencimiento = models.DateTimeField(verbose_name="Mostrar hasta (Opcional)", blank=True, null=True)
    
    class Meta:
        verbose_name = "Noticia / Circular"
        verbose_name_plural = "Noticias y Circulares"
        ordering = ['-fecha_publicacion']  # Esto hace que la más nueva aparezca primero automáticamente



    def __str__(self):
        return self.titulo

class AlertaEmergente(models.Model):
    titulo = models.CharField(max_length=200, verbose_name="Título del Comunicado Urgente")
    contenido = models.TextField(verbose_name="Texto de la Alerta / Información")
    imagen = models.ImageField(upload_to='alertas/', verbose_name="Imagen del Cartel (Opcional)", blank=True, null=True)
    activo = models.BooleanField(default=False, verbose_name="¿Mostrar este cartel en la web ahora mismo?")
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Alerta Emergente (Pop-up)"
        verbose_name_plural = "Alertas Emergentes (Pop-up)"

    def __str__(self):
        return f"Alerta: {self.titulo} - [{'ACTIVA' if self.activo else 'APAGADA'}]"


class Autoridad(models.Model):
    nombre_completo = models.CharField(max_length=200, verbose_name="Nombre Completo")
    cargo = models.CharField(max_length=100, verbose_name="Cargo / Función")
    foto = models.ImageField(upload_to="autoridades/", blank=True, null=True, verbose_name="Foto de Perfil")
    orden_visual = models.IntegerField(default=0, verbose_name="Orden de aparición")

    class Meta:
        verbose_name = "Autoridad / Miembro Directivo"
        verbose_name_plural = "Comisión Directiva - Autoridades"
        ordering = ['orden_visual']

    def __str__(self):
        return f"{self.cargo} - {self.nombre_completo}"


class Reglamento(models.Model):
    titulo = models.CharField(max_length=200, verbose_name="Título del Reglamento / Estatuto")
    archivo_pdf = models.FileField(upload_to="reglamentos/", verbose_name="Archivo PDF Oficial")
    fecha_subida = models.DateField(auto_now_add=True, verbose_name="Fecha de publicación")

    class Meta:
        verbose_name = "Reglamento / Estatuto"
        verbose_name_plural = "Estatutos y Reglamentos Oficiales"
        ordering = ['-fecha_subida']

    def __str__(self):
        return self.titulo


class Institucional(models.Model):
    titulo = models.CharField(max_length=200, default="Misión y Función", verbose_name="Título de la Sección")
    contenido = models.TextField(verbose_name="Texto Institucional / Leyes de Creación")
    fecha_actualizacion = models.DateField(auto_now=True, verbose_name="Última actualización")

    class Meta:
        verbose_name = "Texto de Misión y Función"
        verbose_name_plural = "Contenido de Misión y Función"

    def __str__(self):
        return self.titulo


# ==============================================================================
# ESTRUCTURA INVISIBLE DEL OBSERVATORIO DE LA JUSTICIA (Abib System)
# ==============================================================================

class AbogadoMatriculado(models.Model):
    CIRCUNSCRIPCIONES = [
        ('I', 'I - Capital'),
        ('II', 'II - Goya'),
        ('III', 'III - Curuzú Cuatiá'),
        ('IV', 'IV - Paso de los Libres'),
        ('V', 'V - Santo Tomé'),
    ]
    
    nombre_completo = models.CharField(max_length=150, verbose_name="Nombre Completo")
    matricula = models.CharField(max_length=50, unique=True, verbose_name="Número de Matrícula (Tomo/Folio)")
    circunscripcion = models.CharField(max_length=5, choices=CIRCUNSCRIPCIONES, verbose_name="Circunscripción")
    correo_electronico = models.EmailField(unique=True, verbose_name="Correo Electrónico")
    
    # Control de seguridad e histórico para la secretaria del Consejo
    codigo_verificacion = models.CharField(max_length=6, blank=True, null=True, verbose_name="Código PIN de Correo")
    esta_validado = models.BooleanField(default=False, verbose_name="Cuenta Validada por Mail")
    ya_voto = models.BooleanField(default=False, verbose_name="Ya emitió su voto este semestre")
    fecha_registro = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Registro")

    class Meta:
        verbose_name = "Abogado Registrado"
        verbose_name_plural = "Observatorio - Padrón de Abogados"
        ordering = ['-fecha_registro']

    def __str__(self):
        return f"{self.nombre_completo} - Mat: {self.matricula} ({self.get_circunscripcion_display()})"



class EncuestaSemestral(models.Model):
    titulo = models.CharField(max_length=150, verbose_name="Nombre de la Encuesta (Ej: Segundo Semestre 2026)")
    descripcion = models.TextField(blank=True, verbose_name="Instrucciones o Descripción para el Matriculado")
    fecha_apertura = models.DateTimeField(verbose_name="Fecha y Hora de Apertura (Desde)")
    fecha_cierre = models.DateTimeField(verbose_name="Fecha y Hora de Cierre (Hasta)")
    activa = models.BooleanField(default=True, verbose_name="¿Encuesta habilitada?")

    class Meta:
        verbose_name = "Encuesta Semestral"
        verbose_name_plural = "Observatorio - Encuestas Semestrales"
        ordering = ['-fecha_apertura']

    def __str__(self):
        return self.titulo


class PreguntaEncuesta(models.Model):
    encuesta = models.ForeignKey(EncuestaSemestral, on_delete=models.CASCADE, related_name="preguntas")
    texto_pregunta = models.CharField(max_length=300, verbose_name="Pregunta para el Matriculado")
    orden = models.PositiveIntegerField(default=1, verbose_name="Orden de aparición")

    class Meta:
        verbose_name = "Pregunta de Encuesta"
        verbose_name_plural = "Observatorio - Preguntas"
        ordering = ['orden']

    def __str__(self):
        return f"{self.orden}. {self.texto_pregunta}"


class OpcionRespuesta(models.Model):
    pregunta = models.ForeignKey(PreguntaEncuesta, on_delete=models.CASCADE, related_name="opciones")
    texto_opcion = models.CharField(max_length=200, verbose_name="Opción de Respuesta")

    class Meta:
        verbose_name = "Opción de Respuesta"
        verbose_name_plural = "Observatorio - Opciones"

    def __str__(self):
        return self.texto_opcion


class ParticipacionSemestral(models.Model):
    """
    Controla que cada matriculado emita un único voto por encuesta semestral.
    No guarda qué respondió, solo constata que ya ejerció su voto.
    """
    abogado = models.ForeignKey(AbogadoMatriculado, on_delete=models.CASCADE)
    encuesta = models.ForeignKey(EncuestaSemestral, on_delete=models.CASCADE)
    fecha_participacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('abogado', 'encuesta')
        verbose_name = "Constancia de Participación"
        verbose_name_plural = "Observatorio - Control de Participación"

    def __str__(self):
        return f"{self.abogado.matricula} votó en {self.encuesta.titulo}"


class VotoRespuesta(models.Model):
    """
    Urna 100% anónima: acumula las respuestas cruzadas únicamente con la circunscripción.
    """
    encuesta = models.ForeignKey(EncuestaSemestral, on_delete=models.CASCADE)
    pregunta = models.ForeignKey(PreguntaEncuesta, on_delete=models.CASCADE)
    opcion = models.ForeignKey(OpcionRespuesta, on_delete=models.CASCADE)
    circunscripcion = models.CharField(max_length=5, choices=AbogadoMatriculado.CIRCUNSCRIPCIONES)
    fecha_voto = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Voto Anónimo"
        verbose_name_plural = "Observatorio - Bolsa de Votos Anónimos"

    def __str__(self):
        return f"Voto Anónimo ({self.get_circunscripcion_display()}) - {self.opcion.texto_opcion}"

class EstadoPadronCircunscripcion(models.Model):
    circunscripcion = models.CharField(
        max_length=5,
        choices=AbogadoMatriculado.CIRCUNSCRIPCIONES,
        unique=True,
        verbose_name="Circunscripción Judicial"
    )
    padron_remitido = models.BooleanField(
        default=False,
        verbose_name="¿Remitió Padrón Oficial?"
    )
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Última actualización")

    class Meta:
        verbose_name = "Estado de Padrón por Colegio"
        verbose_name_plural = "Observatorio - Estado de Padrones"
        ordering = ['circunscripcion']

    def __str__(self):
        estado = "Habilitado" if self.padron_remitido else "Pendiente de remisión"
        return f"{self.get_circunscripcion_display()} - {estado}"


class RegistroVisita(models.Model):
    SECCIONES = [
        ('PORTAL', 'Portal Institucional'),
        ('OBSERVATORIO', 'Observatorio de la Justicia'),
    ]
    seccion = models.CharField(max_length=20, choices=SECCIONES, verbose_name="Sección Visitada")
    ubicacion = models.CharField(max_length=150, default="Corrientes / Argentina", verbose_name="Ubicación / Origen")
    fecha = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora")

    class Meta:
        verbose_name = "Registro de Visita"
        verbose_name_plural = "Estadísticas - Registro de Visitas"
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.get_seccion_display()} | {self.ubicacion} ({self.fecha.strftime('%d/%m/%Y %H:%M')})"
