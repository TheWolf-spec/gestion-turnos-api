import requests
from rest_framework.decorators import api_view, action 
from rest_framework.response import Response
from rest_framework import viewsets
from django.db.models import Count, Sum 
from datetime import date

from .models import Tipo, Bloque, Recurso, Turno, Turno_Personal, Turno_Recurso
from .serializers import TipoSerializer, BloqueSerializer, RecursoSerializer, TurnoSerializer, TurnoPersonalSerializer, TurnoRecursoSerializer

class TipoViewSet(viewsets.ModelViewSet):
    queryset = Tipo.activos.all()
    serializer_class = TipoSerializer
    lookup_field = 'codigo'
    def perform_destroy(self, instance):
        instance.delete()

class BloqueViewSet(viewsets.ModelViewSet):
    queryset = Bloque.activos.all()
    serializer_class = BloqueSerializer
    lookup_field = 'codigo'
    def perform_destroy(self, instance):
        instance.delete()

class RecursoViewSet(viewsets.ModelViewSet):
    queryset = Recurso.activos.all()
    serializer_class = RecursoSerializer
    lookup_field = 'codigo'
    def perform_destroy(self, instance):
        instance.delete()

    @action(detail=False, methods=['get'])
    def recursos_sin_uso(self, request):
        data = Recurso.activos.filter(turno_recurso__isnull=True).values('codigo', 'nombre')
        return Response(data)

class TurnoViewSet(viewsets.ModelViewSet):
    queryset = Turno.activos.all()
    serializer_class = TurnoSerializer
    lookup_field = 'codigo'
    
    def perform_destroy(self, instance):
        instance.delete()

    @action(detail=False, methods=['get'])
    def reporte_basico(self, request):
        data = Turno.activos.select_related('tipo').values('codigo', 'fecha', 'tipo__nombre')
        return Response(data)
    
    @action(detail=False, methods=['get'])
    def listado_con_join(self, request):
        data = Turno.activos.select_related('tipo', 'bloque').values('codigo', 'fecha', 'tipo__nombre', 'bloque__hora_inicio')
        return Response(data)

    @action(detail=False, methods=['get'])
    def demanda_por_tipo(self, request):
        data = Turno.activos.values('tipo__nombre').annotate(total_turnos=Count('id'))
        return Response(data)

    @action(detail=False, methods=['get'])
    def suma_ids_por_fecha(self, request):
        data = Turno.activos.values('fecha').annotate(suma_total=Sum('id'))
        return Response(data)

    @action(detail=False, methods=['get'])
    def buscar_por_codigo(self, request):
        codigo_buscado = request.query_params.get('codigo', 'T-001')
        data = Turno.activos.filter(codigo=codigo_buscado).values('codigo', 'fecha', 'codigo_paciente')
        return Response(data)

    @action(detail=False, methods=['get'])
    def ocupacion_por_bloque(self, request):
        data = Turno.activos.values('bloque__hora_inicio', 'bloque__hora_fin').annotate(total=Count('id')).order_by('-total')
        return Response(data)

    @action(detail=False, methods=['get'])
    def demanda_tipo_turno(self, request):
        data = Turno.activos.values('tipo__nombre').annotate(total=Count('id')).order_by('-total')
        return Response(data)

    @action(detail=False, methods=['get'])
    def frecuencia_pacientes(self, request):
        data = Turno.activos.values('codigo_paciente').annotate(visitas=Count('id')).order_by('-visitas')
        return Response(data)

    @action(detail=False, methods=['get'])
    def turnos_por_seguro(self, request):
        data = Turno.activos.values('tipo__requiere_seguro').annotate(total=Count('id'))
        return Response(data)

    @action(detail=False, methods=['get'])
    def resumen_estados(self, request):
        data = Turno.objects.values('estado').annotate(cantidad=Count('id'))
        return Response(data)

    @action(detail=False, methods=['get'])
    def detectar_conflictos(self, request):
        data = Turno.activos.values('fecha', 'bloque__hora_inicio').annotate(solapamientos=Count('id')).filter(solapamientos__gt=1)
        return Response(data)

    @action(detail=False, methods=['get'])
    def pacientes_en_espera(self, request):
        fecha_consulta = request.query_params.get('fecha', date.today())
        turnos = Turno.activos.filter(fecha=fecha_consulta, estado='Pendiente')
        serializer = self.get_serializer(turnos, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def agenda_del_dia(self, request):
        fecha_consulta = request.query_params.get('fecha', date.today())
        turnos = Turno.activos.filter(fecha=fecha_consulta)
        serializer = self.get_serializer(turnos, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def verificar_cita(self, request):
        codigo_cita = request.query_params.get('codigo', None)
        if not codigo_cita:
            return Response({'error': 'Falta el parametro de codigo'}, status=400)
        turno = Turno.activos.filter(codigo=codigo_cita).first()
        if turno:
            serializer = self.get_serializer(turno)
            return Response(serializer.data)
        else:
            return Response({'error': 'Cita no encontrada'}, status=404)

class TurnoPersonalViewSet(viewsets.ModelViewSet):
    queryset = Turno_Personal.activos.all()
    serializer_class = TurnoPersonalSerializer
    lookup_field = 'codigo'

    def perform_destroy(self, instance):
        instance.delete()

    @action(detail=False, methods=['get'])
    def reporte_compuesto(self, request):
        data = Turno_Personal.activos.select_related('turno', 'personal').values(
            'codigo',
            'turno__codigo',
            'turno__fecha',
            'personal__nombre'
        )
        return Response(data)

class TurnoRecursoViewSet(viewsets.ModelViewSet):
    queryset = Turno_Recurso.activos.all()
    serializer_class = TurnoRecursoSerializer
    lookup_field = 'codigo'
    def perform_destroy(self, instance):
        instance.delete()
    
    @action(detail=False, methods=['get'])
    def recursos_mas_utilizados(self, request):
        data = Turno_Recurso.activos.values('recurso__nombre').annotate(total_usos=Count('id')).order_by('-total_usos')
        return Response(data)

    @action(detail=False, methods=['get'])
    def demanda_equipos(self, request):
        data = Turno_Recurso.activos.values('recurso__codigo', 'recurso__nombre').annotate(demanda=Count('id')).order_by('-demanda')
        return Response(data)

    @action(detail=False, methods=['get'])
    def historial_recursos_fecha(self, request):
        data = Turno_Recurso.activos.values('turno__fecha').annotate(recursos_usados=Count('recurso_id')).order_by('turno__fecha')
        return Response(data)
