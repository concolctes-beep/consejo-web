import random
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from .models import (
    Noticia, Circunscripcion, AlertaEmergente, 
    Autoridad, Reglamento, Institucional, AbogadoMatriculado,
    EncuestaSemestral, PreguntaEncuesta, OpcionRespuesta,
    ParticipacionSemestral, VotoRespuesta,
    EstadoPadronCircunscripcion, RegistroVisita
)

def _registrar_visita_silenciosa(request, seccion):
    """Anota la visita y la ciudad detectada por Cloudflare/Proxy sin molestar al usuario"""
    if request.user.is_authenticated:
        return  # No contamos tus propias visitas cuando estás logueado
    ciudad = request.META.get('HTTP_CF_IPCITY', '')
    region = request.META.get('HTTP_CF_REGION', '')
    pais = request.META.get('HTTP_CF_IPCOUNTRY', 'AR')
    if ciudad:
        ubicacion = f"{ciudad}, {region} ({pais})" if region else f"{ciudad} ({pais})"
    else:
        ubicacion = "Acceso Directo / Local"
    RegistroVisita.objects.create(seccion=seccion, ubicacion=ubicacion)


def inicio(request):
    _registrar_visita_silenciosa(request, 'PORTAL')
    ahora = timezone.now()
    noticias = Noticia.objects.filter(
        Q(fecha_vencimiento__isnull=True) | Q(fecha_vencimiento__gt=ahora)
    ).order_by('-fecha_publicacion')[:12]
    circunscripciones = Circunscripcion.objects.all()
    alerta_activa = AlertaEmergente.objects.filter(activo=True).order_by('-fecha_creacion').first()
    sede_central = Circunscripcion.objects.filter(nombre__icontains="Sede Central").first()
    
    encuesta_activa = EncuestaSemestral.objects.filter(
        activa=True,
        fecha_apertura__lte=ahora,
        fecha_cierre__gte=ahora
    ).first()

    context = {
        'noticias': noticias,
        'circunscripciones': circunscripciones,
        'alerta_activa': alerta_activa,
        'sede_central': sede_central,
        'encuesta_activa': encuesta_activa,
    }
    return render(request, 'web_institucional/inicio.html', context)


def detalle_noticia(request, noticia_id):
    noticia = Noticia.objects.get(id=noticia_id)
    return render(request, 'web_institucional/detalle_noticia.html', {'noticia': noticia})


def autoridades(request):
    enviado = False
    error_envio = False
    if request.method == 'POST':
        nombre = request.POST.get('nombre_completo')
        correo_usuario = request.POST.get('email')
        asunto_motivo = request.POST.get('asunto')
        mensaje_cuerpo = request.POST.get('mensaje')
        
        contenido_completo = f"Nombre: {nombre}\nCorreo: {correo_usuario}\n\nMensaje:\n{mensaje_cuerpo}"
        
        try:
            send_mail(
                subject=f"Contacto Web: {asunto_motivo}",
                message=contenido_completo,
                from_email=None,
                recipient_list=['Consejosupctes@hotmail.com'],
                fail_silently=False,
            )
            enviado = True
        except Exception as e:
            print("ERROR ENVIO CONTACTO AUTORIDADES:", e)
            error_envio = True
        
    comision = Autoridad.objects.all()
    return render(request, 'web_institucional/autoridades.html', {
        'comision': comision,
        'enviado': enviado,
        'error_envio': error_envio,
    })


def reglamentos_view(request):
    lista_reglamentos = Reglamento.objects.all()
    return render(request, 'web_institucional/reglamentos.html', {'reglamentos': lista_reglamentos})


def mision_funcion_view(request):
    textos_institucionales = Institucional.objects.all()
    return render(request, 'web_institucional/mision_funcion.html', {'textos': textos_institucionales})


def _enviar_pin_abogado(abogado):
    pin_seguridad = str(random.randint(100000, 999999))
    abogado.codigo_verificacion = pin_seguridad
    abogado.save()
    cuerpo_mail = (
        f"Estimado/a Dr./Dra. {abogado.nombre_completo},\n\n"
        f"Su código PIN de acceso para el Observatorio de la Justicia (Matrícula: {abogado.matricula}) es:\n\n"
        f"      {pin_seguridad}\n\n"
        f"Ingrese este código en el portal para continuar.\n\n"
        f"Atentamente,\nConsejo Superior de Colegios de Abogados de Corrientes"
    )
    send_mail(
        subject="Código PIN de Seguridad - Observatorio de la Justicia (CSCAC)",
        message=cuerpo_mail,
        from_email=None,
        recipient_list=[abogado.correo_electronico],
        fail_silently=False,
    )


def registro_observatorio_oculto(request):
    """El padrón se carga exclusivamente desde las nóminas oficiales remitidas por los Colegios"""
    messages.info(request, "El padrón del Observatorio se conforma únicamente con las nóminas oficiales remitidas por cada Colegio.")
    return redirect('acceso_encuesta')

def acceso_encuesta(request):
    _registrar_visita_silenciosa(request, 'OBSERVATORIO')
    # Aseguramos que existan los 5 registros de estado de padrón en Neon
    for codigo, _ in AbogadoMatriculado.CIRCUNSCRIPCIONES:
        EstadoPadronCircunscripcion.objects.get_or_create(circunscripcion=codigo)

    if request.method == 'POST':
        matricula = ''.join(filter(str.isdigit, request.POST.get('matricula', '')))

        abogado = AbogadoMatriculado.objects.filter(matricula=matricula).first()
        if not abogado:
            messages.error(request, "Su matrícula no figura aún en el padrón habilitado. Verifique el estado de remisión de su Colegio abajo.")
            return redirect('acceso_encuesta')

        ahora = timezone.now()
        encuesta_activa = EncuestaSemestral.objects.filter(
            activa=True, fecha_apertura__lte=ahora, fecha_cierre__gte=ahora
        ).first()

        if encuesta_activa and ParticipacionSemestral.objects.filter(abogado=abogado, encuesta=encuesta_activa).exists():
            request.session['abogado_autenticado_id'] = abogado.id
            messages.info(request, f"Bienvenido/a nuevamente, Dr./Dra. {abogado.nombre_completo}. Su voto ya fue registrado; accediendo directamente a los resultados.")
            return redirect('resultados_encuesta', encuesta_id=encuesta_activa.id)

        try:
            _enviar_pin_abogado(abogado)
        except Exception:
            messages.error(request, "No se pudo enviar el PIN por correo en este momento (posible límite diario de envíos alcanzado). Por favor, intente nuevamente mañana.")
            return redirect('acceso_encuesta')

        partes = abogado.correo_electronico.split('@')
        correo_oculto = f"{partes[0][:3]}***@{partes[1]}"
        messages.info(request, f"Enviamos un PIN de seguridad a su correo registrado ({correo_oculto}).")
        return redirect('validar_observatorio', abogado_id=abogado.id)

    ultima_cerrada = EncuestaSemestral.objects.filter(fecha_cierre__lt=timezone.now()).first()
    estado_padrones = EstadoPadronCircunscripcion.objects.all()
    return render(request, 'web_institucional/observatorio_acceso.html', {
        'ultima_cerrada': ultima_cerrada,
        'estado_padrones': estado_padrones,
    })


def validar_observatorio(request, abogado_id):
    abogado = get_object_or_404(AbogadoMatriculado, id=abogado_id)
    if request.method == 'POST':
        codigo_ingresado = request.POST.get('codigo_pin', '').strip()
        if codigo_ingresado and codigo_ingresado == abogado.codigo_verificacion:
            abogado.esta_validado = True
            abogado.codigo_verificacion = None
            abogado.save()
            request.session['abogado_autenticado_id'] = abogado.id
            return redirect('votar_encuesta')
        else:
            messages.error(request, "El código ingresado es incorrecto. Verifique su correo e intente nuevamente.")
    return render(request, 'web_institucional/observatorio_validar.html', {'abogado': abogado})


def votar_encuesta(request):
    abogado_id = request.session.get('abogado_autenticado_id')
    if not abogado_id:
        messages.warning(request, "Valide su matrícula con su PIN antes de ingresar.")
        return redirect('acceso_encuesta')

    abogado = get_object_or_404(AbogadoMatriculado, id=abogado_id)
    ahora = timezone.now()
    encuesta = EncuestaSemestral.objects.filter(activa=True, fecha_apertura__lte=ahora, fecha_cierre__gte=ahora).first()

    if not encuesta:
        ultima_encuesta = EncuestaSemestral.objects.filter(fecha_cierre__lt=ahora).first()
        return render(request, 'web_institucional/observatorio_cerrada.html', {'abogado': abogado, 'ultima_encuesta': ultima_encuesta})

    if ParticipacionSemestral.objects.filter(abogado=abogado, encuesta=encuesta).exists():
        return redirect('resultados_encuesta', encuesta_id=encuesta.id)

    preguntas = encuesta.preguntas.prefetch_related('opciones').all()
    if request.method == 'POST':
        respuestas = []
        for p in preguntas:
            op_id = request.POST.get(f'pregunta_{p.id}')
            if not op_id:
                messages.error(request, "Por favor, responda todas las preguntas antes de votar.")
                return redirect('votar_encuesta')
            respuestas.append((p, get_object_or_404(OpcionRespuesta, id=op_id, pregunta=p)))

        for p, op in respuestas:
            VotoRespuesta.objects.create(encuesta=encuesta, pregunta=p, opcion=op, circunscripcion=abogado.circunscripcion)
        ParticipacionSemestral.objects.create(abogado=abogado, encuesta=encuesta)
        messages.success(request, "¡Su voto anónimo fue registrado! Aquí tiene los resultados.")
        return redirect('resultados_encuesta', encuesta_id=encuesta.id)

    return render(request, 'web_institucional/observatorio_votar.html', {'abogado': abogado, 'encuesta': encuesta, 'preguntas': preguntas})

def resultados_encuesta(request, encuesta_id):
    encuesta = get_object_or_404(EncuestaSemestral, id=encuesta_id)
    ahora = timezone.now()
    esta_abierta = encuesta.activa and (encuesta.fecha_apertura <= ahora <= encuesta.fecha_cierre)

    # Si la encuesta sigue abierta, exigimos que el abogado esté autenticado y ya haya votado
    if esta_abierta and not request.user.is_authenticated:
        abogado_id = request.session.get('abogado_autenticado_id')
        if not abogado_id:
            return redirect('acceso_encuesta')
        abogado = get_object_or_404(AbogadoMatriculado, id=abogado_id)
        if not ParticipacionSemestral.objects.filter(abogado=abogado, encuesta=encuesta).exists():
            return redirect('votar_encuesta')

    total_participantes = ParticipacionSemestral.objects.filter(encuesta=encuesta).count()
    datos_preguntas = []

    for pregunta in encuesta.preguntas.all():
        total_votos_pregunta = VotoRespuesta.objects.filter(encuesta=encuesta, pregunta=pregunta).count()
        opciones_data = []
        for opcion in pregunta.opciones.all():
            cantidad = VotoRespuesta.objects.filter(encuesta=encuesta, pregunta=pregunta, opcion=opcion).count()
            porcentaje = round((cantidad / total_votos_pregunta) * 100, 1) if total_votos_pregunta > 0 else 0
            opciones_data.append({
                'texto': opcion.texto_opcion,
                'cantidad': cantidad,
                'porcentaje': porcentaje
            })
        datos_preguntas.append({
            'pregunta': pregunta.texto_pregunta,
            'opciones': opciones_data,
            'total': total_votos_pregunta
        })

    por_circunscripcion = []
    cant_preguntas = encuesta.preguntas.count() or 1
    for codigo, nombre in AbogadoMatriculado.CIRCUNSCRIPCIONES:
        total_votos_reg = VotoRespuesta.objects.filter(encuesta=encuesta, circunscripcion=codigo).count()
        personas_circ = total_votos_reg // cant_preguntas
        porcentaje_circ = round((personas_circ / total_participantes) * 100, 1) if total_participantes > 0 else 0
        por_circunscripcion.append({
            'nombre': nombre,
            'cantidad': personas_circ,
            'porcentaje': porcentaje_circ
        })

    # Traemos todas las encuestas para armar el historial de los últimos 10 años
    todas_las_encuestas = EncuestaSemestral.objects.all()

    return render(request, 'web_institucional/observatorio_resultados.html', {
        'encuesta': encuesta,
        'datos_preguntas': datos_preguntas,
        'total_participantes': total_participantes,
        'por_circunscripcion': por_circunscripcion,
        'esta_abierta': esta_abierta,
        'todas_las_encuestas': todas_las_encuestas,
    })

@login_required(login_url='/admin/login/')
def monitoreo_autoridades(request):
    """
    Sala de seguimiento en vivo para Presidentes y Comisión (solo lectura)
    """
    encuesta = EncuestaSemestral.objects.first()
    if not encuesta:
        messages.info(request, "Aún no hay encuestas cargadas en el sistema.")
        return redirect('inicio')
    return resultados_encuesta(request, encuesta_id=encuesta.id)
