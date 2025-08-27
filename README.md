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

---

📦 Instalación para desarrollo

Clonar el repositorio:

git clone "https://github.com/TuUsuario/MetaHound.git"
cd MetaHound

---

Crear entorno virtual e instalar dependencias:

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

---

Ejecutar pruebas con muestras:

python -m metahound.cli scan ./samples --out report.html


---

🛡️ Ejemplo de hallazgos

Emails: usuario@empresa.com

Autor: Microsoft Word

Fechas sensibles: 2025-08-27

Nivel de riesgo: 🔴 Alto

---

👨‍💻 Autor

Desarrollado Ev4PC

📌 Proyecto orientado a Ciberseguridad / Forense / OSINT

📜 Licencia

Este proyecto está bajo licencia MIT
