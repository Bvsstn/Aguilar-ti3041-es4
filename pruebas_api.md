# Resultados de pruebas de la API

Fecha de ejecución: 2026-12-10  
Servidor probado: `http://127.0.0.1:8765`  
Colección ejecutada: [coleccion_api.ps1](./coleccion_api.ps1)

La colección usa `curl.exe`, obtiene un token JWT para un superusuario y comprueba el código HTTP de cada solicitud. El listado se valida además contra los 40 productos requeridos para la variante de ferretería. Para repetirla, abre dos terminales de PowerShell.

En la primera terminal, inicia el servidor:

```powershell
python manage.py migrate
python manage.py runserver
```

En la segunda terminal, indica el nombre del superusuario y ejecuta la colección; la contraseña se solicita de forma segura:

```powershell
$env:EVAL4_API_USERNAME = 'tu_superusuario'
.\coleccion_api.ps1
```

La colección solicita la contraseña de forma segura si `EVAL4_API_PASSWORD` no está definida. También acepta `-BaseUrl` para usar otra dirección. Necesita que exista al menos un producto en el catálogo, pues toma de él un ID y una categoría para las pruebas de detalle y escritura.

## Resultados observados

| Prueba | Código esperado | Código obtenido | Resultado |
|---|---:|---:|---|
| GET listado (40 productos) | 200 | 200 | Correcto |
| GET detalle existente (ID 1) | 200 | 200 | Correcto |
| GET detalle inexistente (ID 1040) | 404 | 404 | Correcto |
| POST obtener par JWT | 200 | 200 | Correcto |
| POST refrescar token | 200 | 200 | Correcto |
| Reutilizar refresh anterior tras rotarlo | 401 | 401 | Correcto |
| POST con precio y stock inválidos | 400 | 400 | Correcto |
| POST válido sin token | 401 | 401 | Correcto |
| POST válido con token | 201 | 201 | Correcto |
| PUT con token | 200 | 200 | Correcto |
| PATCH con token | 200 | 200 | Correcto |
| DELETE con token | 204 | 204 | Correcto |

La creación válida incluyó `imagen_url`, además de nombre, categoría, precio y stock: el modelo de producto existente exige una imagen. El producto creado durante la colección se eliminó al finalizar. También se eliminó el superusuario temporal y sus tokens; la base quedó con los 40 productos originales.

## Incidencias al preparar la colección

Las primeras ejecuciones detectaron dos problemas en el script de pruebas, no en la API: PowerShell envolvía el arreglo JSON del listado como un elemento anidado, y el paso del cuerpo JSON como argumento de `curl.exe` producía un cuerpo mal formado. Se corrigió el parseo usando `ConvertFrom-Json -InputObject` y se envió el JSON a `curl.exe` por entrada estándar con `--data-binary @-`. Después de ambas correcciones, todas las pruebas de la tabla pasaron.
