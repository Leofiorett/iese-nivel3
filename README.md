# IESE · Plataforma de estudio — Inglés Nivel 3

Plataforma para estudiar y rendir el Nivel 3 de inglés de la Escuela de Idiomas del Ejército Argentino, en sus dos variantes oficiales:

- **Inglés General** · A2+ del MCER · 102 h reloj
- **Inglés Técnico Militar (ITM)** · B1+/B2 · STANAG 3333 · 200 h reloj

Incluye los dos programas completos, los 10 modelos de examen (5 por variante), **125 ítems objetivos con la KEY oficial**, tareas de escritura y oral con respuestas modelo y rúbricas orientativas, 88 tópicos con práctica y repaso espaciado, audios oficiales con transcripción automática y visor de los PDFs originales.

## Publicación 24/7 sin VPS

La versión pública se publica con GitHub Pages: `https://leofiorett.github.io/iese-nivel3/`. Todo el contenido, los audios y los PDFs se sirven como archivos estáticos; el progreso, los intentos y el repaso espaciado se guardan solo en el navegador (`localStorage`). No hay base de datos ni cuenta de usuario en el sitio público.

```bash
python3 scripts/build_static.py
cd frontend && npm run build:static
```

El workflow `.github/workflows/deploy.yml` regenera los datos y publica `frontend/dist` automáticamente en cada push a `main`.

## Arranque

```bash
cd /home/fioretto/iese-nivel3

# Opción A: Docker
docker compose up -d --build
# Web: http://localhost:5274  API: http://localhost:8400/docs

# Opción B: local
python3 -m venv .venv && .venv/bin/pip install -r backend/requirements.txt
.venv/bin/uvicorn app.main:app --app-dir backend --port 8400
cd frontend && npm install && npm run dev
# Web: http://localhost:5274 (proxy a :8400)
```

## Despliegue 24/7 en VPS

Requiere un VPS con Docker, Docker Compose y puertos 80/443 libres. Si querés HTTPS, apuntá un dominio con un registro A a la IP del servidor y pasalo como `DOMAIN`; Caddy gestiona el certificado automáticamente. Sin dominio, la app queda en `http://IP_VPS`.

```bash
cp .env.example .env
nano .env

DOMAIN=midominio.com SSH_KEY=~/.ssh/clave scripts/deploy_vps.sh usuario@IP_VPS
SSH_KEY=~/.ssh/clave scripts/deploy_vps.sh usuario@IP_VPS
SSH_KEY=~/.ssh/clave SALIDA=backup.sql scripts/backup_vps.sh usuario@IP_VPS
```

El stack usa `docker-compose.prod.yml`: API y web quedan en redes internas, Caddy publica HTTPS (o HTTP sin dominio), los datos de SQLite viven en el volumen `iese-db` y todos los servicios se reinician automáticamente.

## Comandos útiles

```bash
python3 scripts/fetch_sources.py       # redescarga fuentes oficiales y actualiza checksums
python3 scripts/extract_text.py        # regenera el texto de los PDFs
python3 scripts/prepare_images.py      # selecciona carteles/fotos como estímulos
.venv/bin/python scripts/build_transcripts.py  # retranscribe los MP3 (faster-whisper)
.venv/bin/python scripts/build_tts.py          # regenera audios neuronales femenino/masculino
python3 scripts/validate_content.py    # valida inventario, KEYs, tiempos y temas
.venv/bin/python -m pytest backend/tests -q
cd frontend && npm run build && npm run lint
```

## Estructura

```
backend/    FastAPI + SQLModel + SQLite (progreso, intentos, SRS, producciones)
content/    programas/, temas/, examenes/, audio/, images/, raw/, sources.json
            Las fotos campus-* y ludmila-fioretto-i-love-english.jpg son de Pexels (licencia gratuita; retrato original por Matheus Bertelli, editado con corazón entero, número 1 quitado y texto “I love English” dentro del corazón); los estímulos de examen son oficiales.
frontend/   Vue 3 + TypeScript + Vite + Tailwind
scripts/    ingesta, extracción, transcripción y validación
docker/     Dockerfiles y configuración de nginx
```

## Fuentes

Todo el contenido institucional proviene del sitio público de la Escuela de Idiomas del Ejército (`ecidiomas.ejercito.mil.ar`): programas, modelos de examen, directivas y audios del nivel 3. `content/sources.json` guarda URL, tamaño, SHA-256 y fecha de descarga de cada archivo. Los PDFs originales están en `content/raw/` y se sirven en `/media/raw/`.

No se incluyen los libros de texto citados en los programas (*English File*, *Campaign 3*, etc.). Las respuestas modelo y las rúbricas de escritura/oral son elaboradas para esta plataforma: los PDFs oficiales no publican corrección para esas partes.

## Consideraciones

- Los audios del ITM enlazados a Google Drive dentro del PDF no están alojados en el sitio; la plataforma ofrece síntesis de voz como respaldo de práctica.
- Las transcripciones de los tres MP3 generales son automáticas y pueden contener errores; verificar con el audio. El archivo del ejercicio 1 contiene también los ejercicios 2 y 3, por lo que se recortó a 119 s para que coincida con su consigna.
- Se normalizaron erratas de numeración de los modelos oficiales; cada caso queda documentado en el campo `notas` del JSON correspondiente.
- El progreso se guarda en SQLite por perfil local (sin autenticación).
