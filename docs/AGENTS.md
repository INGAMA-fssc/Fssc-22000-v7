# AGENTS.md — Directivas Estrictas para Agentes de IA

Este repositorio tiene reglas operativas estrictas que TODO agente de IA (Antigravity, Gemini, Claude, Cursor, etc.) DEBE cumplir sin excepción:

## 1. PROHIBICIÓN ABSOLUTA DE CREAR ARCHIVOS EN LA RAÍZ
- **NUNCA** crees scripts temporales (`test_*.py`, `debug_*.py`, `patch_*.py`, `gen_*.py`, etc.) en la raíz del proyecto.
- **NUNCA** guardes volcados de datos (`.txt`, `.json`, `.csv`, `.log`) ni documentos (`.docx`) en la raíz del proyecto.
- La raíz de `c:\ANTIGRAVITY\INGAMA\` debe contener ÚNICAMENTE los archivos base del sistema:
  - `index.html`
  - `package.json`
  - `vercel.json`
  - `render.yaml`
  - `requirements.txt`
  - `.gitignore`
  - `.vercelignore`

## 2. USO OBLIGATORIO DE LA CARPETA `temp/`
- Cualquier script temporal, archivo de pruebas, volcado de datos, log o borrador experimental DEBE crearse y ejecutarse EXCLUSIVAMENTE dentro del directorio:
  `c:\ANTIGRAVITY\INGAMA\temp/`
- La carpeta `temp/` está excluida en `.gitignore` para no contaminar el repositorio Git.

## 3. NO TOCAR NI EDITAR `.venv/`
- La carpeta `.venv/` es el entorno virtual local de Python. No la edites ni agregues nada a ella.

## 4. CONSULTA LA DOCUMENTACIÓN OFICIAL
- Guía del Proyecto: `docs/GUIA_PROYECTO.md`
- Reglas y Configuración: `docs/REGLAS_Y_CONFIGURACION.md`

