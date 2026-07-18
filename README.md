# pjecz-puppis-cli-typer

CLI para crear listados de archivos en depósitos de archivos.

## Requerimientos

- Python 3.14 o superior

## Instalación

Crear entorno virtual

```bash
python -m venv .venv
```

Activar entorno virtual

```bash
source .venv/bin/activate
```

Instalar dependencias con `uv`

```bash
uv sync
```

## Configuración

Crear un archivo `.env` en la raíz del proyecto para cambiar los valores por defecto de las siguientes variables de entorno:

```env
RCLONE_REMOTE_CONFIG=
S3_BUCKET_NAME=
URL_PREFIX=
```

Crear un archivo `.bashrc` en la raíz del proyecto para cargar las variables de entorno al activar el entorno virtual:

```bash
if [ -f ~/.bashrc ]
then
    . ~/.bashrc
fi

if command -v figlet &> /dev/null
then
    figlet Puppis CLI Typer
else
    echo "== Puppis CLI Typer"
fi
echo

if [ -f .env ]
then
    echo "-- Variables de entorno"
    export $(grep -v '^#' .env | xargs)
    echo "   RCLONE_REMOTE_CONFIG: ${RCLONE_REMOTE_CONFIG}"
    echo "   S3_BUCKET_NAME: ${S3_BUCKET_NAME}"
    echo "   URL_PREFIX: ${URL_PREFIX}"
    echo
fi

if [ -d .venv ]
then
    echo "-- Python Virtual Environment"
    source .venv/bin/activate
    echo "   $(python3 --version)"
    export PYTHONPATH=$(pwd)
    echo "   PYTHONPATH: ${PYTHONPATH}"
    echo
    alias cli="uv run ${PWD}/pjecz_puppis_cli_typer/app.py"
    echo "-- Ejecutar el CLI"
    echo "   cli --help"
    echo
fi
```

## Uso

Cargar las variables de entorno y activar el entorno virtual:

```bash
source .bashrc
```

Ejecutar el CLI:

```bash
cli --help
```

Listar las pólizas de 2026

```bash
cli listar -r polizas/2026
```

Exportar las pólizas a un archivo XLSX

```bash
cli exportar -r polizas
```

Exportar los informe-de-comision a un archivo XLSX

```bash
cli exportar -r informe-de-comision
```
