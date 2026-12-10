# Registro de uso de IA

## Parte 1: Registro de consultas

### Consulta 1

**Prompt:**

“En mi proyecto Eval4Backend, analiza los últimos cambios que le hice a settings.py, urls.py y views.py. Esos cambios que hice son para instalar/configurar Django REST Framework; analiza si son correctos y si está instalado y configurado correctamente, y dime cada detalle.”

**Resumen de la respuesta:**

Se revisó la configuración de Django REST Framework y se señalaron referencias a una aplicación `tareas` que no existía, además de diferencias entre dependencias y entornos de Python que podían afectar la ejecución.

**Qué se usó o modificó antes de integrarlo:**

La revisión sirvió para orientar la corrección de la configuración y comprobar que las dependencias y rutas correspondieran al proyecto. Las observaciones se contrastaron con los archivos y el entorno antes de aplicar cambios.

### Consulta 2

**Prompt:**

“Ya hice el commit, sigue con la siguiente etapa.”

**Resumen de la respuesta:**

Se preparó la etapa de pruebas de la API: una colección en PowerShell para comprobar operaciones de lectura y escritura, autenticación JWT, validaciones y códigos HTTP; también se documentó cómo ejecutarla y los resultados obtenidos. Durante la preparación se corrigieron problemas con el parseo de la respuesta JSON y el envío del cuerpo de las solicitudes.

**Qué se usó o modificó antes de integrarlo:**

Se añadieron `coleccion_api.ps1` y `pruebas_api.md`. La colección se ejecutó contra el servidor local: pasaron las pruebas de listado y detalle, errores 404 y 400, obtención y refresco de tokens, rechazo de escrituras sin token y operaciones POST, PUT, PATCH y DELETE. Se verificó la limpieza de los datos temporales tras la ejecución.

## Parte 2: Explicación personal del proceso

Completar esta sección con una reflexión propia sobre qué aportó la IA, qué se verificó manualmente y qué decisiones se tomaron antes de integrar los cambios.
