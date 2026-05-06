from django.contrib import admin
from .models import Tipo, Bloque, Recurso, Turno, Turno_Personal, Turno_Recurso

admin.site.register(Tipo)
admin.site.register(Bloque)
admin.site.register(Recurso)
admin.site.register(Turno)
admin.site.register(Turno_Personal)
admin.site.register(Turno_Recurso)