# 🐾 MetaHound

**MetaHound** es una herramienta de **auditoría inteligente de metadatos** para documentos y archivos multimedia.  
Permite detectar **información sensible oculta** (usuarios, emails, rutas, fechas, IPs, etc.) y calcular un **riesgo automático** con scoring de severidad.

---

## 🚀 Funcionalidades principales

- 📑 Soporte para múltiples formatos: **PDF, DOCX, PPTX, XLSX, Imágenes (JPG/PNG)**.  
- 🔎 Extracción de metadatos clave.  
- ⚖️ **Cálculo de riesgo automático** según la sensibilidad de los datos.  
- 📊 Reportes en **HTML**, **CSV**, **JSON**, **Excel (XLSX)** y **PowerPoint (PPTX)**.  
- 🎨 Interfaz en consola con tablas de colores (Rich).  
- 🌐 Licencia **MIT** para uso abierto.

---

## 📂 Ejemplo de uso

```bash
# Instala dependencias
pip install -r requirements.txt

# Ejecuta un escaneo de ejemplo
python -m metahound.cli scan ./samples --out report.html
