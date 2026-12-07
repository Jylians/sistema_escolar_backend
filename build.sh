#!/usr/bin/env bash
# Script de build para Render: instala dependencias, junta estáticos, migra la BD y crea usuarios de prueba
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py crear_usuarios_prueba
