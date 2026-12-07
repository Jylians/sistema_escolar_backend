# Sistema Escolar — Backend

API REST del proyecto final de **Desarrollo de Aplicaciones Web** (BUAP, FCC, Otoño 2026), hecha con **Django** y **Django REST Framework**.

## Enlaces

| | |
|---|---|
| API en producción | https://sistema-escolar-backend-jylian.onrender.com |
| Aplicación (frontend) | https://sistema-escolar-frontend-jylian.vercel.app |
| Repositorio del frontend | https://github.com/Jylians/sistema-escolar-frontend |

> Plan gratuito de Render: tras un rato sin uso, la primera petición puede tardar cerca de un minuto.

## Credenciales de prueba

| Rol | Correo | Contraseña |
|---|---|---|
| Administrador | admin@prueba.com | Prueba2026! |
| Maestro | maestro@prueba.com | Prueba2026! |
| Alumno | alumno@prueba.com | Prueba2026! |

## Endpoints

Las rutas protegidas requieren el header `Authorization: Bearer <token>` (el token se obtiene en `/login/`).

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/login/` | Inicia sesión (`username`, `password`) y devuelve token y rol |
| GET | `/logout/` | Cierra la sesión (borra el token) |
| POST / GET / PUT / DELETE | `/admin/` | Crear, consultar (`?id=`), editar y eliminar administradores |
| GET | `/lista-admins/` | Lista de administradores |
| POST / GET / PUT / DELETE | `/maestros/` | CRUD de maestros |
| GET | `/lista-maestros/` | Lista de maestros |
| POST / GET / PUT / DELETE | `/alumnos/` | CRUD de alumnos |
| GET | `/lista-alumnos/` | Lista de alumnos |
| GET | `/estadisticas/` | Datos agregados para las gráficas (solo administrador y maestro) |
| — | `/panel/` | Panel de administración de Django |

## Ejecutar en local

Requisitos: Python 3.12 y MySQL. Configurar la conexión en `my.cnf`.

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py crear_usuarios_prueba   # opcional: un usuario por rol
python manage.py runserver
```

## Despliegue (Render + Neon)

- Base de datos PostgreSQL en **Neon**; el backend en **Render** (Web Service gratuito).
- Build command: `bash build.sh` (instala dependencias, `collectstatic`, `migrate` y crea los usuarios de prueba).
- Start command: `gunicorn sistema_escolar_backend.wsgi:application`
- Variables de entorno en Render (no se guardan en el repositorio):

| Variable | Uso |
|---|---|
| `DATABASE_URL` | Cadena de conexión de Neon. Si no existe, se usa MySQL local con `my.cnf` |
| `DJANGO_SECRET_KEY` | Clave secreta de Django |
| `DEBUG` | `False` en producción |
| `CORS_ALLOWED_ORIGINS` | URL del frontend en Vercel (CORS y CSRF) |
| `PYTHON_VERSION` | `3.12.8` |

## Declaración de uso de inteligencia artificial

- **Claude (Anthropic)**: se usó como apoyo para adaptar el endpoint de estadísticas visto en clase a este proyecto, preparar la configuración de producción (variables de entorno, PostgreSQL, whitenoise, gunicorn, comando de usuarios de prueba) y redactar este README. Todo el código fue revisado y probado por el autor.
