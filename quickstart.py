#!/usr/bin/env python3
"""
quickstart.py — Menú de Quick Start INGAMA Dashboard

Proporciona acceso rápido a:
  1. Verificar prerequisitos
  2. Iniciar backend FastAPI
  3. Abrir dashboard en navegador
  4. Ejecutar todos
  5. Ver documentación
  6. Salir

Uso: python quickstart.py
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

# Colores terminales
BOLD = '\033[1m'
CYAN = '\033[96m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
RESET = '\033[0m'

class QuickStart:
    def __init__(self):
        self.backend_process = None
        self.base_url = "http://localhost:8000"
    
    def print_banner(self):
        print(f"\n{BOLD}{CYAN}")
        print("╔══════════════════════════════════════════════════════╗")
        print("║   INGAMA DASHBOARD 2026 - QUICK START               ║")
        print("║   FSSC 22000 v6 | ISO/TS 22002-1 | Programas PPR    ║")
        print("╚══════════════════════════════════════════════════════╝")
        print(f"{RESET}\n")
    
    def print_menu(self):
        print(f"{BOLD}Opciones disponibles:{RESET}\n")
        print("  1. Verificar prerequisitos")
        print("  2. Iniciar backend FastAPI (puerto 8000)")
        print("  3. Abrir dashboard en navegador")
        print("  4. Ejecutar todo (verificar + backend + abrir)")
        print("  5. Ver documentación PRE_REQUISITOS.md")
        print("  6. Salir\n")
    
    def verify_prerequisites(self):
        print(f"\n{BOLD}{YELLOW}► Verificando prerequisitos...{RESET}\n")
        
        if not Path("verify_prerequisites.py").exists():
            print(f"{YELLOW}⚠ verify_prerequisites.py no encontrado{RESET}\n")
            return False
        
        result = subprocess.run(
            [sys.executable, "verify_prerequisites.py"],
            cwd=os.getcwd()
        )
        
        return result.returncode == 0
    
    def start_backend(self):
        print(f"\n{BOLD}{YELLOW}► Iniciando backend FastAPI...{RESET}")
        print(f"{YELLOW}  Acceso: {self.base_url}{RESET}")
        print(f"{YELLOW}  Presiona Ctrl+C para detener\n{RESET}")
        
        try:
            subprocess.run(
                [sys.executable, "-m", "uvicorn", "backend.main:app", "--reload", "--port", "8000"],
                cwd=os.getcwd()
            )
        except KeyboardInterrupt:
            print(f"\n{YELLOW}Backend detenido{RESET}")
    
    def open_dashboard(self):
        print(f"\n{BOLD}{YELLOW}► Abriendo dashboard en navegador...{RESET}")
        
        # Esperar a que el servidor esté listo
        for i in range(10):
            try:
                import urllib.request
                urllib.request.urlopen(self.base_url, timeout=1)
                break
            except:
                if i < 9:
                    print(f"  Esperando servidor... ({i+1}/10)")
                    time.sleep(1)
        
        webbrowser.open(self.base_url)
        print(f"{GREEN}✓ Dashboard abierto en {self.base_url}{RESET}\n")
    
    def run_all(self):
        print(f"\n{BOLD}{CYAN}═══════════════════════════════════════════════════════{RESET}")
        
        # 1. Verificar
        if not self.verify_prerequisites():
            print(f"\n{YELLOW}⚠ Hay problemas. Resuélvelos e intenta de nuevo.{RESET}\n")
            return
        
        print(f"\n{BOLD}{YELLOW}► Prerequisitos OK. Iniciando backend en 2 segundos...{RESET}\n")
        time.sleep(2)
        
        # 2. Backend en background (NO WAIT)
        print(f"{BOLD}{YELLOW}► Iniciando FastAPI...{RESET}")
        try:
            self.backend_process = subprocess.Popen(
                [sys.executable, "-m", "uvicorn", "backend.main:app", "--reload", "--port", "8000"],
                cwd=os.getcwd(),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f"{GREEN}✓ Backend iniciado (PID: {self.backend_process.pid}){RESET}")
        except Exception as e:
            print(f"{YELLOW}✗ Error iniciando backend: {e}{RESET}\n")
            return
        
        # Esperar a que arranque
        time.sleep(3)
        
        # 3. Abrir dashboard
        self.open_dashboard()
        
        print(f"{BOLD}{CYAN}═══════════════════════════════════════════════════════{RESET}")
        print(f"{GREEN}✓ Dashboard listo en {self.base_url}{RESET}")
        print(f"{YELLOW}  Presiona Ctrl+C en el terminal del backend para detener\n{RESET}")
    
    def show_docs(self):
        print(f"\n{BOLD}{YELLOW}► Abriendo PRE_REQUISITOS.md...{RESET}\n")
        
        if sys.platform.startswith('win'):
            os.system("start PRE_REQUISITOS.md")
        elif sys.platform == 'darwin':
            os.system("open PRE_REQUISITOS.md")
        else:
            os.system("xdg-open PRE_REQUISITOS.md")
        
        print(f"{GREEN}✓ Documentación abierta{RESET}\n")
    
    def run(self):
        while True:
            self.print_banner()
            self.print_menu()
            
            try:
                choice = input(f"{BOLD}Selecciona opción (1-6): {RESET}").strip()
                
                if choice == "1":
                    self.verify_prerequisites()
                    input(f"\n{YELLOW}Presiona Enter para continuar...{RESET}")
                
                elif choice == "2":
                    self.start_backend()
                
                elif choice == "3":
                    self.open_dashboard()
                    input(f"{YELLOW}Presiona Enter para continuar...{RESET}")
                
                elif choice == "4":
                    self.run_all()
                    input(f"{YELLOW}Presiona Enter para continuar...{RESET}")
                
                elif choice == "5":
                    self.show_docs()
                    input(f"{YELLOW}Presiona Enter para continuar...{RESET}")
                
                elif choice == "6":
                    print(f"\n{CYAN}Hasta luego!{RESET}\n")
                    sys.exit(0)
                
                else:
                    print(f"{YELLOW}Opción inválida. Intenta de nuevo.{RESET}\n")
                    input(f"{YELLOW}Presiona Enter para continuar...{RESET}")
            
            except KeyboardInterrupt:
                print(f"\n\n{CYAN}Hasta luego!{RESET}\n")
                sys.exit(0)
            except Exception as e:
                print(f"{YELLOW}Error: {e}{RESET}\n")
                input(f"{YELLOW}Presiona Enter para continuar...{RESET}")

if __name__ == "__main__":
    app = QuickStart()
    app.run()
