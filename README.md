# Brain Coder

Aplicación Flask para explorar colecciones de Zotero, copiar adjuntos seleccionados y convertir PDFs a Markdown con Docling.

## Descripción

El proyecto trabaja en dos módulos:

- **Zotero Manager**: lee `zotero.sqlite` en modo solo lectura, lista colecciones, carga los items de una colección y resuelve la ruta completa de los adjuntos usando el directorio `storage` de Zotero.
- **Markdown Converter**: analiza directorios de PDFs, procesa los archivos de forma secuencial con Docling y emite progreso en tiempo real por SSE.

## Requisitos

- Python 3.10+
- Entorno virtual (`venv` o `conda`)
- Acceso de lectura a la base de datos de Zotero
- Acceso de lectura al directorio `storage` de Zotero
- Acceso de escritura al directorio de destino

## Instalación

1. Crear y activar entorno virtual.
2. Instalar dependencias con `pip install -r requirements.txt`.
3. Crear un archivo `.env` basado en `.env.example`.

## Variables de entorno

- `FLASK_ENV`: entorno de ejecución.
- `FLASK_DEBUG`: activa/desactiva debug.
- `HOST`: host de Flask.
- `PORT`: puerto de Flask.
- `ZOTERO_DB_PATH`: ruta opcional a `zotero.sqlite`.

## Campos que debe completar el usuario

### Zotero Manager

- `Ruta a zotero.sqlite`
- `Ruta de storage de Zotero`
- `Directorio destino`

### Markdown Converter

- `Carpeta fuente` con PDFs
- `Carpeta destino` para los `.md`

## Ejecutar el proyecto

```bash
source .venv/bin/activate
python -m app.app
```

## Endpoints desarrollados

### Zotero

- `GET /api/zotero/health`
- `GET /api/zotero/libraries`
- `GET /api/zotero/libraries/<collection_id>/items`
- `POST /api/zotero/copy`

### Conversor

- `GET /api/converter/health`
- `POST /api/converter/count`
- `GET /api/converter/process`

## Flujo de Zotero

1. Cargar colecciones con `GET /api/zotero/libraries`.
2. Seleccionar una colección.
3. Cargar los items de esa colección con `GET /api/zotero/libraries/<collection_id>/items`.
4. Indicar la ruta local de `storage` de Zotero.
5. Seleccionar los adjuntos a copiar.
6. Indicar el directorio destino.
7. Ejecutar la copia con `POST /api/zotero/copy`.

## Flujo del conversor

1. Indicar carpeta fuente con PDFs.
2. Indicar carpeta destino para Markdown.
3. Ejecutar el conteo con `POST /api/converter/count`.
4. Iniciar el procesamiento con `GET /api/converter/process`.
