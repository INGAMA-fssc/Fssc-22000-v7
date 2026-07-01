#!/usr/bin/env python3
"""
verify_prerequisites.py — Verificador de Prerequisitos INGAMA Dashboard

Valida:
  ✓ Versión Python (3.12+)
  ✓ Entorno virtual
  ✓ Archivos requeridos
  ✓ Paquetes instalados
  ✓ Base de datos SQLite
  ✓ Configuración sheets_config.py
  ✓ Conectividad internet
  ✓ Puerto 8000 disponible

Uso: python verify_prerequisites.py
"""

import sys
import os
import subprocess
import socket
from pathlib import Path

# Colores terminales
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

class PrerequisiteChecker:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.warnings = 0
        
    def print_header(self):
        print(f"\n{BOLD}{BLUE}{'='*70}{RESET}")
        print(f"{BOLD}{BLUE}VERIFICADOR DE PREREQUISITOS - INGAMA DASHBOARD{RESET}")
        print(f"{BOLD}{BLUE}{'='*70}{RESET}\n")
    
    def test(self, name, condition, message=""):
        status = f"{GREEN}[OK]{RESET}" if condition else f"{RED}[FAIL]{RESET}"
        print(f"{status} {name}")
        if message:
            print(f"    └─ {message}")
        
        if condition:
            self.passed += 1
        else:
            self.failed += 1
    
    def warn(self, name, message=""):
        print(f"{YELLOW}[WARN]{RESET} {name}")
        if message:
            print(f"    └─ {message}")
        self.warnings += 1
    
    def check_python_version(self):
        print(f"\n{BOLD}1. Python Version{RESET}")
        major, minor = sys.version_info[:2]
        version_str = f"{major}.{minor}.{sys.version_info.micro}"
        self.test(
            f"Python {version_str}",
            major >= 3 and minor >= 12,
            f"Ubicación: {sys.executable}"
        )
    
    def check_virtual_env(self):
        print(f"\n{BOLD}2. Entorno Virtual{RESET}")
        in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
        self.test(
            "Entorno virtual activo",
            in_venv,
            f"Ruta: {sys.prefix}"
        )
    
    def check_required_files(self):
        print(f"\n{BOLD}3. Archivos Requeridos{RESET}")
        required_files = [
            "requirements.txt",
            "sheets_config.py",
            "backend/main.py",
            "PPRo/scrape_ppr.py",
            "index.html",
        ]
        
        for file in required_files:
            path = Path(file)
            exists = path.exists()
            self.test(f"Archivo: {file}", exists)
    
    def check_packages(self):
        print(f"\n{BOLD}4. Paquetes Python{RESET}")
        required_packages = {
            "fastapi": "FastAPI",
            "uvicorn": "Uvicorn",
            "sqlalchemy": "SQLAlchemy",
            "pandas": "Pandas",
            "requests": "Requests",
        }
        
        for package, name in required_packages.items():
            try:
                __import__(package)
                self.test(f"{name} instalado", True)
            except ImportError:
                self.test(f"{name} instalado", False, f"Instala con: pip install {package}")
    
    def check_database(self):
        print(f"\n{BOLD}5. Base de Datos SQLite{RESET}")
        db_path = Path("ingama.db")
        exists = db_path.exists()
        
        self.test(
            "Base de datos ingama.db",
            exists,
            f"Tamaño: {db_path.stat().st_size / (1024*1024):.1f} MB" if exists else "Será creada al iniciar"
        )
    
    def check_sheets_config(self):
        print(f"\n{BOLD}6. Configuración Sheets{RESET}")
        try:
            from sheets_config import PPR_SHEETS, EMPRESA
            
            # Verificar que tenemos los módulos básicos
            required_modules = [
                "CONTROL_PLAGAS",
                "LIMPIEZA_DESINFECCION",
                "HIGIENE_PERSONAL",
            ]
            
            all_present = all(m in PPR_SHEETS for m in required_modules)
            self.test(
                f"PPR_SHEETS configurado ({len(PPR_SHEETS)} módulos)",
                all_present,
                f"Empresa: {EMPRESA}"
            )
            
            # Verificar 11 cláusulas FSSC 22000
            clauses = [k for k in PPR_SHEETS.keys() if k.startswith("8.2.4")]
            self.test(
                f"Cláusulas 8.2.4 FSSC 22000 ({len(clauses)}/11)",
                len(clauses) >= 11,
                "ISO/TS 22002-1 Programas Prerrequisitos"
            )
            
        except Exception as e:
            self.test("sheets_config.py válido", False, str(e))
    
    def check_internet(self):
        print(f"\n{BOLD}7. Conectividad Internet{RESET}")
        try:
            socket.create_connection(("google.com", 80), timeout=3)
            self.test("Conexión internet", True, "Acceso a Google Sheets disponible")
        except:
            self.test("Conexión internet", False, "No se puede conectar a google.com")
    
    def check_port_availability(self):
        print(f"\n{BOLD}8. Disponibilidad de Puerto{RESET}")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 8000))
        port_available = result != 0
        sock.close()
        
        self.test(
            "Puerto 8000 disponible",
            port_available,
            "Backend puede ejecutarse en http://localhost:8000"
        )
        
        if not port_available:
            self.warn(
                "Puerto 8000 ocupado",
                "Usar: uvicorn backend.main:app --port 8001"
            )
    
    def print_summary(self):
        total = self.passed + self.failed
        print(f"\n{BOLD}{BLUE}{'='*70}{RESET}")
        print(f"{BOLD}RESUMEN{RESET}")
        print(f"  {GREEN}Pasaron: {self.passed}/{total}{RESET}")
        if self.failed > 0:
            print(f"  {RED}Fallaron: {self.failed}/{total}{RESET}")
        if self.warnings > 0:
            print(f"  {YELLOW}Advertencias: {self.warnings}{RESET}")
        
        if self.failed == 0:
            print(f"\n{GREEN}{BOLD}✓ Todos los prerequisitos OK{RESET}")
            print(f"Puedes ejecutar: uvicorn backend.main:app --reload\n")
        else:
            print(f"\n{RED}{BOLD}✗ Hay problemas a resolver{RESET}")
            print(f"Lee la sección 'Solución de Problemas' en PRE_REQUISITOS.md\n")
        
        print(f"{BOLD}{BLUE}{'='*70}{RESET}\n")
    
    def run_all_checks(self):
        self.print_header()
        self.check_python_version()
        self.check_virtual_env()
        self.check_required_files()
        self.check_packages()
        self.check_database()
        self.check_sheets_config()
        self.check_internet()
        self.check_port_availability()
        self.print_summary()
        
        return self.failed == 0

if __name__ == "__main__":
    checker = PrerequisiteChecker()
    success = checker.run_all_checks()
    sys.exit(0 if success else 1)
