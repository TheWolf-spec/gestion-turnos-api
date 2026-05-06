from django.db import models

# manager para filtrar registros y ocultar los inactivos
class ActivoManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(estado='Activo')
    
class Tipo(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    estado = models.CharField(max_length=20, default='Activo')
    nombre = models.CharField(max_length=100)
    requiere_seguro = models.BooleanField(default=False)
    
    objects = models.Manager()
    activos = ActivoManager()

    def delete(self, *args, **kwargs):
        self.estado = 'Inactivo'
        self.save()

    def __str__(self):
        return self.nombre

class Bloque(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    estado = models.CharField(max_length=20, default='Activo')
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    
    objects = models.Manager()
    activos = ActivoManager()

    def delete(self, *args, **kwargs):
        self.estado = 'Inactivo'
        self.save()

    def __str__(self):
        return f"{self.hora_inicio} a {self.hora_fin}"

class Recurso(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    estado = models.CharField(max_length=20, default='Activo')
    nombre = models.CharField(max_length=100)
    
    objects = models.Manager()
    activos = ActivoManager()

    def delete(self, *args, **kwargs):
        self.estado = 'Inactivo'
        self.save()

    def __str__(self):
        return self.nombre

# creamos el modelo personal que faltaba para que no de error
class Personal(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    estado = models.CharField(max_length=20, default='Activo')
    nombre = models.CharField(max_length=100)
    
    objects = models.Manager()
    activos = ActivoManager()

    def delete(self, *args, **kwargs):
        self.estado = 'Inactivo'
        self.save()

    def __str__(self):
        return self.nombre

# Modificacion en models.py para autogenerar el codigo del turno

class Turno(models.Model):
    # Cambiamos un poco este campo para permitir que llegue vacio temporalmente
    codigo = models.CharField(max_length=50, blank=True)
    
    estado = models.CharField(max_length=20, default='Activo')
    fecha = models.DateField()
    codigo_paciente = models.CharField(max_length=50, null=True, blank=True)
    tipo = models.ForeignKey(Tipo, on_delete=models.CASCADE)
    bloque = models.ForeignKey(Bloque, on_delete=models.CASCADE, null=False)
    
    objects = models.Manager()
    activos = ActivoManager()

    # Logica para autogenerar el codigo antes de guardar
    def save(self, *args, **kwargs):
        # si es un registro nuevo y no tiene codigo asignado
        if not self.codigo and not self.pk:
            # obtenemos el id maximo actual para secuenciar
            ultimo_turno = Turno.objects.all().order_by('id').last()
            if not ultimo_turno:
                nuevo_numero = 1
            else:
                nuevo_numero = ultimo_turno.id + 1
            
            # zfill rellena con ceros a la izquierda, ej T-00001
            # esto garantiza un formato uniforme y previene duplicados
            self.codigo = 'T-' + str(nuevo_numero).zfill(5)
            
        super(Turno, self).save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        self.estado = 'Inactivo'
        self.save()

class Turno_Personal(models.Model):
    codigo = models.CharField(max_length=50, unique=True)
    estado = models.CharField(max_length=20, default='Activo')
    turno = models.ForeignKey(Turno, on_delete=models.CASCADE)
    personal = models.ForeignKey(Personal, on_delete=models.CASCADE)
    
    objects = models.Manager()
    activos = ActivoManager()

    def delete(self, *args, **kwargs):
        self.estado = 'Inactivo'
        self.save()

class Turno_Recurso(models.Model):
    codigo = models.CharField(max_length=50, unique=True)
    estado = models.CharField(max_length=20, default='Activo')
    turno = models.ForeignKey(Turno, on_delete=models.CASCADE)
    recurso = models.ForeignKey(Recurso, on_delete=models.CASCADE)
    
    objects = models.Manager()
    activos = ActivoManager()

    def delete(self, *args, **kwargs):
        self.estado = 'Inactivo'
        self.save()