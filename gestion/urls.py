from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TipoViewSet, BloqueViewSet, RecursoViewSet, TurnoViewSet, TurnoPersonalViewSet, TurnoRecursoViewSet

router = DefaultRouter()
router.register(r'tipos', TipoViewSet)
router.register(r'bloques', BloqueViewSet)
router.register(r'recursos', RecursoViewSet)
router.register(r'turnos', TurnoViewSet)
router.register(r'turno-personal', TurnoPersonalViewSet)
router.register(r'turno-recurso', TurnoRecursoViewSet)

urlpatterns = [
    
    path('', include(router.urls)),
]