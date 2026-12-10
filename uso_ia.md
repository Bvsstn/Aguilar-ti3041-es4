# Registro de uso de IA

## Parte 1: Registro de consultas

### Consulta 1

**Prompt:**  
“En mi proyecto Eval4Backend, analiza los ultimos cambios que le hice a settings.py, urls.py y views.py. esos cambios que le hice son para instalar/configurar django rest framework, analiza si son correctos y si esta instalado y configurado correctamente y dime cada detalle”

**Resumen de la respuesta:**  
Se revisaron la configuración de DRF/JWT y las referencias a una aplicación `tareas`. En ese estado, `tareas`, su modelo y su serializer no existían, por lo que Django no podía iniciar.

**Qué se usó o modificó antes de integrarlo:**  
La revisión permitió detectar referencias incompletas. No se creó la aplicación `tareas`, porque la evaluación pide exponer el modelo `Producto` existente de la ferretería.

### Consulta 2

**Prompt:**  
“vuelve a revisar todo lo anterior y dime si ahora si esta todo bien o que le falta para que funcione drf”

**Resumen de la respuesta:**  
Se comprobó que los paquetes estaban instalados en un intérprete, pero faltaban endpoints de recursos y las dependencias no coincidían entre los entornos y manifiestos del proyecto.

**Qué se usó o modificó antes de integrarlo:**  
Se contrastaron los intérpretes y manifiestos. Para hacer reproducible la instalación se dejaron en `requirements.txt` las dependencias directas de la aplicación, incluyendo Pillow, y se sincronizaron las dependencias DRF/JWT de Pipenv.

### Consulta 3

**Prompt:**  
“lee y analiza este documento, tengo que aplicarle estos cambios a mi proyecto (mi proyecto es de ferreteria). ve haciendo los cambios segun las etapas, detente al finalizar cada una y avisame para que yo pueda hacer el commit en el repositorio. ademas explicame detalladamente los cambios que le hagas y asegurate que cumpla con la rubirca”

**Documento adjunto:**  
`Evaluacion n°4 backend.docx`

**Resumen de la respuesta:**  
Se identificaron cinco etapas. Para la ferretería, el recurso principal es `Producto`, con nombre, categoría, precio y stock; se requieren lecturas públicas, escritura JWT, pruebas y documentación de IA.

**Qué se usó o modificó antes de integrarlo:**  
Se respetó el commit existente `etapa-0-drf` y se completó solo la lectura de la Etapa 1: serializer de productos, listado y detalle JSON públicos, y pruebas para éxito, 404 y validaciones del serializer. La API se configuró para no ofrecer respuestas HTML.

### Consultas pendientes para completar la evaluación

- Registrar aquí la consulta de recomendaciones de seguridad JWT, la validación con documentación oficial y los cambios aplicados en la Etapa 3.
- Registrar aquí el prompt exacto de generación de la colección de pruebas, los resultados reales de su ejecución y las correcciones realizadas en la Etapa 4.

## Parte 2: Explicación personal del proceso

**Pendiente de redacción personal del estudiante (10 a 20 líneas).**  
Explica con tus propias palabras qué pediste a la IA, por qué, qué respuestas usaste o corregiste y qué aprendiste. No copies una explicación redactada por IA.
