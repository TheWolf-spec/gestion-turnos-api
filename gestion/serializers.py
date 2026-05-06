import requests
from rest_framework import serializers
from .models import Tipo, Bloque, Recurso, Turno, Turno_Personal, Turno_Recurso, Personal

class TipoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tipo
        exclude = ['id', 'estado']

class BloqueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bloque
        exclude = ['id', 'estado']

class RecursoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recurso
        exclude = ['id', 'estado']

class PersonalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Personal
        exclude = ['id', 'estado']

class TurnoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Turno
        exclude = ['id', 'estado']

    # funcion magica de django para validar un campo especifico antes de guardar
    def validate_codigo_paciente(self, value):
        if not value:
            return value
            
        # inyectamos el codigo que estan intentando registrar en la url de abigail
        url_abigail = f"https://gestionpacientes.onrender.com/api/pacientes/?codigo_paciente={value}&format=json"   
        
        try:
            # hacemos un get automatico al backend de tu compañera
            respuesta = requests.get(url_abigail, verify=False, timeout=5)
            
            if respuesta.status_code == 200:
                datos = respuesta.json()
                # si nos devuelve una lista vacia significa que el codigo no existe en su .NET
                if isinstance(datos, list) and len(datos) == 0:
                    raise serializers.ValidationError("rechazado el paciente no existe en el modulo de admision(osea en el django de abigail)")
            else:
                # si su servidor devuelve 404
                raise serializers.ValidationError("rechazado paciente no encontrado")
                
        except requests.exceptions.RequestException:
            # si el servidor de abigail esta apagado o la vpn falla
            raise serializers.ValidationError("error critico no hay conexion con el microservicio de pacientes")
            
        return value

class TurnoPersonalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Turno_Personal
        exclude = ['id', 'estado']

class TurnoRecursoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Turno_Recurso
        exclude = ['id', 'estado']