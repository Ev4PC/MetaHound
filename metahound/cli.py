from pathlib import Path
import hashlib
import webbrowser
import typer
from rich.console import Console
from rich.table import Table

# Extractores
from .extractors.pdf import PDFExtractor
from .extractors.docx import DOCXExtractor
from .extractors.image import ImageExtractor
from .extractors.pptx import PPTXExtractor   # <-- nuevo
from .extractors.xlsx import XLSXExtractor   # <-- nuevo

# Reportes
from .report.html_report import HTMLReport
from .report.json_report import write_json   # <-- nuevo
from .report.csv_report import write_csv     # <-- nuevo

# Riesgo
from .utils.risk import analyze_metadata
from . import __version__

app = typer.Typer(help="MetaHound — Auditoría Inteligente de Metadatos")
console = Console()

# Añadimos PPTX/XLSX a los soportados
SUPPORTED_EXT = {".pdf", ".docx", ".pptx", ".xlsx", ".jpg", ".jpeg", ".png"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


@app.command()
def scan(
    target: Path = typer.Argument(..., exists=True, readable=True, help="Archivo o carpeta a analizar"),
    out: Path = typer.Option(None, help="Ruta del reporte HTML a generar (p. ej. report.html)"),
    json_out: Path = typer.Option(None, help="Ruta para exportar JSON (p. ej. report.json)"),
    csv_out: Path = typer.Option(None, help="Ruta para exportar CSV (p. ej. report.csv)"),
    profile: str = typer.Option("normal", help="Perfil de sensibilidad: relaxed | normal | strict"),
    open_: bool = typer.Option(False, "--open", help="Abrir el informe HTML al terminar"),
):
    """Escanea, calcula riesgo y genera informes (HTML/JSON/CSV)."""
    # 1) recolectar ficheros
    files = []
    if target.is_file():
        files = [target]
    else:
        for p in target.rglob("*"):
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXT:
                files.append(p)

    if not files:
        console.print("[yellow]No se encontraron ficheros soportados.[/yellow]")
        raise typer.Exit(code=1)

    # 2) procesar ficheros
    results = []
    for f in files:
        meta = {"path": str(f), "hash": sha256_file(f), "type": f.suffix.lower(), "metadata": {}}
        try:
            ext = f.suffix.lower()
            if ext == ".pdf":
                meta["metadata"] = PDFExtractor().extract(f)
            elif ext == ".docx":
                meta["metadata"] = DOCXExtractor().extract(f)
            elif ext in {".jpg", ".jpeg", ".png"}:
                meta["metadata"] = ImageExtractor().extract(f)
            elif ext == ".pptx":
                meta["metadata"] = PPTXExtractor().extract(f)
            elif ext == ".xlsx":
                meta["metadata"] = XLSXExtractor().extract(f)

            # análisis de riesgo con perfil
            meta["risk"] = analyze_metadata(meta["metadata"], profile=profile)

        except Exception as e:
            meta["error"] = str(e)

        results.append(meta)

    # 3) Tabla en consola
    table = Table(title=f"MetaHound — Resultados (perfil: {profile})")
    table.add_column("Archivo", overflow="fold")
    table.add_column("Tipo")
    table.add_column("SHA256", overflow="fold")
    table.add_column("Riesgo")

    def badge(level: str) -> str:
        if level == "high":
            return "[bold white on red] ALTO [/]"
        if level == "medium":
            return "[bold black on yellow] MEDIO [/]"
        return "[bold white on green] BAJO [/]"

    for r in results:
        lvl = r.get("risk", {}).get("level", "low")
        table.add_row(r["path"], r["type"], r["hash"], badge(lvl))

    console.print(table)

    # 4) Salidas (HTML/JSON/CSV) y abrir navegador si se pide
    if out:
        HTMLReport().render(results, out, version=__version__, profile=profile)
        console.print(f"[green]HTML:[/green] {out}")
        if open_:
            webbrowser.open(out.resolve().as_uri())
    if json_out:
        write_json(results, json_out)
        console.print(f"[green]JSON:[/green] {json_out}")
    if csv_out:
        write_csv(results, csv_out)
        console.print(f"[green]CSV:[/green] {csv_out}")


@app.command()
def version():
    console.print(f"MetaHound v{__version__}")


if __name__ == "__main__":
    app()
