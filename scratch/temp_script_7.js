
(function initSplash(){
  var splash=document.getElementById('splash');
  var loadEl=document.getElementById('splash-loading');
  function hide(){if(splash){splash.classList.add('hide');setTimeout(function(){if(splash.parentNode)splash.parentNode.removeChild(splash);if(loadEl&&loadEl.parentNode)loadEl.parentNode.removeChild(loadEl);},500);}}
  if(loadEl)loadEl.textContent='Cargando Chart.js…';
  var check=function(){
    if(typeof Chart!=='undefined'){if(loadEl)loadEl.textContent='Renderizando dashboard…';setTimeout(hide,300);}
    else{setTimeout(check,100);}
  };
  check();
  window.addEventListener('error',function(e){
    var d=document.getElementById('splash-err');
    if(!d){d=document.createElement('div');d.id='splash-err';d.style.cssText='position:fixed;bottom:40px;left:12px;right:12px;font:12px/1.4 ui-monospace,monospace;background:#2a1215;color:#ff8a80;padding:10px 14px;border-radius:8px;border:1px solid #5c2b2e;z-index:99999;white-space:pre-wrap;max-height:40vh;overflow:auto';document.body.appendChild(d);}
    d.textContent=(d.textContent||'')+'[error] '+(e.message||e.type||'unknown')+'\n';
  });
})();
window.AGGREGATES_BY_TAB_GENERATED = {
  "RG 01-CV": {
    "RC.CC.01": {
      "muestras": 1,
      "controles": {
        "% Ombligo (Lona)": {
          "valor": 1.53,
          "hist": [
            1.32,
            1.29,
            1.22,
            1.13,
            1.53
          ],
          "labels": [
            "1/7/2026",
            "1/9/2026",
            "1/12/2026",
            "1/13/2026",
            "1/15/2026"
          ]
        },
        "% Podrida (Lona)": {
          "valor": 2.21,
          "hist": [
            2.26,
            2.49,
            2.33,
            2.22,
            2.21
          ],
          "labels": [
            "1/7/2026",
            "1/9/2026",
            "1/12/2026",
            "1/13/2026",
            "1/15/2026"
          ]
        }
      }
    },
    "RC.CC.1.1": {
      "muestras": 1,
      "controles": {
        "% Corte Chias": {
          "valor": 3.0,
          "hist": [
            6.0,
            6.0,
            2.0,
            6.0,
            5.0,
            2.0,
            6.0,
            3.0
          ],
          "labels": [
            "6-12-25",
            "6-12-25",
            "6-12-25",
            "10-12-25",
            "10-12-25",
            "10-12-25",
            "11-12-25",
            "11-12-25"
          ]
        }
      }
    },
    "RC.CC.02": {
      "muestras": 8,
      "controles": {
        "% Chias Lona 1": {
          "valor": 1.98,
          "hist": [
            1.71,
            1.88,
            1.68,
            2.14,
            2.02,
            2.2,
            2.48,
            1.76
          ]
        },
        "% Pedazos Lona 1": {
          "valor": 5.21,
          "hist": [
            4.85,
            5.67,
            4.56,
            4.55,
            5.62,
            5.36,
            5.44,
            5.6
          ]
        },
        "% Primera Banadera": {
          "valor": 84.36,
          "hist": [
            84.47,
            83.04,
            80.98,
            84.03,
            86.38,
            85.85,
            83.94,
            86.19
          ]
        }
      }
    },
    "RC.CC.04": {
      "muestras": 8,
      "controles": {
        "% Chias": {
          "valor": 6.17,
          "hist": [
            6.85,
            12.7,
            5.53,
            5.53,
            3.48,
            4.47,
            4.65,
            6.15
          ]
        },
        "% Dannadas": {
          "valor": 8.36,
          "hist": [
            5.72,
            15.48,
            7.17,
            9.35,
            6.95,
            8.9,
            5.88,
            7.43
          ]
        },
        "% Severamente Dannadas": {
          "valor": 6.65,
          "hist": [
            6.85,
            15.0,
            6.6,
            6.03,
            3.48,
            4.47,
            4.65,
            6.15
          ]
        }
      }
    },
    "RC.CC.05": {
      "muestras": 8,
      "controles": {
        "% Danadas": {
          "valor": 1.39,
          "hist": [
            1.36,
            1.3,
            1.47,
            1.58,
            1.54,
            1.47,
            1.21,
            1.18
          ]
        },
        "% Sev. Danadas": {
          "valor": 0.97,
          "hist": [
            1.02,
            0.98,
            0.97,
            0.85,
            1.14,
            1.04,
            0.84,
            0.94
          ]
        },
        "Mat. Extranos": {
          "valor": "AUSENTE"
        }
      }
    },
    "RC.CC.06": {
      "muestras": 1,
      "controles": {
        "Cajas Reembazadas (Promedio)": {
          "valor": 1.56,
          "hist": [
            3.0,
            1.0,
            2.0,
            1.0,
            1.0,
            1.0,
            3.0,
            1.0,
            1.0,
            1.0,
            2.0,
            3.0,
            1.0,
            2.0,
            1.0,
            1.0
          ],
          "labels": [
            "17/1/2026 IA-001",
            "21/1/2026 IA-001",
            "21/1/2026 IA-001",
            "22/1/2026 IA-001",
            "22/1/2026 IA-012",
            "22/1/2026 IA-014",
            "22/1/2026 IA-001",
            "22/1/2026 IA-011",
            "23/1/2026 IA-013",
            "23/1/2026 IA-012",
            "28/1/2026 IA-011",
            "29/1/2026 IA-011",
            "29/1/2026 IA-012",
            "29/1/2026 IA-013",
            "30/1/2026 IA-001",
            "30/1/2026 IA-013"
          ]
        },
        "Estado Reemplazo": {
          "valor": "CONTROLADO"
        }
      }
    },
    "RC.CC.07": {
      "muestras": 11,
      "controles": {
        "Acero Inox 4mm": {
          "valor": "ATRAPA ok"
        },
        "Cajas Almendra 1ra": {
          "valor": 106.64,
          "hist": [
            75,
            114,
            147,
            95,
            90,
            118,
            136,
            98,
            71,
            141,
            88
          ]
        },
        "Cajas Almendra 2da": {
          "valor": 64.18,
          "hist": [
            1,
            6,
            11,
            7,
            7,
            13,
            13,
            11,
            180,
            293,
            164
          ]
        },
        "Ferroso Fe 3mm": {
          "valor": "ATRAPA ok"
        },
        "No Ferroso 3.5mm": {
          "valor": "ATRAPA ok"
        },
        "Pasajes Verificados": {
          "valor": 3.55,
          "hist": [
            2,
            2,
            2,
            2,
            2,
            2,
            3,
            3,
            6,
            8,
            7
          ]
        },
        "Ultima Fecha Registro": {
          "valor": "13-03-2026"
        }
      }
    },
    "RC.CC.08": {
      "muestras": 1,
      "controles": {
        "Alambre 1.5cm": {
          "valor": "DETECTADO"
        },
        "Clavos/Clips": {
          "valor": "DETECTADO"
        },
        "Pase Patrones Pre OK": {
          "valor": 8.0,
          "hist": [
            8
          ]
        },
        "Pernos 2cm": {
          "valor": "DETECTADO"
        },
        "Ultima Fecha Registro": {
          "valor": "10-10-2026"
        }
      }
    },
    "RC.CC.09": {
      "muestras": 1,
      "controles": {
        "Aflatoxina B1": {
          "valor": null
        },
        "E. coli": {
          "valor": "AUSENTE"
        },
        "Humedad": {
          "valor": 3.2,
          "hist": [
            3.2
          ]
        },
        "Salmonella": {
          "valor": "AUSENTE"
        },
        "Total Aflatoxinas": {
          "valor": 0.9,
          "hist": [
            0.9
          ]
        },
        "Total Bacterias": {
          "valor": 2000.0,
          "hist": [
            2000.0
          ]
        }
      }
    },
    "RC.CC.11": {
      "muestras": 8,
      "controles": {
        "% Podrida Broken N": {
          "valor": 0.52,
          "hist": [
            0.4,
            0.67,
            0.25,
            0.53,
            0.45,
            0.67,
            0.72,
            0.47
          ]
        },
        "Chias Broken": {
          "valor": 0.06,
          "hist": [
            0.0,
            0.04,
            0.17,
            0.0,
            0.1,
            0.03,
            0.0,
            0.17
          ]
        },
        "Mat. Extranos": {
          "valor": "AUSENTE"
        },
        "Punto Cafe": {
          "valor": 0.0,
          "hist": [
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0
          ]
        }
      }
    },
    "RC.CC.13": {
      "muestras": 8,
      "controles": {
        "Cumple": {
          "valor": "SI"
        },
        "Peso Neto (kg)": {
          "valor": 19.96,
          "hist": [
            19.96,
            19.96,
            19.96,
            19.96,
            19.96,
            19.96,
            19.96,
            19.96
          ]
        },
        "Tara Promedio (kg)": {
          "valor": 0.68,
          "hist": [
            0.68,
            0.68,
            0.68,
            0.68,
            0.68,
            0.68,
            0.68,
            0.68
          ]
        }
      }
    },
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 24.4,
          "hist": [
            24.5,
            24.5,
            24.5,
            24.1,
            24.1,
            24.1,
            24.7,
            24.7
          ],
          "labels": [
            "6/12/2025",
            "6/12/2025",
            "6/12/2025",
            "10/12/2025",
            "10/12/2025",
            "10/12/2025",
            "11/12/2025",
            "11/12/2025"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": 23.0,
          "hist": [
            24.4,
            23.8,
            23.2,
            23.0
          ],
          "labels": [
            "15/12/2025",
            "22/12/2025",
            "29/12/2025",
            "03-01-26"
          ]
        },
        "Ultima Salida a Proceso": {
          "valor": "03-01-26"
        }
      }
    },
    "RC.CC.17": {
      "muestras": 1,
      "controles": {
        "% Corte (max aceptable)": {
          "valor": 4.53,
          "hist": [
            4.0,
            4.0,
            4.0,
            4.0,
            5.0,
            5.0,
            5.0,
            2.0,
            2.0,
            5.0,
            5.0,
            3.0,
            3.0,
            9.0,
            9.0,
            4.0,
            4.0
          ],
          "labels": [
            "13-1-26 P1",
            "13-1-26 P1",
            "14-1-26 P2",
            "14-1-26 P2",
            "17-1-26 P3",
            "17-1-26 P3",
            "17-1-26 P3",
            "19-1-26 P4",
            "19-1-26 P4",
            "20-1-26 P5",
            "20-1-26 P5",
            "22-1-26 P6",
            "22-1-26 P6",
            "24-1-26 P7",
            "24-1-26 P7",
            "26-1-26 P8",
            "26-1-26 P8"
          ]
        },
        "Manometro Autoclave": {
          "valor": 4.0,
          "hist": [
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0
          ],
          "labels": [
            "13-1-26 P1",
            "13-1-26 P1",
            "14-1-26 P2",
            "14-1-26 P2",
            "17-1-26 P3",
            "17-1-26 P3",
            "17-1-26 P3",
            "19-1-26 P4",
            "19-1-26 P4",
            "20-1-26 P5",
            "20-1-26 P5",
            "22-1-26 P6",
            "22-1-26 P6",
            "24-1-26 P7",
            "24-1-26 P7",
            "26-1-26 P8",
            "26-1-26 P8"
          ]
        },
        "Manometro Distribuidor": {
          "valor": 7.0,
          "hist": [
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0
          ],
          "labels": [
            "13-1-26 P1",
            "13-1-26 P1",
            "14-1-26 P2",
            "14-1-26 P2",
            "17-1-26 P3",
            "17-1-26 P3",
            "17-1-26 P3",
            "19-1-26 P4",
            "19-1-26 P4",
            "20-1-26 P5",
            "20-1-26 P5",
            "22-1-26 P6",
            "22-1-26 P6",
            "24-1-26 P7",
            "24-1-26 P7",
            "26-1-26 P8",
            "26-1-26 P8"
          ]
        }
      }
    }
  },
  "RG 02-CV": {
    "RC.CC.01": {
      "muestras": 1,
      "controles": {
        "% Ombligo (Lona)": {
          "valor": 1.26,
          "hist": [
            1.5,
            1.36,
            1.46,
            1.26
          ],
          "labels": [
            "1/16/2026",
            "1/17/2026",
            "1/19/2026",
            "1/20/2026"
          ]
        },
        "% Podrida (Lona)": {
          "valor": 1.85,
          "hist": [
            2.04,
            2.43,
            2.03,
            1.85
          ],
          "labels": [
            "1/16/2026",
            "1/17/2026",
            "1/19/2026",
            "1/20/2026"
          ]
        }
      }
    },
    "RC.CC.1.1": {
      "muestras": 1,
      "controles": {
        "% Corte Chias": {
          "valor": 2.5,
          "hist": [
            6.0,
            5.0,
            4.0,
            3.5,
            5.0,
            2.5,
            2.5
          ],
          "labels": [
            "23-12-25",
            "23-12-25",
            "23-12-25",
            "23-12-25",
            "24-12-25",
            "24-12-25",
            "24-12-25"
          ]
        }
      }
    },
    "RC.CC.02": {
      "muestras": 6,
      "controles": {
        "% Chias Lona 1": {
          "valor": 1.85,
          "hist": [
            1.59,
            1.8,
            1.9,
            1.83,
            1.83,
            2.17
          ]
        },
        "% Pedazos Lona 1": {
          "valor": 4.73,
          "hist": [
            3.76,
            4.46,
            4.77,
            5.22,
            5.02,
            5.18
          ]
        },
        "% Primera Banadera": {
          "valor": 88.95,
          "hist": [
            91.84,
            89.04,
            88.45,
            88.09,
            88.44,
            87.85
          ]
        }
      }
    },
    "RC.CC.04": {
      "muestras": 6,
      "controles": {
        "% Chias": {
          "valor": 5.37,
          "hist": [
            7.5,
            6.5,
            4.95,
            3.67,
            4.8,
            4.8
          ]
        },
        "% Dannadas": {
          "valor": 11.27,
          "hist": [
            17.3,
            11.25,
            15.65,
            10.67,
            6.3,
            6.45
          ]
        },
        "% Severamente Dannadas": {
          "valor": 6.08,
          "hist": [
            9.7,
            7.5,
            4.95,
            4.0,
            4.8,
            5.5
          ]
        }
      }
    },
    "RC.CC.05": {
      "muestras": 6,
      "controles": {
        "% Danadas": {
          "valor": 1.59,
          "hist": [
            1.6,
            1.55,
            1.61
          ]
        },
        "% Sev. Danadas": {
          "valor": 0.56,
          "hist": [
            0.41,
            0.51,
            0.75
          ]
        },
        "Mat. Extranos": {
          "valor": "AUSENTE"
        }
      }
    },
    "RC.CC.06": {
      "muestras": 1,
      "controles": {
        "Cajas Reembazadas (Promedio)": {
          "valor": 1.68,
          "hist": [
            1.0,
            4.0,
            1.0,
            2.0,
            1.0,
            2.0,
            1.0,
            1.0,
            1.0,
            4.0,
            1.0,
            2.0,
            2.0,
            1.0,
            2.0,
            1.0,
            1.0,
            2.0,
            2.0,
            3.0,
            2.0,
            1.0,
            2.0,
            1.0,
            2.0,
            1.0,
            2.0,
            1.0
          ],
          "labels": [
            "2/2/2026 IA-002",
            "2/2/2026 IA-002",
            "2/2/2026 IA-011",
            "2/2/2026 IA-013",
            "2/2/2026 IA-014",
            "9/2/2026 IA-002",
            "9/2/2026 IA-012",
            "9/2/2026 IA-013",
            "9/2/2026 IA-014",
            "11/2/2026 IA-002",
            "11/2/2026 IA-011",
            "11/2/2026 IA-012",
            "11/2/2026 IA-013",
            "11/2/2026 IA-014",
            "12/2/2026 IA-002",
            "12/2/2026 IA-011",
            "12/2/2026 IA-013",
            "12/2/2026 IA-014",
            "13/2/2026 IA-002",
            "13/2/2026 IA-011",
            "13/2/2026 IA-012",
            "13/2/2026 IA-013",
            "13/2/2026 IA-014",
            "16/2/2026 IA-002",
            "16/2/2026 IA-002",
            "16/2/2026 IA-012",
            "16/2/2026 IA-013",
            "16/2/2026 IA-014"
          ]
        },
        "Estado Reemplazo": {
          "valor": "CONTROLADO"
        }
      }
    },
    "RC.CC.07": {
      "muestras": 6,
      "controles": {
        "Acero Inox 4mm": {
          "valor": "ATRAPA ok"
        },
        "Cajas Almendra 1ra": {
          "valor": 128.5,
          "hist": [
            135,
            134,
            128,
            134,
            80,
            160
          ]
        },
        "Cajas Almendra 2da": {
          "valor": 13.17,
          "hist": [
            14,
            10,
            14,
            10,
            22,
            9
          ]
        },
        "Ferroso Fe 3mm": {
          "valor": "ATRAPA ok"
        },
        "No Ferroso 3.5mm": {
          "valor": "ATRAPA ok"
        },
        "Pasajes Verificados": {
          "valor": 3.0,
          "hist": [
            3,
            3,
            3,
            3,
            3,
            3
          ]
        },
        "Ultima Fecha Registro": {
          "valor": "14-02-2026"
        }
      }
    },
    "RC.CC.08": {
      "muestras": 1,
      "controles": {
        "Alambre 1.5cm": {
          "valor": "DETECTADO"
        },
        "Clavos/Clips": {
          "valor": "DETECTADO"
        },
        "Pase Patrones Pre OK": {
          "valor": 8.0,
          "hist": [
            8
          ]
        },
        "Pernos 2cm": {
          "valor": "DETECTADO"
        },
        "Ultima Fecha Registro": {
          "valor": "10-10-2026"
        }
      }
    },
    "RC.CC.09": {
      "muestras": 1,
      "controles": {
        "Aflatoxina B1": {
          "valor": null
        },
        "E. coli": {
          "valor": "AUSENTE"
        },
        "Humedad": {
          "valor": null
        },
        "Salmonella": {
          "valor": "AUSENTE"
        },
        "Total Aflatoxinas": {
          "valor": null
        },
        "Total Bacterias": {
          "valor": null
        }
      }
    },
    "RC.CC.11": {
      "muestras": 6,
      "controles": {
        "% Podrida Broken N": {
          "valor": 0.14,
          "hist": [
            0.33,
            0.15,
            0.1,
            0.05,
            0.05,
            0.17
          ]
        },
        "Chias Broken": {
          "valor": 0.01,
          "hist": [
            0.03,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0
          ]
        },
        "Mat. Extranos": {
          "valor": "AUSENTE"
        },
        "Punto Cafe": {
          "valor": 0.0,
          "hist": [
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0
          ]
        }
      }
    },
    "RC.CC.13": {
      "muestras": 6,
      "controles": {
        "Cumple": {
          "valor": "SI"
        },
        "Peso Neto (kg)": {
          "valor": 19.96,
          "hist": [
            19.96,
            19.96,
            19.96,
            19.96,
            19.96,
            19.96
          ]
        },
        "Tara Promedio (kg)": {
          "valor": 0.68,
          "hist": [
            0.68,
            0.68,
            0.68,
            0.68,
            0.68,
            0.68
          ]
        }
      }
    },
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 26.71,
          "hist": [
            26.8,
            26.8,
            26.8,
            26.8,
            26.6,
            26.6,
            26.6
          ],
          "labels": [
            "23/12/2025",
            "23/12/2025",
            "23/12/2025",
            "23/12/2025",
            "24/12/2025",
            "24/12/2025",
            "24/12/2025"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": 25.0,
          "hist": [
            26.5,
            26.1,
            25.0
          ],
          "labels": [
            "26/12/2025",
            "31/12/2025",
            "6/1/2026"
          ]
        },
        "Ultima Salida a Proceso": {
          "valor": "SIN FECHA"
        }
      }
    },
    "RC.CC.17": {
      "muestras": 1,
      "controles": {
        "% Corte (max aceptable)": {
          "valor": 5.44,
          "hist": [
            4.0,
            4.0,
            6.0,
            6.0,
            6.0,
            4.0,
            4.0,
            4.0,
            5.0,
            5.0,
            5.0,
            8.0,
            8.0,
            6.0,
            6.0,
            6.0
          ],
          "labels": [
            "28-1-26 P9",
            "28-1-26 P9",
            "30-1-26 P10",
            "30-1-26 P10",
            "30-1-26 P10",
            "7-2-26 P11",
            "7-2-26 P11",
            "7-2-26 P11",
            "9-2-26 P12",
            "9-2-26 P12",
            "9-2-26 P12",
            "10-2-26 P13",
            "10-2-26 P13",
            "11-2-26 P14",
            "11-2-26 P14",
            "11-2-26 P14"
          ]
        },
        "Manometro Autoclave": {
          "valor": 4.0,
          "hist": [
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0
          ],
          "labels": [
            "28-1-26 P9",
            "28-1-26 P9",
            "30-1-26 P10",
            "30-1-26 P10",
            "30-1-26 P10",
            "7-2-26 P11",
            "7-2-26 P11",
            "7-2-26 P11",
            "9-2-26 P12",
            "9-2-26 P12",
            "9-2-26 P12",
            "10-2-26 P13",
            "10-2-26 P13",
            "11-2-26 P14",
            "11-2-26 P14",
            "11-2-26 P14"
          ]
        },
        "Manometro Distribuidor": {
          "valor": 7.0,
          "hist": [
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0
          ],
          "labels": [
            "28-1-26 P9",
            "28-1-26 P9",
            "30-1-26 P10",
            "30-1-26 P10",
            "30-1-26 P10",
            "7-2-26 P11",
            "7-2-26 P11",
            "7-2-26 P11",
            "9-2-26 P12",
            "9-2-26 P12",
            "9-2-26 P12",
            "10-2-26 P13",
            "10-2-26 P13",
            "11-2-26 P14",
            "11-2-26 P14",
            "11-2-26 P14"
          ]
        }
      }
    }
  },
  "BSI 01": {
    "RC.CC.01": {
      "muestras": 1,
      "controles": {
        "% Ombligo (Lona)": {
          "valor": 1.57,
          "hist": [
            1.79,
            1.65,
            1.58,
            1.57
          ],
          "labels": [
            "1/23/2026",
            "1/24/2026",
            "1/26/2026",
            "1/27/2026"
          ]
        },
        "% Podrida (Lona)": {
          "valor": 2.25,
          "hist": [
            2.34,
            2.21,
            2.53,
            2.25
          ],
          "labels": [
            "1/23/2026",
            "1/24/2026",
            "1/26/2026",
            "1/27/2026"
          ]
        }
      }
    },
    "RC.CC.1.1": {
      "muestras": 1,
      "controles": {
        "% Corte Chias": {
          "valor": 6.0,
          "hist": [
            3.0,
            4.0,
            5.0,
            3.0,
            8.0,
            3.0,
            6.0
          ],
          "labels": [
            "16-1-26",
            "16-1-26",
            "16-1-26",
            "16-1-26",
            "16-1-26",
            "16-1-26",
            "16-1-26"
          ]
        }
      }
    },
    "RC.CC.02": {
      "muestras": 7,
      "controles": {
        "% Chias Lona 1": {
          "valor": 2.06,
          "hist": [
            1.93,
            2.04,
            2.02,
            2.18,
            2.17,
            2.03,
            2.08
          ]
        },
        "% Pedazos Lona 1": {
          "valor": 5.13,
          "hist": [
            5.19,
            5.18,
            5.25,
            5.03,
            5.12,
            4.96,
            5.15
          ]
        },
        "% Primera Banadera": {
          "valor": 88.24,
          "hist": [
            88.3,
            88.01,
            87.96,
            88.24,
            88.23,
            88.7,
            88.22
          ]
        }
      }
    },
    "RC.CC.04": {
      "muestras": 7,
      "controles": {
        "% Chias": {
          "valor": 4.72,
          "hist": [
            4.0,
            3.3,
            3.5,
            5.97,
            6.3,
            6.0,
            4.0
          ]
        },
        "% Dannadas": {
          "valor": 10.06,
          "hist": [
            12.0,
            9.35,
            9.95,
            10.77,
            9.2,
            6.87,
            12.3
          ]
        },
        "% Severamente Dannadas": {
          "valor": 5.18,
          "hist": [
            4.0,
            3.3,
            3.5,
            5.97,
            9.8,
            6.67,
            3.0
          ]
        }
      }
    },
    "RC.CC.05": {
      "muestras": 7,
      "controles": {
        "% Danadas": {
          "valor": 1.65,
          "hist": [
            1.65
          ]
        },
        "% Sev. Danadas": {
          "valor": 0.45,
          "hist": [
            0.45
          ]
        },
        "Mat. Extranos": {
          "valor": "AUSENTE"
        }
      }
    },
    "RC.CC.06": {
      "muestras": 1,
      "controles": {
        "Cajas Reembazadas (Promedio)": {
          "valor": 1.91,
          "hist": [
            1.0,
            2.0,
            1.0,
            5.0,
            1.0,
            2.0,
            3.0,
            1.0,
            1.0,
            3.0,
            2.0,
            1.0,
            2.0,
            2.0,
            1.0,
            4.0,
            2.0,
            1.0,
            2.0,
            1.0,
            2.0,
            1.0,
            3.0
          ],
          "labels": [
            "20/2/2026 IA-022",
            "20/2/2026 IA-023",
            "21/2/2026 IA-022",
            "21/2/2026 IA-023",
            "21/2/2026 IA-014",
            "23/2/2026 IA-022",
            "23/2/2026 IA-023",
            "23/2/2026 IA-014",
            "25/2/2026 IA-003",
            "25/2/2026 IA-003",
            "25/2/2026 IA-023",
            "25/2/2026 IA-014",
            "26/2/2026 IA-003",
            "26/2/2026 IA-023",
            "26/2/2026 IA-014",
            "27/2/2026 IA-003",
            "27/2/2026 IA-003",
            "27/2/2026 IA-022",
            "27/2/2026 IA-023",
            "27/2/2026 IA-014",
            "28/3/2026 IA-003",
            "28/3/2026 IA-022",
            "28/3/2026 IA-023"
          ]
        },
        "Estado Reemplazo": {
          "valor": "CONTROLADO"
        }
      }
    },
    "RC.CC.07": {
      "muestras": 7,
      "controles": {
        "Acero Inox 4mm": {
          "valor": "ATRAPA ok"
        },
        "Cajas Almendra 1ra": {
          "valor": 114.43,
          "hist": [
            119,
            100,
            89,
            171,
            84,
            109,
            129
          ]
        },
        "Cajas Almendra 2da": {
          "valor": 14.29,
          "hist": [
            13,
            12,
            17,
            9,
            11,
            14,
            24
          ]
        },
        "Ferroso Fe 3mm": {
          "valor": "ATRAPA ok"
        },
        "No Ferroso 3.5mm": {
          "valor": "ATRAPA ok"
        },
        "Pasajes Verificados": {
          "valor": 2.86,
          "hist": [
            3,
            3,
            3,
            3,
            2,
            3,
            3
          ]
        },
        "Ultima Fecha Registro": {
          "valor": "28-02-2026"
        }
      }
    },
    "RC.CC.08": {
      "muestras": 1,
      "controles": {
        "Alambre 1.5cm": {
          "valor": "DETECTADO"
        },
        "Clavos/Clips": {
          "valor": "DETECTADO"
        },
        "Pase Patrones Pre OK": {
          "valor": 8.0,
          "hist": [
            8
          ]
        },
        "Pernos 2cm": {
          "valor": "DETECTADO"
        },
        "Ultima Fecha Registro": {
          "valor": "10-10-2026"
        }
      }
    },
    "RC.CC.09": {
      "muestras": 1,
      "controles": {
        "Aflatoxina B1": {
          "valor": null
        },
        "E. coli": {
          "valor": "AUSENTE"
        },
        "Humedad": {
          "valor": null
        },
        "Salmonella": {
          "valor": "AUSENTE"
        },
        "Total Aflatoxinas": {
          "valor": null
        },
        "Total Bacterias": {
          "valor": null
        }
      }
    },
    "RC.CC.11": {
      "muestras": 7,
      "controles": {
        "% Podrida Broken N": {
          "valor": 0.15,
          "hist": [
            0.12,
            0.11,
            0.11,
            0.17,
            0.19,
            0.18,
            0.19
          ]
        },
        "Chias Broken": {
          "valor": 0.07,
          "hist": [
            0.06,
            0.03,
            0.04,
            0.08,
            0.07,
            0.11,
            0.1
          ]
        },
        "Mat. Extranos": {
          "valor": "AUSENTE"
        },
        "Punto Cafe": {
          "valor": 0.0,
          "hist": [
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0
          ]
        }
      }
    },
    "RC.CC.13": {
      "muestras": 3,
      "controles": {
        "Cumple": {
          "valor": "SI"
        },
        "Peso Neto (kg)": {
          "valor": 19.96,
          "hist": [
            19.96,
            19.96,
            19.96
          ]
        },
        "Tara Promedio (kg)": {
          "valor": 0.68,
          "hist": [
            0.68,
            0.68,
            0.68
          ]
        }
      }
    },
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 28.7,
          "hist": [
            28.7
          ],
          "labels": [
            "16/1/2026"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": null
        },
        "Ultima Salida a Proceso": {
          "valor": "SIN FECHA"
        }
      }
    },
    "RC.CC.17": {
      "muestras": 1,
      "controles": {
        "% Corte (max aceptable)": {
          "valor": 4.35,
          "hist": [
            4.0,
            4.0,
            6.0,
            6.0,
            6.0,
            6.0,
            6.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            3.0,
            3.0,
            3.0,
            3.0
          ],
          "labels": [
            "12-2-26 P15",
            "12-2-26 P15",
            "16-2-26 P16",
            "16-2-26 P16",
            "18-2-26 P17",
            "18-2-26 P17",
            "18-2-26 P17",
            "19-2-26 P18",
            "19-2-26 P18",
            "19-2-26 P18",
            "19-2-26 P19",
            "21-2-26 P19",
            "21-2-26 P20",
            "23-2-26 P20",
            "23-2-26 P21",
            "24-2-26 P21",
            "24-2-26 P21"
          ]
        },
        "Manometro Autoclave": {
          "valor": 4.0,
          "hist": [
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0
          ],
          "labels": [
            "12-2-26 P15",
            "12-2-26 P15",
            "16-2-26 P16",
            "16-2-26 P16",
            "18-2-26 P17",
            "18-2-26 P17",
            "18-2-26 P17",
            "19-2-26 P18",
            "19-2-26 P18",
            "19-2-26 P18",
            "19-2-26 P19",
            "21-2-26 P19",
            "21-2-26 P20",
            "23-2-26 P20",
            "23-2-26 P21",
            "24-2-26 P21",
            "24-2-26 P21"
          ]
        },
        "Manometro Distribuidor": {
          "valor": 7.0,
          "hist": [
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0
          ],
          "labels": [
            "12-2-26 P15",
            "12-2-26 P15",
            "16-2-26 P16",
            "16-2-26 P16",
            "18-2-26 P17",
            "18-2-26 P17",
            "18-2-26 P17",
            "19-2-26 P18",
            "19-2-26 P18",
            "19-2-26 P18",
            "19-2-26 P19",
            "21-2-26 P19",
            "21-2-26 P20",
            "23-2-26 P20",
            "23-2-26 P21",
            "24-2-26 P21",
            "24-2-26 P21"
          ]
        }
      }
    }
  },
  "DA 01-CV": {
    "RC.CC.01": {
      "muestras": 1,
      "controles": {
        "% Ombligo (Lona)": {
          "valor": 1.57,
          "hist": [
            1.56,
            1.67,
            1.42,
            1.57
          ],
          "labels": [
            "1/28/2026",
            "1/29/2026",
            "1/31/2026",
            "2/2/2026"
          ]
        },
        "% Podrida (Lona)": {
          "valor": 2.2,
          "hist": [
            2.42,
            2.67,
            2.54,
            2.2
          ],
          "labels": [
            "1/28/2026",
            "1/29/2026",
            "1/31/2026",
            "2/2/2026"
          ]
        }
      }
    },
    "RC.CC.1.1": {
      "muestras": 1,
      "controles": {
        "% Corte Chias": {
          "valor": 9.0,
          "hist": [
            6.0,
            4.0,
            6.0,
            7.0,
            3.0,
            4.0,
            9.0
          ],
          "labels": [
            "10-1-26",
            "10-1-26",
            "10-1-26",
            "10-1-26",
            "10-1-26",
            "10-1-26",
            "10-1-26"
          ]
        }
      }
    },
    "RC.CC.02": {
      "muestras": 7,
      "controles": {
        "% Chias Lona 1": {
          "valor": 2.11,
          "hist": [
            1.78,
            1.87,
            2.56,
            2.01,
            2.37,
            2.15,
            2.06
          ]
        },
        "% Pedazos Lona 1": {
          "valor": 4.83,
          "hist": [
            3.67,
            4.93,
            5.64,
            4.8,
            5.03,
            4.91,
            4.8
          ]
        },
        "% Primera Banadera": {
          "valor": 88.54,
          "hist": [
            91.06,
            88.87,
            87.21,
            88.62,
            87.87,
            87.7,
            88.46
          ]
        }
      }
    },
    "RC.CC.04": {
      "muestras": 7,
      "controles": {
        "% Chias": {
          "valor": 5.9,
          "hist": [
            5.1,
            5.17,
            3.85,
            5.9,
            8.32,
            4.8,
            8.17
          ]
        },
        "% Dannadas": {
          "valor": 7.34,
          "hist": [
            8.32,
            5.93,
            3.38,
            7.1,
            8.93,
            7.38,
            10.33
          ]
        },
        "% Severamente Dannadas": {
          "valor": 5.9,
          "hist": [
            5.1,
            5.17,
            3.85,
            5.9,
            8.32,
            4.8,
            8.17
          ]
        }
      }
    },
    "RC.CC.05": {
      "muestras": 3,
      "controles": {
        "% Danadas": {
          "valor": 1.29,
          "hist": [
            0.96,
            1.41,
            1.49
          ]
        },
        "% Sev. Danadas": {
          "valor": 0.58,
          "hist": [
            0.7,
            0.46,
            0.57
          ]
        },
        "Mat. Extranos": {
          "valor": "AUSENTE"
        }
      }
    },
    "RC.CC.06": {
      "muestras": 1,
      "controles": {
        "Cajas Reembazadas (Promedio)": {
          "valor": 2.92,
          "hist": [
            2.0,
            6.0,
            1.0,
            2.0,
            1.0,
            1.0,
            1.0,
            1.0,
            6.0,
            5.0,
            5.0,
            1.0,
            4.0,
            3.0,
            1.0,
            1.0,
            3.0,
            1.0,
            5.0,
            1.0,
            5.0,
            5.0,
            6.0,
            3.0,
            3.0
          ],
          "labels": [
            "4/3/2026 IA-004",
            "4/3/2026 IA-014",
            "5/3/2026 IA-004",
            "5/3/2026 IA-004",
            "5/3/2026 IA-012",
            "6/3/2026 IA-004",
            "6/3/2026 IA-004",
            "6/3/2026 IA-012",
            "6/3/2026 IA-014",
            "9/3/2026 IA-004",
            "9/3/2026 IA-012",
            "9/3/2026 IA-014",
            "11/3/2026 IA-004",
            "11/3/2026 IA-004",
            "11/3/2026 IA-012",
            "11/3/2026 IA-014",
            "12/3/2026 IA-004",
            "12/3/2026 IA-004",
            "12/3/2026 IA-012",
            "12/3/2026 IA-013",
            "12/3/2026 IA-014",
            "13/3/2026 IA-004",
            "13/3/2026 IA-012",
            "13/3/2026 IA-013",
            "13/3/2026 IA-014"
          ]
        },
        "Estado Reemplazo": {
          "valor": "CONTROLADO"
        }
      }
    },
    "RC.CC.08": {
      "muestras": 1,
      "controles": {
        "Alambre 1.5cm": {
          "valor": "DETECTADO"
        },
        "Clavos/Clips": {
          "valor": "DETECTADO"
        },
        "Pase Patrones Pre OK": {
          "valor": 8.0,
          "hist": [
            8
          ]
        },
        "Pernos 2cm": {
          "valor": "DETECTADO"
        },
        "Ultima Fecha Registro": {
          "valor": "10-10-2026"
        }
      }
    },
    "RC.CC.09": {
      "muestras": 1,
      "controles": {
        "Aflatoxina B1": {
          "valor": null
        },
        "E. coli": {
          "valor": "AUSENTE"
        },
        "Humedad": {
          "valor": null
        },
        "Salmonella": {
          "valor": "AUSENTE"
        },
        "Total Aflatoxinas": {
          "valor": null
        },
        "Total Bacterias": {
          "valor": null
        }
      }
    },
    "RC.CC.11": {
      "muestras": 1,
      "controles": {
        "% Podrida Broken N": {
          "valor": null
        },
        "Chias Broken": {
          "valor": 0.67,
          "hist": [
            0.67
          ]
        },
        "Mat. Extranos": {
          "valor": "AUSENTE"
        },
        "Punto Cafe": {
          "valor": 0.0,
          "hist": [
            0.0
          ]
        }
      }
    },
    "RC.CC.13": {
      "muestras": 4,
      "controles": {
        "Cumple": {
          "valor": "SI"
        },
        "Peso Neto (kg)": {
          "valor": null
        },
        "Tara Promedio (kg)": {
          "valor": null
        }
      }
    },
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 28.4,
          "hist": [
            28.4
          ],
          "labels": [
            "10/1/2026"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": null
        },
        "Ultima Salida a Proceso": {
          "valor": "SIN FECHA"
        }
      }
    },
    "RC.CC.17": {
      "muestras": 1,
      "controles": {
        "% Corte (max aceptable)": {
          "valor": 6.07,
          "hist": [
            5.0,
            5.0,
            4.0,
            4.0,
            4.5,
            4.5,
            4.5,
            4.5,
            8.5,
            8.5,
            8.5,
            8.5,
            7.5,
            7.5
          ],
          "labels": [
            "26-2-26 P22",
            "26-2-26 P22",
            "28-2-26 P23",
            "28-2-26 P23",
            "2-3-26 P24",
            "2-3-26 P24",
            "3-3-26 P25",
            "3-3-26 P25",
            "5-3-26 P26",
            "5-3-26 P26",
            "7-3-26 P27",
            "7-3-26 P27",
            "9-3-26 P28",
            "9-3-26 P28"
          ]
        },
        "Manometro Autoclave": {
          "valor": 7.0,
          "hist": [
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0
          ],
          "labels": [
            "26-2-26 P22",
            "26-2-26 P22",
            "28-2-26 P23",
            "28-2-26 P23",
            "2-3-26 P24",
            "2-3-26 P24",
            "3-3-26 P25",
            "3-3-26 P25",
            "5-3-26 P26",
            "5-3-26 P26",
            "7-3-26 P27",
            "7-3-26 P27",
            "9-3-26 P28",
            "9-3-26 P28"
          ]
        },
        "Manometro Distribuidor": {
          "valor": 4.0,
          "hist": [
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0
          ],
          "labels": [
            "26-2-26 P22",
            "26-2-26 P22",
            "28-2-26 P23",
            "28-2-26 P23",
            "2-3-26 P24",
            "2-3-26 P24",
            "3-3-26 P25",
            "3-3-26 P25",
            "5-3-26 P26",
            "5-3-26 P26",
            "7-3-26 P27",
            "7-3-26 P27",
            "9-3-26 P28",
            "9-3-26 P28"
          ]
        }
      }
    }
  },
  "AA 01-26": {
    "RC.CC.01": {
      "muestras": 1,
      "controles": {
        "% Ombligo (Lona)": {
          "valor": 1.5,
          "hist": [
            1.44,
            1.47,
            1.54,
            1.5
          ],
          "labels": [
            "2/4/2026",
            "2/5/2026",
            "2/6/2026",
            "2/9/2026"
          ]
        },
        "% Podrida (Lona)": {
          "valor": 2.47,
          "hist": [
            2.04,
            2.22,
            2.15,
            2.47
          ],
          "labels": [
            "2/4/2026",
            "2/5/2026",
            "2/6/2026",
            "2/9/2026"
          ]
        }
      }
    },
    "RC.CC.1.1": {
      "muestras": 1,
      "controles": {
        "% Corte Chias": {
          "valor": 3.0,
          "hist": [
            4.0,
            4.0,
            5.0,
            7.0,
            6.0,
            8.0,
            3.0
          ],
          "labels": [
            "8-1-26",
            "8-1-26",
            "8-1-26",
            "8-1-26",
            "8-1-26",
            "8-1-26",
            "8-1-26"
          ]
        }
      }
    },
    "RC.CC.02": {
      "muestras": 4,
      "controles": {
        "% Chias Lona 1": {
          "valor": 2.56,
          "hist": [
            2.52,
            2.51,
            2.61,
            2.61
          ]
        },
        "% Pedazos Lona 1": {
          "valor": 4.76,
          "hist": [
            4.78,
            4.52,
            4.87,
            4.87
          ]
        },
        "% Primera Banadera": {
          "valor": 86.6,
          "hist": [
            87.71,
            87.81,
            85.44,
            85.44
          ]
        }
      }
    },
    "RC.CC.06": {
      "muestras": 1,
      "controles": {
        "Cajas Reembazadas (Promedio)": {
          "valor": 2.92,
          "hist": [
            2.0,
            6.0,
            1.0,
            2.0,
            1.0,
            1.0,
            1.0,
            1.0,
            6.0,
            5.0,
            5.0,
            1.0,
            4.0,
            3.0,
            1.0,
            1.0,
            3.0,
            1.0,
            5.0,
            1.0,
            5.0,
            5.0,
            6.0,
            3.0,
            3.0
          ],
          "labels": [
            "4/3/2026 IA-004",
            "4/3/2026 IA-014",
            "5/3/2026 IA-004",
            "5/3/2026 IA-004",
            "5/3/2026 IA-012",
            "6/3/2026 IA-004",
            "6/3/2026 IA-004",
            "6/3/2026 IA-012",
            "6/3/2026 IA-014",
            "9/3/2026 IA-004",
            "9/3/2026 IA-012",
            "9/3/2026 IA-014",
            "11/3/2026 IA-004",
            "11/3/2026 IA-004",
            "11/3/2026 IA-012",
            "11/3/2026 IA-014",
            "12/3/2026 IA-004",
            "12/3/2026 IA-004",
            "12/3/2026 IA-012",
            "12/3/2026 IA-013",
            "12/3/2026 IA-014",
            "13/3/2026 IA-004",
            "13/3/2026 IA-012",
            "13/3/2026 IA-013",
            "13/3/2026 IA-014"
          ]
        },
        "Estado Reemplazo": {
          "valor": "CONTROLADO"
        }
      }
    },
    "RC.CC.08": {
      "muestras": 1,
      "controles": {
        "Alambre 1.5cm": {
          "valor": "DETECTADO"
        },
        "Clavos/Clips": {
          "valor": "DETECTADO"
        },
        "Pase Patrones Pre OK": {
          "valor": 6.0,
          "hist": [
            6
          ]
        },
        "Pernos 2cm": {
          "valor": "DETECTADO"
        },
        "Ultima Fecha Registro": {
          "valor": "10-10-2026"
        }
      }
    },
    "RC.CC.09": {
      "muestras": 1,
      "controles": {
        "Aflatoxina B1": {
          "valor": null
        },
        "E. coli": {
          "valor": "AUSENTE"
        },
        "Humedad": {
          "valor": null
        },
        "Salmonella": {
          "valor": "AUSENTE"
        },
        "Total Aflatoxinas": {
          "valor": null
        },
        "Total Bacterias": {
          "valor": null
        }
      }
    },
    "RC.CC.13": {
      "muestras": 2,
      "controles": {
        "Cumple": {
          "valor": "SI"
        },
        "Peso Neto (kg)": {
          "valor": null
        },
        "Tara Promedio (kg)": {
          "valor": null
        }
      }
    },
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 25.36,
          "hist": [
            25.9,
            25.9,
            25.9,
            24.8,
            24.8,
            24.8,
            25.4,
            25.4
          ],
          "labels": [
            "18/12/2025",
            "18/12/2025",
            "18/12/2025",
            "20/12/2025",
            "20/12/2025",
            "20/12/2025",
            "22/12/2025",
            "22/12/2025"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": 24.3,
          "hist": [
            25.3,
            24.9,
            24.4,
            24.3
          ],
          "labels": [
            "24/12/2025",
            "29/12/2025",
            "6/1/2026",
            "14-01-26"
          ]
        },
        "Ultima Salida a Proceso": {
          "valor": "14-01-26"
        }
      }
    },
    "RC.CC.17": {
      "muestras": 1,
      "controles": {
        "% Corte (max aceptable)": {
          "valor": 4.89,
          "hist": [
            6.5,
            6.5,
            5.0,
            5.0,
            3.5,
            3.5,
            6.5,
            6.5,
            4.0,
            4.0,
            4.0,
            4.5,
            4.5,
            4.5
          ],
          "labels": [
            "10-3-26 P29",
            "10-3-26 P29",
            "11-3-26 P30",
            "11-3-26 P30",
            "12-3-26 P31",
            "12-3-26 P31",
            "13-3-26 P32",
            "13-3-26 P32",
            "14-3-26 P33",
            "14-3-26 P33",
            "14-3-26 P33",
            "16-3-26 P34",
            "16-3-26 P34",
            "16-3-26 P34"
          ]
        },
        "Manometro Autoclave": {
          "valor": 7.0,
          "hist": [
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0
          ],
          "labels": [
            "10-3-26 P29",
            "10-3-26 P29",
            "11-3-26 P30",
            "11-3-26 P30",
            "12-3-26 P31",
            "12-3-26 P31",
            "13-3-26 P32",
            "13-3-26 P32",
            "14-3-26 P33",
            "14-3-26 P33",
            "14-3-26 P33",
            "16-3-26 P34",
            "16-3-26 P34",
            "16-3-26 P34"
          ]
        },
        "Manometro Distribuidor": {
          "valor": 4.0,
          "hist": [
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0
          ],
          "labels": [
            "10-3-26 P29",
            "10-3-26 P29",
            "11-3-26 P30",
            "11-3-26 P30",
            "12-3-26 P31",
            "12-3-26 P31",
            "13-3-26 P32",
            "13-3-26 P32",
            "14-3-26 P33",
            "14-3-26 P33",
            "14-3-26 P33",
            "16-3-26 P34",
            "16-3-26 P34",
            "16-3-26 P34"
          ]
        }
      }
    }
  },
  "AA 02-26": {
    "RC.CC.01": {
      "muestras": 1,
      "controles": {
        "% Ombligo (Lona)": {
          "valor": 1.5,
          "hist": [
            1.44,
            1.47,
            1.54,
            1.5
          ],
          "labels": [
            "2/13/2026",
            "2/14/2026",
            "2/16/2026",
            "2/18/2026"
          ]
        },
        "% Podrida (Lona)": {
          "valor": 2.47,
          "hist": [
            2.04,
            2.22,
            2.15,
            2.47
          ],
          "labels": [
            "2/13/2026",
            "2/14/2026",
            "2/16/2026",
            "2/18/2026"
          ]
        }
      }
    },
    "RC.CC.1.1": {
      "muestras": 1,
      "controles": {
        "% Corte Chias": {
          "valor": 3.0,
          "hist": [
            4.0,
            4.0,
            5.0,
            7.0,
            6.0,
            8.0,
            3.0
          ],
          "labels": [
            "8-1-26",
            "8-1-26",
            "8-1-26",
            "8-1-26",
            "8-1-26",
            "8-1-26",
            "8-1-26"
          ]
        }
      }
    },
    "RC.CC.02": {
      "muestras": 8,
      "controles": {
        "% Chias Lona 1": {
          "valor": 2.22,
          "hist": [
            2.7,
            2.85,
            1.63,
            2.93,
            2.17,
            2.09,
            1.57,
            1.81
          ]
        },
        "% Pedazos Lona 1": {
          "valor": 4.76,
          "hist": [
            4.63,
            4.43,
            4.24,
            5.05,
            4.73,
            5.06,
            4.94,
            5.02
          ]
        },
        "% Primera Banadera": {
          "valor": 87.94,
          "hist": [
            87.08,
            87.47,
            89.23,
            86.91,
            87.95,
            87.62,
            89.15,
            88.07
          ]
        }
      }
    },
    "RC.CC.06": {
      "muestras": 1,
      "controles": {
        "Cajas Reembazadas (Promedio)": {
          "valor": 3.33,
          "hist": [
            5.0,
            3.0,
            2.0,
            5.0,
            1.0,
            5.0,
            5.0,
            5.0,
            2.0,
            2.0,
            2.0,
            3.0,
            1.0,
            2.0,
            1.0,
            6.0,
            2.0,
            5.0,
            5.0,
            3.0,
            6.0,
            3.0,
            3.0,
            3.0
          ],
          "labels": [
            "20/3/2026 IA-005",
            "20/3/2026 IA-005",
            "21/3/2026 IA-005",
            "21/3/2026 IA-005",
            "21/3/2026 IA-022",
            "21/3/2026 IA-023",
            "25/3/2026 IA-005",
            "25/3/2026 IA-005",
            "25/3/2026 IA-022",
            "25/3/2026 IA-023",
            "26/3/2026 IA-005",
            "26/3/2026 IA-005",
            "26/3/2026 IA-022",
            "26/3/2026 IA-023",
            "26/3/2026 IA.014",
            "27/3/2026 IA-006",
            "27/3/2026 IA-021",
            "27/3/2026 IA-022",
            "28-03-2026 IA-006",
            "28/3/2026 IA-006",
            "28/3/2026 IA-021",
            "28/3/2026 IA-022",
            "28/3/2026 IA-023",
            "28/3/2026 IA-014"
          ]
        },
        "Estado Reemplazo": {
          "valor": "CONTROLADO"
        }
      }
    },
    "RC.CC.08": {
      "muestras": 1,
      "controles": {
        "Alambre 1.5cm": {
          "valor": "DETECTADO"
        },
        "Clavos/Clips": {
          "valor": "DETECTADO"
        },
        "Pase Patrones Pre OK": {
          "valor": 6.0,
          "hist": [
            6
          ]
        },
        "Pernos 2cm": {
          "valor": "DETECTADO"
        },
        "Ultima Fecha Registro": {
          "valor": "10-10-2026"
        }
      }
    },
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 29.7,
          "hist": [
            29.7
          ],
          "labels": [
            "8/1/2026"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": null
        },
        "Ultima Salida a Proceso": {
          "valor": "SIN FECHA"
        }
      }
    },
    "RC.CC.17": {
      "muestras": 1,
      "controles": {
        "% Corte (max aceptable)": {
          "valor": 3.07,
          "hist": [
            4.0,
            4.0,
            4.0,
            4.0,
            1.5,
            1.5,
            1.5,
            1.5,
            2.5,
            2.5,
            3.5,
            3.5,
            4.5,
            4.5
          ],
          "labels": [
            "17-3-26 P35",
            "17-3-26 P35",
            "18-3-26 P36",
            "18-3-26 P36",
            "21-3-26 P37",
            "21-3-26 P37",
            "21-3-26 P37",
            "21-3-26 P37",
            "23-3-26 P38",
            "23-3-26 P38",
            "24-3-26 P39",
            "24-3-26 P39",
            "25-3-26 P40",
            "25-3-26 P40"
          ]
        },
        "Manometro Autoclave": {
          "valor": 4.0,
          "hist": [
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0,
            4.0
          ],
          "labels": [
            "17-3-26 P35",
            "17-3-26 P35",
            "18-3-26 P36",
            "18-3-26 P36",
            "21-3-26 P37",
            "21-3-26 P37",
            "21-3-26 P37",
            "21-3-26 P37",
            "23-3-26 P38",
            "23-3-26 P38",
            "24-3-26 P39",
            "24-3-26 P39",
            "25-3-26 P40",
            "25-3-26 P40"
          ]
        },
        "Manometro Distribuidor": {
          "valor": 7.0,
          "hist": [
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0,
            7.0
          ],
          "labels": [
            "17-3-26 P35",
            "17-3-26 P35",
            "18-3-26 P36",
            "18-3-26 P36",
            "21-3-26 P37",
            "21-3-26 P37",
            "21-3-26 P37",
            "21-3-26 P37",
            "23-3-26 P38",
            "23-3-26 P38",
            "24-3-26 P39",
            "24-3-26 P39",
            "25-3-26 P40",
            "25-3-26 P40"
          ]
        }
      }
    }
  },
  "RG 03-CV": {
    "RC.CC.1.1": {
      "muestras": 1,
      "controles": {
        "% Corte Chias": {
          "valor": 9.0,
          "hist": [
            6.0,
            4.0,
            6.0,
            7.0,
            3.0,
            4.0,
            9.0
          ],
          "labels": [
            "12-1-26",
            "12-1-26",
            "12-1-26",
            "12-1-26",
            "12-1-26",
            "12-1-26",
            "12-1-26"
          ]
        }
      }
    },
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 29.1,
          "hist": [
            29.1
          ],
          "labels": [
            "12/1/2026"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": null
        },
        "Ultima Salida a Proceso": {
          "valor": "SIN FECHA"
        }
      }
    }
  },
  "AA 03-26": {
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 29.8,
          "hist": [
            29.8
          ],
          "labels": [
            "10/2/2026"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": null
        },
        "Ultima Salida a Proceso": {
          "valor": "SIN FECHA"
        }
      }
    }
  },
  "RG 04-CV": {
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 28.9,
          "hist": [
            28.9
          ],
          "labels": [
            "17/2/2026"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": null
        },
        "Ultima Salida a Proceso": {
          "valor": "SIN FECHA"
        }
      }
    }
  },
  "FV 01-CV": {
    "RC.CC.14": {
      "muestras": 1,
      "controles": {
        "% Humedad Recepcion": {
          "valor": 29.37,
          "hist": [
            29.5,
            28.9,
            29.7
          ],
          "labels": [
            "17/2/2026",
            "18/2/2026",
            "19/2/2026"
          ]
        },
        "% Humedad Salida Proceso": {
          "valor": null
        },
        "Ultima Salida a Proceso": {
          "valor": "SIN FECHA"
        }
      }
    }
  }
};
