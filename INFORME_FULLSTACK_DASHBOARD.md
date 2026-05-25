# Informe Ejecutivo de Desarrollo Full-Stack: Sistema de Monitoreo de Inocuidad y Control de Procesos (INGAMA)

**Para:** Dirección de Calidad / Gerencia de Planta / Cliente de INGAMA  
**Elaborado por:** Equipo de Desarrollo Full-Stack  
**Fecha:** Mayo de 2026  
**Estatus:** Integración Real-Time y Sincronización SQLite Finalizada  

---

## 1. ¿Cómo se Conectan las Cosas? (Diagrama de Arquitectura Full-Stack)

Para que tu cliente visualice de forma clara cómo interactúa cada pieza del sistema, desde las planillas en la nube hasta los gráficos interactivos en su pantalla, hemos estructurado el flujo en el siguiente **Diagrama de Conexiones de la Arquitectura Full-Stack**:

```mermaid
graph TB
    %% Estilos de Nodos
    classDef cloud fill:#2c3e50,stroke:#34495e,stroke-width:2px,color:#fff;
    classDef backend fill:#16a085,stroke:#1abc9c,stroke-width:2px,color:#fff;
    classDef database fill:#27ae60,stroke:#2ecc71,stroke-width:2px,color:#fff;
    classDef frontend fill:#2980b9,stroke:#3498db,stroke-width:2px,color:#fff;
    classDef user fill:#d35400,stroke:#e67e22,stroke-width:2px,color:#fff;

    %% Elementos de la Nube (Orígenes)
    subgraph Nube [Google Drive / Nube]
        A["1. Google Sheets de Planta (RC.CC y RC.PD)<br/>(Hojas de registro diario de operadores)"]:::cloud
    end

    %% Ingestión en Caliente
    subgraph Ingestor [Procesador Automatizado - Scraper]
        B["2. Extractor de Datos (Python)<br/>(Limpia y normaliza nombres de lotes)"]:::backend
    end

    %% Base de Datos Persistente
    subgraph BaseDatos [Almacén Seguro - SQLite]
        C["3. ingama.db (SQLite Warehouse)<br/>(Consolida históricos de 13 lotes)"]:::database
    end

    %% Servidor Local
    subgraph Cerebro [El Servidor - FastAPI]
        D["4. API de FastAPI (Python Server)<br/>(Gestiona el Login y despacha datos en milisegundos)"]:::backend
    end

    %% Interfaz Visual
    subgraph Interfaz [Control Room - Frontend]
        E["5. Panel Visual Glassmorphism (HTML/CSS)<br/>(Menú FSSC 22000, 3 sub-pestañas horizontales)"]:::frontend
        F["6. Motor de Gráficos (Chart.js)<br/>(Renderiza los 14 gráficos interactivos en vivo)"]:::frontend
    end

    %% Usuario Final
    subgraph Auditor [Operadores y Auditores de Inocuidad]
        G["7. Visualización Dinámica en Planta<br/>(Destaque dorado de lote activo, alertas rojas)"]:::user
    end

    %% Conexiones e Interacciones
    A -->|Lectura pública HTML/gviz| B
    B -->|Ingesta y actualización en frío| C
    C <-->|Consultas SQL rápidas| D
    D <-->|Intercambio seguro de datos JSON| E
    E -->|Envía datos limpios| F
    F -->|Dibuja gráficos reactivos| G

    %% Anotación de enlaces de sincronización
    linkStyle 0 stroke:#2980b9,stroke-width:2px,stroke-dasharray: 5;
    linkStyle 1 stroke:#27ae60,stroke-width:2px;
    linkStyle 2 stroke:#16a085,stroke-width:2px;
    linkStyle 3 stroke:#1abc9c,stroke-width:2px;
    linkStyle 4 stroke:#2980b9,stroke-width:2px;
    linkStyle 5 stroke:#d35400,stroke-width:2px;
```

---

## 2. Explicación Sencilla de la Conexión (Para el Cliente)

El sistema opera como una **Sala de Control de Datos Cerrada (Control Room)** estructurada en 4 capas conectadas en armonía:

1.  **El Origen (Nube):** Los operadores de planta siguen llenando sus registros de calidad y producción en **Google Sheets** de forma habitual. No necesitan aprender un programa nuevo ni cambiar sus rutinas diarias.
2.  **El Ingestor (Scraper):** Nuestro script inteligente de Python lee periódicamente las planillas públicas de Google Drive, limpia las discrepancias ortográficas o espacios en los nombres de lotes y prepara la información.
3.  **La Base de Datos (SQLite - La Despensa):** El ingestor inyecta los datos procesados en la base de datos **SQLite local (`ingama.db`)**. Esto elimina el problema de la lentitud: el dashboard no consulta a internet cada vez que se hace clic en un lote; en su lugar, consulta instantáneamente este almacén local.
4.  **El Servidor y la Interfaz (FastAPI + Frontend):** Cuando el auditor ingresa con su contraseña segura, el servidor de **FastAPI** lee los datos de SQLite y los envía de inmediato a la pantalla del usuario en formato JSON. El motor visual (HTML, CSS y Chart.js) se encarga de renderizar al instante las **3 sub-pestañas** de navegación y los **14 gráficos interactivos** fieles al diseño del Excel original de planta.

---

## 3. Principales Ventajas Técnicas y de Inocuidad FSSC 22000

*   **Velocidad de Respuesta Absoluta:** La carga de históricos de lotes extensos pasa de tomar más de 10 segundos en la nube a mostrarse en **milisegundos** gracias a la base de datos local SQLite.
*   **Preparación Inmediata para Auditorías:** Muestra de golpe una organización impecable alineada con los requisitos v6 de inocuidad alimentaria (PCC/PPRO, Prerrequisitos PPR-11/12, Defensa y Fraude alimentario, CAPA, etc.).
*   **Visualización Dinámica por Lote:** Al cambiar de lote en la barra lateral, todos los **14 micro-gráficos específicos** de la pantalla de Control Room (humedad en cilindros, doble lona, broken de recorte, peso neto, etc.) se redibujan al instante de forma reactiva.
*   **Modo de Datos Reales Protegido:** El sistema respeta de manera rigurosa los datos originales de la planta. Si no hay datos, se marca claramente como `N/A` (Sin Datos), manteniendo la honestidad y veracidad del SGIA exigida por los esquemas de certificación internacionales.
