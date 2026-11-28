# 🏥 Taller de Analítica e Inteligencia Clínica en Salud

Este repositorio contiene el notebook guía (`taller_salud.ipynb`), el diagrama entidad-relación de referencia y las dependencias necesarias para desarrollar el taller práctico de analítica de datos, modelos predictivos y despliegue en Streamlit.

---

## 📋 Requisitos Previos
* Tener instalado **Python 3.10** o superior.
* Tener instalado **Git** en tu equipo.
* Contar con **Google Antigravity IDE** (o un editor compatible con Jupyter Notebooks).

---

## 🚀 Pasos para Clonar y Configurar el Proyecto

### 1. Clonar el repositorio en Google Antigravity
1. Abre **Google Antigravity IDE** en tu computadora.
2. En la pantalla de bienvenida o en el panel de **Control de Código Fuente** (ícono de ramas en la barra lateral izquierda), selecciona **Clonar repositorio (Clone Repository)**.
3. Pega la URL del repositorio:
   ```text
   https://github.com/jaen121/taller-analitica-salud.git
   ```
4. Elige una carpeta local en tu equipo (por ejemplo, en el *Escritorio* o *Documentos*) donde se guardará el proyecto.
5. Cuando aparezca la notificación en la esquina inferior derecha, haz clic en **Abrir (Open)** para cargar la carpeta en el editor.

---

### 2. Crear y activar el entorno virtual (`.venv`)
Abre una terminal integrada dentro de Antigravity (menú superior **Terminal > Nueva Terminal** o con `Ctrl + Ñ`) y ejecuta los comandos según tu sistema operativo:

* **En Windows (PowerShell o CMD):**
  ```bash
  python -m venv .venv
  .venv\Scripts\activate
  ```
  > *Nota:* Si PowerShell bloquea la ejecución de scripts, ejecuta antes: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

* **En macOS / Linux:**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

Sabrás que está activo cuando veas `(.venv)` al inicio de la línea de comandos.

---

### 3. Instalar las dependencias
Con el entorno virtual activo, instala todas las librerías necesarias ejecutando:

```bash
pip install -r requirements.txt
```

---

### 4. Ejecutar el taller (`taller_salud.ipynb`)
1. En el explorador de archivos de Antigravity (panel izquierdo), abre el archivo **`taller_salud.ipynb`**.
2. En la esquina superior derecha del notebook, haz clic en **Seleccionar Kernel (Select Kernel)** > **Entornos de Python (Python Environments)** y elige el intérprete que contiene **`.venv`**.
3. Ejecuta las celdas en orden siguiendo las indicaciones del taller.

---

## 📁 Estructura del Repositorio
* `taller_salud.ipynb`: Cuaderno principal con las actividades guiadas.
* `erd_modelo_referencia.png`: Diagrama Entidad-Relación de la base de datos clínica.
* `requirements.txt`: Lista de librerías de Python requeridas.
* `.gitignore`: Configuración para evitar subir el entorno virtual o archivos temporales.
