from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from sistema_escolar_backend.views import administradores
from sistema_escolar_backend.views import auth
from sistema_escolar_backend.views import alumnos
from sistema_escolar_backend.views import maestros
from sistema_escolar_backend.views import graficas

urlpatterns = [
    # Panel de administración de Django
    path('panel/', admin.site.urls),

    # Rutas del profesor (registro y listados de usuarios)
    path('admin/', administradores.AdminView.as_view()),
    path('lista-admins/', administradores.AdminAll.as_view()),

    path('alumnos/', alumnos.AlumnosView.as_view()),
    path('lista-alumnos/', alumnos.AlumnosAll.as_view()),

    path('maestros/', maestros.MaestrosView.as_view()),
    path('lista-maestros/', maestros.MaestrosAll.as_view()),

    # Estadísticas para la sección de gráficas (solo administrador y maestro)
    path('estadisticas/', graficas.EstadisticasView.as_view()),

    # Autenticación (Login y Logout)
    path('login/', auth.CustomAuthToken.as_view()),
    path('logout/', auth.Logout.as_view()),

    # Tus rutas personalizadas de registro (conservadas para tu frontend)
    path('api/v1/alumnos/registrar/', alumnos.AlumnosView.as_view(), name='registrar_alumno'),
    path('api/v1/maestros/registrar/', maestros.MaestrosView.as_view(), name='registrar_maestro'),
    path('api/v1/admin/registrar/', administradores.AdminView.as_view(), name='registrar_admin'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)