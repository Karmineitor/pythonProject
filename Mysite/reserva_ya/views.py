import json
import re
from datetime import date, datetime, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from django.utils.text import slugify
from .models import Negocio, Servicio, Empleado, Reservacion
from .google_places import search_places, get_place_details, nearby_places, nearby_places_prominentes


def index(request):
    negocios_recientes = []
    if request.user.is_authenticated:
        ids_vistos = []
        for r in Reservacion.objects.filter(usuario=request.user).order_by('-created_at').select_related('negocio'):
            if r.negocio_id not in ids_vistos:
                ids_vistos.append(r.negocio_id)
                negocios_recientes.append(r.negocio)
            if len(negocios_recientes) == 2:
                break
    return render(request, 'reserva_ya/index.html', {'negocios_recientes': negocios_recientes})


@login_required
def alta_negocio(request):
    if request.method == 'POST':
        accion = request.POST.get('accion')

        if accion == 'buscar':
            query = request.POST.get('query', '').strip()
            if not query:
                return JsonResponse({'error': 'Query vacío'}, status=400)
            from django.conf import settings as dj_settings
            if not getattr(dj_settings, 'GOOGLE_PLACES_API_KEY', ''):
                return JsonResponse({'error': 'GOOGLE_PLACES_API_KEY no está configurada en el servidor'}, status=500)
            resultados = search_places(query)
            return JsonResponse({'resultados': resultados})

        if accion == 'cercanos':
            try:
                lat = float(request.POST.get('lat', ''))
                lng = float(request.POST.get('lng', ''))
            except (ValueError, TypeError):
                return JsonResponse({'error': 'Coordenadas inválidas'}, status=400)
            from django.conf import settings as dj_settings
            if not getattr(dj_settings, 'GOOGLE_PLACES_API_KEY', ''):
                return JsonResponse({'error': 'GOOGLE_PLACES_API_KEY no está configurada en el servidor'}, status=500)
            return JsonResponse({'resultados': nearby_places(lat, lng)})

        if accion == 'seleccionar':
            place_id = request.POST.get('place_id', '')
            if not place_id:
                return JsonResponse({'error': 'place_id requerido'}, status=400)
            detalles = get_place_details(place_id)
            return JsonResponse(detalles)

        if accion == 'guardar':
            nombre = request.POST.get('nombre', '').strip()
            if not nombre:
                messages.error(request, 'El nombre del negocio es requerido.')
                return redirect('reserva_ya:alta_negocio')

            slug_base = slugify(nombre)
            slug = slug_base
            counter = 1
            while Negocio.objects.filter(slug=slug).exists():
                slug = f"{slug_base}-{counter}"
                counter += 1

            horario_raw = request.POST.get('horario', '{}')
            try:
                horario = json.loads(horario_raw)
            except json.JSONDecodeError:
                horario = {}

            servicios_nombres = request.POST.getlist('servicio_nombre[]')
            servicios_duraciones = request.POST.getlist('servicio_duracion[]')
            servicios_precios = request.POST.getlist('servicio_precio[]')
            empleados_nombres = request.POST.getlist('empleado_nombre[]')

            with transaction.atomic():
                negocio = Negocio.objects.create(
                    usuario=request.user,
                    nombre=nombre,
                    slug=slug,
                    google_place_id=request.POST.get('google_place_id', ''),
                    direccion=request.POST.get('direccion', ''),
                    telefono=request.POST.get('telefono', ''),
                    horario=horario,
                )
                for n, d, p in zip(servicios_nombres, servicios_duraciones, servicios_precios or ['']*len(servicios_nombres)):
                    n = n.strip()
                    if n and d:
                        try:
                            precio = float(p) if p else None
                            Servicio.objects.create(negocio=negocio, nombre=n, duracion_minutos=int(d), precio=precio)
                        except (ValueError, TypeError):
                            pass
                for nombre_emp in empleados_nombres:
                    nombre_emp = nombre_emp.strip()
                    if nombre_emp:
                        Empleado.objects.create(negocio=negocio, nombre=nombre_emp)

            messages.success(request, f'Negocio "{nombre}" registrado correctamente.')
            return redirect('reserva_ya:detalle_negocio', slug=slug)

    return render(request, 'reserva_ya/alta_negocio.html')


def buscar_negocio(request):
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    if lat and lng:
        try:
            lat, lng = float(lat), float(lng)
        except (ValueError, TypeError):
            return JsonResponse({'error': 'Coordenadas inválidas'}, status=400)
        lugares = nearby_places_prominentes(lat, lng)
        registrados = {
            n['google_place_id']: n
            for n in Negocio.objects.filter(
                activo=True, google_place_id__in=[p['place_id'] for p in lugares]
            ).values('nombre', 'slug', 'direccion', 'google_place_id')
        }
        resultados = []
        for p in lugares:
            n = registrados.get(p['place_id'])
            if n:
                resultados.append({
                    'nombre': n['nombre'],
                    'slug': n['slug'],
                    'direccion': n['direccion'] or p['direccion'],
                    'distancia_m': p['distancia_m'],
                    'en_sistema': True,
                })
            else:
                resultados.append({**p, 'en_sistema': False})
        return JsonResponse({'resultados': resultados})

    query = request.GET.get('q', '').strip()
    if not query:
        return JsonResponse({'resultados': []})

    query_normalizado = re.sub(r"[^a-z0-9]", "", query.lower())
    todos = list(Negocio.objects.filter(activo=True).values('nombre', 'slug', 'direccion'))
    en_sistema = [n for n in todos if query_normalizado in re.sub(r"[^a-z0-9]", "", n['nombre'].lower())]
    for r in en_sistema:
        r['en_sistema'] = True

    def normalizar(s):
        return re.sub(r"[^a-z0-9]", "", s.lower())
    nombres_sistema = [normalizar(n['nombre']) for n in en_sistema]
    google = [r for r in search_places(query) if normalizar(r['nombre']) not in nombres_sistema]
    for r in google:
        r['en_sistema'] = False

    return JsonResponse({'resultados': en_sistema + google})


def detalle_negocio(request, slug):
    negocio = get_object_or_404(Negocio, slug=slug, activo=True)
    servicios = negocio.servicios.all()
    empleados = negocio.empleados.filter(activo=True)

    dias_habiles = []
    hoy = date.today()
    for i in range(1, 31):
        dia = hoy + timedelta(days=i)
        if str(dia.isoweekday()) in negocio.horario:
            dias_habiles.append(dia.isoformat())

    return render(request, 'reserva_ya/detalle_negocio.html', {
        'negocio': negocio,
        'servicios': servicios,
        'empleados': empleados,
        'dias_habiles': json.dumps(dias_habiles),
    })


def obtener_horarios(request, slug):
    negocio = get_object_or_404(Negocio, slug=slug, activo=True)
    fecha_str = request.GET.get('fecha')
    servicio_id = request.GET.get('servicio_id')

    if not fecha_str or not servicio_id:
        return JsonResponse({'horarios': []})

    try:
        fecha = date.fromisoformat(fecha_str)
        servicio = get_object_or_404(Servicio, pk=servicio_id, negocio=negocio)
    except (ValueError, Exception):
        return JsonResponse({'horarios': []})

    dia_semana = str(fecha.isoweekday())
    horario_dia = negocio.horario.get(dia_semana)
    if not horario_dia:
        return JsonResponse({'horarios': []})

    apertura = datetime.strptime(horario_dia['apertura'], '%H:%M')
    cierre = datetime.strptime(horario_dia['cierre'], '%H:%M')
    duracion = timedelta(minutes=servicio.duracion_minutos)

    reservas = Reservacion.objects.filter(
        negocio=negocio, fecha=fecha
    ).exclude(status='cancelada').values_list('hora_inicio', 'hora_fin')

    slots = []
    slot = apertura
    while slot + duracion <= cierre:
        slot_fin = slot + duracion
        solapado = any(
            not (slot_fin.time() <= r[0] or slot.time() >= r[1])
            for r in reservas
        )
        if not solapado:
            slots.append(slot.strftime('%H:%M'))
        slot += duracion

    return JsonResponse({'horarios': slots})


def crear_reservacion(request, slug):
    if request.method != 'POST':
        return redirect('reserva_ya:detalle_negocio', slug=slug)

    negocio = get_object_or_404(Negocio, slug=slug, activo=True)

    try:
        fecha = date.fromisoformat(request.POST.get('fecha', ''))
        hora_inicio = datetime.strptime(request.POST.get('hora_inicio', ''), '%H:%M').time()
        servicio = get_object_or_404(Servicio, pk=request.POST.get('servicio_id'), negocio=negocio)
    except (ValueError, Exception):
        messages.error(request, 'Datos de reservación inválidos.')
        return redirect('reserva_ya:detalle_negocio', slug=slug)

    hora_fin_dt = datetime.combine(fecha, hora_inicio) + timedelta(minutes=servicio.duracion_minutos)
    hora_fin = hora_fin_dt.time()

    solapado = Reservacion.objects.filter(
        negocio=negocio, fecha=fecha
    ).exclude(status='cancelada').filter(
        hora_inicio__lt=hora_fin, hora_fin__gt=hora_inicio
    ).exists()

    if solapado:
        messages.error(request, 'Ese horario ya no está disponible. Por favor elige otro.')
        return redirect('reserva_ya:detalle_negocio', slug=slug)

    empleado_id = request.POST.get('empleado_id')
    empleado = None
    if empleado_id:
        try:
            empleado = Empleado.objects.get(pk=empleado_id, negocio=negocio, activo=True)
        except Empleado.DoesNotExist:
            pass

    nombre_cliente = request.POST.get('nombre_cliente', '').strip()
    celular = request.POST.get('celular', '').strip()

    if request.user.is_authenticated:
        usuario = request.user
        if not nombre_cliente:
            nombre_cliente = request.user.get_full_name() or request.user.email
    else:
        usuario = None
        if not celular:
            messages.error(request, 'Por favor ingresa tu número de celular.')
            return redirect('reserva_ya:detalle_negocio', slug=slug)

    reservacion = Reservacion.objects.create(
        negocio=negocio,
        servicio=servicio,
        empleado=empleado,
        fecha=fecha,
        hora_inicio=hora_inicio,
        hora_fin=hora_fin,
        usuario=usuario,
        celular=celular,
        nombre_cliente=nombre_cliente,
    )
    return redirect('reserva_ya:confirmacion', slug=slug, pk=reservacion.pk)


@login_required
def editar_negocio(request, slug):
    negocio = get_object_or_404(Negocio, slug=slug)
    if negocio.usuario != request.user:
        messages.error(request, 'No tienes permiso para editar este negocio.')
        return redirect('reserva_ya:detalle_negocio', slug=slug)

    if request.method == 'POST':
        accion = request.POST.get('accion')

        if accion == 'guardar':
            horario_raw = request.POST.get('horario', '{}')
            try:
                horario = json.loads(horario_raw)
            except json.JSONDecodeError:
                horario = {}

            negocio.nombre = request.POST.get('nombre', negocio.nombre).strip()
            negocio.direccion = request.POST.get('direccion', negocio.direccion)
            negocio.telefono = request.POST.get('telefono', negocio.telefono)
            negocio.horario = horario

            servicios_ids = request.POST.getlist('servicio_id[]')
            servicios_nombres = request.POST.getlist('servicio_nombre[]')
            servicios_duraciones = request.POST.getlist('servicio_duracion[]')
            servicios_precios = request.POST.getlist('servicio_precio[]')
            empleados_ids = request.POST.getlist('empleado_id[]')
            empleados_nombres = request.POST.getlist('empleado_nombre[]')

            with transaction.atomic():
                negocio.save()

                ids_conservados = []
                precios_iter = servicios_precios if servicios_precios else [''] * len(servicios_nombres)
                for sid, n, d, p in zip(servicios_ids, servicios_nombres, servicios_duraciones, precios_iter):
                    n = n.strip()
                    if not n or not d:
                        continue
                    try:
                        dur = int(d)
                        precio = float(p) if p else None
                    except (ValueError, TypeError):
                        continue
                    if sid:
                        Servicio.objects.filter(pk=sid, negocio=negocio).update(nombre=n, duracion_minutos=dur, precio=precio)
                        ids_conservados.append(int(sid))
                    else:
                        s = Servicio.objects.create(negocio=negocio, nombre=n, duracion_minutos=dur, precio=precio)
                        ids_conservados.append(s.pk)
                negocio.servicios.exclude(pk__in=ids_conservados).delete()

                emp_ids_conservados = []
                for eid, nombre_emp in zip(empleados_ids, empleados_nombres):
                    nombre_emp = nombre_emp.strip()
                    if not nombre_emp:
                        continue
                    if eid:
                        Empleado.objects.filter(pk=eid, negocio=negocio).update(nombre=nombre_emp)
                        emp_ids_conservados.append(int(eid))
                    else:
                        e = Empleado.objects.create(negocio=negocio, nombre=nombre_emp)
                        emp_ids_conservados.append(e.pk)
                negocio.empleados.exclude(pk__in=emp_ids_conservados).update(activo=False)

            messages.success(request, 'Negocio actualizado correctamente.')
            return redirect('reserva_ya:detalle_negocio', slug=negocio.slug)

    servicios = list(negocio.servicios.values('pk', 'nombre', 'duracion_minutos', 'precio'))
    empleados = list(negocio.empleados.filter(activo=True).values('pk', 'nombre'))
    return render(request, 'reserva_ya/editar_negocio.html', {
        'negocio': negocio,
        'servicios_json': json.dumps(servicios),
        'empleados_json': json.dumps(empleados),
        'horario_json': json.dumps(negocio.horario),
    })


def confirmacion_reservacion(request, slug, pk):
    negocio = get_object_or_404(Negocio, slug=slug)
    reservacion = get_object_or_404(Reservacion, pk=pk, negocio=negocio)
    return render(request, 'reserva_ya/confirmacion.html', {
        'negocio': negocio,
        'reservacion': reservacion,
    })
