"""
PJECZ Puppis CLI Typer app

CLI para crear listados de archivos en depósitos de archivos.
"""

from pathlib import Path
from typing import Any
import json
import os
import subprocess

from dotenv import load_dotenv
from rich.console import Console
from typer import Argument, Exit, Option, Typer
import openpyxl

ENCABEZADOS = ["URL", "Tamaño (bytes)", "Fecha de modificación"]

load_dotenv()
RCLONE_REMOTE_CONFIG = os.getenv("RCLONE_REMOTE_CONFIG", "")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "")
URL_PREFIX = os.getenv("URL_PREFIX", "")

app = Typer(help="Crear listados de archivos en depósitos de archivos.")

console = Console()


def obtener_rclone_remote_config() -> str:
    """Lee el nombre de la configuración de rclone desde la variable de entorno."""
    if RCLONE_REMOTE_CONFIG == "":
        console.print("[red]Error: La variable de entorno RCLONE_REMOTE_CONFIG no está configurada.[/red]")
        raise Exit(code=1)
    return RCLONE_REMOTE_CONFIG


def obtener_s3_bucket_name() -> str:
    """Lee el nombre del bucket S3 desde la variable de entorno."""
    if S3_BUCKET_NAME == "":
        console.print("[red]Error: La variable de entorno S3_BUCKET_NAME no está configurada.[/red]")
        raise Exit(code=1)
    return S3_BUCKET_NAME


def obtener_url_prefijo() -> str:
    """Lee el prefijo de URL desde la variable de entorno."""
    if URL_PREFIX == "":
        console.print("[red]Error: La variable de entorno URL_PREFIX no está configurada.[/red]")
        raise Exit(code=1)
    return URL_PREFIX


def listar_archivos_remotos(remoto: str, bucket: str, ruta: str, recursivo: bool) -> list:
    """Lista los archivos en el depósito remoto usando rclone."""
    origen = f"{remoto}:{bucket}/{ruta}" if ruta else f"{remoto}:{bucket}/"
    url_prefijo = obtener_url_prefijo()

    # Armar el comando rclone lsjson
    comando = ["rclone", "lsjson", origen]
    if recursivo:
        comando.append("--recursive")

    # Ejecutar el comando rclone y capturar la salida
    try:
        resultado = subprocess.run(comando, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as error:
        console.print(f"[red]Error al listar archivos: {error.stderr}[/red]")
        raise Exit(code=1)

    # Decodificar la salida rclone con formato JSON
    try:
        elementos: list[dict[str, Any]] = json.loads(resultado.stdout or "[]")
    except json.JSONDecodeError as error:
        console.print(f"[red]Error al decodificar la salida: {error}[/red]")
        raise Exit(code=1)

    # Descartar los directorios
    archivos = [elemento for elemento in elementos if not elemento.get("IsDir", False)]

    # Agregar URL completa a cada archivo
    for archivo in archivos:
        ruta_relativa = archivo.get("Path", "")
        if ruta_relativa:
            if ruta:
                archivo["URL"] = f"{url_prefijo}/{ruta}/{ruta_relativa}"
            else:
                archivo["URL"] = f"{url_prefijo}/{ruta_relativa}"
        else:
            archivo["URL"] = ""

    # Entregar listado
    return archivos


def guardar_archivo_xlsx(archivos: list[dict[str, Any]], salida: Path) -> None:
    """Guarda la lista de archivos en un archivo XLSX."""
    libro = openpyxl.Workbook()
    hoja = libro.active
    if not hoja:
        hoja = libro.create_sheet()
    hoja.title = "Listado de Archivos"

    # Escribir encabezados
    hoja.append(ENCABEZADOS)

    # Escribir datos de archivos
    for archivo in archivos:
        url = archivo.get("URL", "")
        tamano_bytes = archivo.get("Size", 0) or 0
        fecha_modificacion = archivo.get("ModTime", "")
        hoja.append([url, tamano_bytes, fecha_modificacion])

        # Columna URL (A) como hipervínculo
        if url:
            celda_url = hoja.cell(row=hoja.max_row, column=1)
            celda_url.hyperlink = url
            celda_url.style = "Hyperlink"

    # Guardar el archivo XLSX
    salida.parent.mkdir(parents=True, exist_ok=True)
    libro.save(salida)
    console.print(f"[green]Archivo XLSX guardado en: {salida}[/green]")


@app.command()
def listar(
    ruta: str = Argument(..., help="Ruta del depósito de archivos a listar."),
    recursivo: bool = Option(False, "--recursivo", "-r", help="Listar archivos de forma recursiva."),
):
    """Lista los archivos en el depósito de archivos."""
    remoto = obtener_rclone_remote_config()
    bucket = obtener_s3_bucket_name()
    origen = f"{remoto}:{bucket}/{ruta}" if ruta else f"{remoto}:{bucket}/"
    console.print(f"[blue]Listando archivos en: {origen}[/blue]")
    archivos = listar_archivos_remotos(remoto, bucket, ruta, recursivo)
    for archivo in archivos:
        console.print(f" - {archivo['URL']} ({archivo['Size']} bytes)")
    console.print(f"[green]Total de archivos encontrados: {len(archivos)}[/green]")


@app.command()
def exportar(
    ruta: str = Argument(..., help="Ruta del depósito de archivos a listar."),
    recursivo: bool = Option(False, "--recursivo", "-r", help="Listar archivos de forma recursiva."),
):
    """Exporta los listados de archivos a un archivo XLSX."""
    remoto = obtener_rclone_remote_config()
    bucket = obtener_s3_bucket_name()
    origen = f"{remoto}:{bucket}/{ruta}" if ruta else f"{remoto}:{bucket}/"
    console.print(f"[blue]Exportando archivos en: {origen}[/blue]")
    archivos = listar_archivos_remotos(remoto, bucket, ruta, recursivo)
    salida = Path(f"listado_archivos_{bucket}_{ruta.replace('/', '_')}.xlsx")
    guardar_archivo_xlsx(archivos, salida)
    console.print(f"[green]Exportación completada. Archivo XLSX generado: {salida}[/green]")


if __name__ == "__main__":
    app()
