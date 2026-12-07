from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.authtoken.models import Token
from django.db.models import Q
from django.db import transaction
from django.contrib.auth.models import Group, User
from rest_framework import permissions, generics, status
from rest_framework.response import Response
from sistema_escolar_backend.serializers import UserSerializer, MaestroSerializer
from sistema_escolar_backend.models import Maestros
from sistema_escolar_backend.views.comun import (
    CAMPOS_USUARIO, respuesta_faltantes, a_fecha, mayusculas
)

ROL = "maestro"


class MaestrosAll(generics.CreateAPIView):
    # Obtener todos los maestros activos
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        maestros = Maestros.objects.filter(user__is_active=True).order_by("id")
        lista = MaestroSerializer(maestros, many=True).data
        return Response(lista, status=status.HTTP_200_OK)


class MaestrosView(generics.CreateAPIView):
    # Permisos por método: POST es público para registro; GET/PUT/DELETE requieren token
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return []

    # Registrar nuevo usuario maestro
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

            materias = request.data.get("materias_array", [])
            if not isinstance(materias, list):
                return Response(
                    {"message": "materias_array debe ser una lista"},
                    status=status.HTTP_400_BAD_REQUEST
                )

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

            maestro = Maestros.objects.create(
                user=user,
                id_trabajador=request.data.get("id_trabajador"),
                fecha_nacimiento=fecha_nacimiento,
                telefono=request.data.get("telefono"),
                rfc=mayusculas(request.data.get("rfc")),
                cubiculo=request.data.get("cubiculo"),
                edad=request.data.get("edad"),
                area_investigacion=request.data.get("area_investigacion"),
                materias_array=materias
            )
            return Response(
                {"Maestro creado con ID= ": maestro.id},
                status=status.HTTP_201_CREATED
            )

        return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    # Obtener un maestro por su id: GET /maestros/?id=1
    def get(self, request, *args, **kwargs):
        maestro = get_object_or_404(Maestros, id=request.GET.get("id"))
        return Response(MaestroSerializer(maestro, many=False).data, status=status.HTTP_200_OK)

    # Editar un maestro: PUT /maestros/ (el "id" va en el body)
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        maestro = get_object_or_404(Maestros, id=request.data.get("id"))

        materias = request.data.get("materias_array", maestro.materias_array)
        if not isinstance(materias, list):
            return Response({"message": "materias_array debe ser una lista"},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            if "fecha_nacimiento" in request.data:
                maestro.fecha_nacimiento = a_fecha(request.data.get("fecha_nacimiento"))
        except ValueError as e:
            return Response({"message": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        maestro.id_trabajador = request.data.get("id_trabajador", maestro.id_trabajador)
        maestro.telefono = request.data.get("telefono", maestro.telefono)
        maestro.rfc = mayusculas(request.data.get("rfc", maestro.rfc))
        maestro.cubiculo = request.data.get("cubiculo", maestro.cubiculo)
        maestro.edad = request.data.get("edad", maestro.edad)
        maestro.area_investigacion = request.data.get("area_investigacion", maestro.area_investigacion)
        maestro.materias_array = materias
        maestro.update = timezone.now()
        maestro.save()

        user = maestro.user
        user.first_name = request.data.get("first_name", user.first_name)
        user.last_name = request.data.get("last_name", user.last_name)
        user.save()
        return Response({"message": "Maestro actualizado correctamente",
                         "maestro": MaestroSerializer(maestro, many=False).data},
                        status=status.HTTP_200_OK)

    # Eliminar un maestro: DELETE /maestros/?id=1
    # Se borra la cuenta (auth_user) y por CASCADE también su registro de maestro
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        maestro = get_object_or_404(Maestros, id=request.GET.get("id"))
        maestro.user.delete()
        return Response({"message": "Maestro eliminado correctamente"}, status=status.HTTP_200_OK)


# Alias para mantener compatibilidad con tus rutas previas en urls.py
MaestroCreateView = MaestrosView