import os
from datetime import datetime

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from sistema_escolar_backend.models import Administradores, Alumnos, Maestros

# Usuarios de prueba para que el docente pueda revisar la aplicación en producción.
# Uso: python manage.py crear_usuarios_prueba
# La contraseña se toma de la variable PASSWORD_PRUEBA (o el valor por defecto).
USUARIOS = [
    {"email": "admin@prueba.com", "nombre": "Admin", "apellido": "Prueba", "rol": "administrador"},
    {"email": "maestro@prueba.com", "nombre": "Maestro", "apellido": "Prueba", "rol": "maestro"},
    {"email": "alumno@prueba.com", "nombre": "Alumno", "apellido": "Prueba", "rol": "alumno"},
]


class Command(BaseCommand):
    help = "Crea un usuario de prueba por rol (si no existe)"

    @transaction.atomic
    def handle(self, *args, **options):
        password = os.getenv("PASSWORD_PRUEBA", "Prueba2026!")

        for datos in USUARIOS:
            if User.objects.filter(username=datos["email"]).exists():
                self.stdout.write(f"Ya existe {datos['email']}")
                continue

            user = User.objects.create(
                username=datos["email"], email=datos["email"],
                first_name=datos["nombre"], last_name=datos["apellido"], is_active=True,
            )
            user.set_password(password)
            user.save()

            # El rol se guarda como grupo, igual que en el registro normal
            grupo, _ = Group.objects.get_or_create(name=datos["rol"])
            grupo.user_set.add(user)

            if datos["rol"] == "administrador":
                Administradores.objects.create(
                    user=user, clave_admin="ADM-001", telefono="2221234567",
                    rfc="PUAD900101AB1", edad=36, ocupacion="Coordinador",
                )
            elif datos["rol"] == "maestro":
                Maestros.objects.create(
                    user=user, id_trabajador="202600101",
                    fecha_nacimiento=timezone.make_aware(datetime(1985, 5, 20)),
                    telefono="2227654321", rfc="PUMA850520AB1", cubiculo="CCO4-101", edad=41,
                    area_investigacion="Desarrollo Web",
                    materias_array=["Aplicaciones Web", "Tecnologías Web", "Bases de datos"],
                )
            else:
                Alumnos.objects.create(
                    user=user, matricula="202600001", curp="PUAL050310HPLRRL09",
                    rfc="PUAL050310AB1", fecha_nacimiento=timezone.make_aware(datetime(2005, 3, 10)),
                    edad=21, telefono="2221112233", ocupacion="Estudiante",
                )
            self.stdout.write(self.style.SUCCESS(f"Creado {datos['email']} ({datos['rol']})"))
