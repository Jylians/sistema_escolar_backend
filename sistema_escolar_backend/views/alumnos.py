from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.authtoken.models import Token
from django.db.models import Q
from django.db import transaction
from django.contrib.auth.models import Group, User
from rest_framework import permissions, generics, status
from rest_framework.response import Response
from sistema_escolar_backend.serializers import UserSerializer, AlumnoSerializer
from sistema_escolar_backend.models import Alumnos
from sistema_escolar_backend.views.comun import (
    CAMPOS_USUARIO, respuesta_faltantes, a_fecha, mayusculas
)

ROL = "alumno"


class AlumnosAll(generics.CreateAPIView):
    # Obtener todos los alumnos activos
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        alumnos = Alumnos.objects.filter(user__is_active=True).order_by("id")
        lista = AlumnoSerializer(alumnos, many=True).data
        return Response(lista, status=status.HTTP_200_OK)


class AlumnosView(generics.CreateAPIView):
    # Permisos por método: POST es público para registro; GET/PUT/DELETE requieren token
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return []

    # Registrar nuevo usuario alumno
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        user_serializer = UserSerializer(data=request.data)
        if user_serializer.is_valid():
            error = respuesta_faltantes(request.data, CAMPOS_USUARIO)
            if error:
                return error

            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']

            try:
                fecha_nacimiento = a_fecha(request.data.get("fecha_nacimiento"))
            except ValueError as e:
                return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

            if User.objects.filter(Q(email=email) | Q(username=email)).exists():
                return Response(
                    {"message": "El usuario " + email + " ya está registrado"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            user = User.objects.create(
                username=email,
                email=email,
                first_name=first_name,
                last_name=last_name,
                is_active=True
            )
            user.set_password(password)
            user.save()

            # El rol lo define el servidor
            group, _ = Group.objects.get_or_create(name=ROL)
            group.user_set.add(user)

            alumno = Alumnos.objects.create(
                user=user,
                matricula=request.data.get("matricula"),
                curp=mayusculas(request.data.get("curp")),
                rfc=mayusculas(request.data.get("rfc")),
                fecha_nacimiento=fecha_nacimiento,
                edad=request.data.get("edad"),
                telefono=request.data.get("telefono"),
                ocupacion=request.data.get("ocupacion")
            )
            return Response(
                {"Alumno creado con ID= ": alumno.id},
                status=status.HTTP_201_CREATED
            )

        return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    # Obtener un alumno por su id: GET /alumnos/?id=1
    def get(self, request, *args, **kwargs):
        alumno = get_object_or_404(Alumnos, id=request.GET.get("id"))
        return Response(AlumnoSerializer(alumno, many=False).data, status=status.HTTP_200_OK)

    # Editar un alumno: PUT /alumnos/ (el "id" va en el body)
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        alumno = get_object_or_404(Alumnos, id=request.data.get("id"))
        try:
            if "fecha_nacimiento" in request.data:
                alumno.fecha_nacimiento = a_fecha(request.data.get("fecha_nacimiento"))
        except ValueError as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        alumno.matricula = request.data.get("matricula", alumno.matricula)
        alumno.curp = mayusculas(request.data.get("curp", alumno.curp))
        alumno.rfc = mayusculas(request.data.get("rfc", alumno.rfc))
        alumno.edad = request.data.get("edad", alumno.edad)
        alumno.telefono = request.data.get("telefono", alumno.telefono)
        alumno.ocupacion = request.data.get("ocupacion", alumno.ocupacion)
        alumno.update = timezone.now()
        alumno.save()

        user = alumno.user
        user.first_name = request.data.get("first_name", user.first_name)
        user.last_name = request.data.get("last_name", user.last_name)
        user.save()
        return Response({"message": "Alumno actualizado correctamente",
                         "alumno": AlumnoSerializer(alumno, many=False).data},
                        status=status.HTTP_200_OK)

    # Eliminar un alumno: DELETE /alumnos/?id=1
    # Se borra la cuenta (auth_user) y por CASCADE también su registro de alumno
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        alumno = get_object_or_404(Alumnos, id=request.GET.get("id"))
        alumno.user.delete()
        return Response({"message": "Alumno eliminado correctamente"}, status=status.HTTP_200_OK)


# Alias para mantener compatibilidad con mis rutas previas en urls.py
AlumnoCreateView = AlumnosView