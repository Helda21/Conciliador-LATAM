# 🎨 Guía Visual - Aplicativo Modernizado Rapyd

## 🖼️ Interfaz Visual Completa

### 1. Ventana de Login
```
╔═══════════════════════════════════════╗
║                                       ║
║    🔓 APLICATIVO DE CONCILIACIONES    ║
║                                       ║
║  ┌───────────────────────────────┐   ║
║  │ 👤 Usuario                    │   ║
║  │ ___________________________    │   ║
║  │                               │   ║
║  │ 🔒 Contraseña                 │   ║
║  │ ___________________________    │   ║
║  │                               │   ║
║  │ ┌─────────────────────────────┐   ║
║  │ │ 🔑 ENTRAR (Azul Rapyd)      │   ║
║  │ └─────────────────────────────┘   ║
║  │ ┌─────────────────────────────┐   ║
║  │ │ 🔑 CAMBIAR CONTRASEÑA       │   ║
║  │ └─────────────────────────────┘   ║
║  │ ┌─────────────────────────────┐   ║
║  │ │ ❓ RECUPERAR ACCESO          │   ║
║  │ └─────────────────────────────┘   ║
║  └───────────────────────────────┘   ║
║                                       ║
╚═══════════════════════════════════════╝
```

### 2. Ventana Principal (Conciliador)
```
╔═════════════════════════════════════════════════════════════╗
║ CONCILIADOR                                              X  ║
╠═════════════════════════════════════════════════════════════╣
║                    ⬌ PanedWindow (redimensionable)         ║
║ ┌──────────────────┬──────────────────────────────────────┐║
║ │ SIDEBAR          │ ÁREA PRINCIPAL                       │║
║ │                  │                                      │║
║ │ 🇦🇷 Argentina    │ ℹ️ Selecciona un país para           │║
║ │ 🇵🇪 Perú         │    proceder con la conciliación     │║
║ │ 🇨🇱 Chile        │                                      │║
║ │ 🇵🇦 Panamá       │ Países soportados:                  │║
║ │ 🇨🇴 Colombia     │ • Argentina (AR)                    │║
║ │ 🇲🇽 México       │ • Perú (PE)                         │║
║ │ 🇧🇷 Brasil       │ • Chile (CL)                        │║
║ │                  │ • Panamá (PA)                       │║
║ │ ⚙️ Gestionar     │ • Colombia (CO)                     │║
║ │    Medios        │ • México (MX)                       │║
║ │                  │ • Brasil (BR)                       │║
║ │ [↑] [↓] Scroll   │                                      │║
║ └──────────────────┴──────────────────────────────────────┘║
╚═════════════════════════════════════════════════════════════╝
```

### 3. Selector de Conciliación (TPV o Ingresos)
```
╔═════════════════════════════════════════════════════════════╗
║ CONCILIACIÓN ARGENTINA                               X      ║
╠═════════════════════════════════════════════════════════════╣
║ Selecciona el tipo de conciliación a realizar:              ║
║                                                             ║
║ ┌────────────────────────────────────────────────────────┐ ║
║ │          💳 CONCILIACIÓN TPV                           │ ║
║ │   Reconcilia transacciones de punto de venta           │ ║
║ │   Compara NetSuite ↔ Base de Datos                     │ ║
║ │                                                        │ ║
║ │        📊 CONCILIACIÓN INGRESOS/PSP                    │ ║
║ │   Reconcilia ingresos por medios de pago              │ ║
║ │   Analiza cuentas contables y conceptos               │ ║
║ └────────────────────────────────────────────────────────┘ ║
║                                                             ║
║ [⬅️ VOLVER]  [🇦🇷 CAMBIAR PAÍS]                          ║
╚═════════════════════════════════════════════════════════════╝
```

### 4. Ventana de Resultados TPV - NUEVO DISEÑO
```
╔════════════════════════════════════════════════════════════════╗
║ RESULTADO CONCILIACIÓN TPV - ARGENTINA                     X   ║
╠════════════════════════════════════════════════════════════════╣
║ [LOGO]                                                         ║
╠════════════════════════════════════════════════════════════════╣
║                     📊 ESTADÍSTICAS DE CONCILIACIÓN            ║
║ ┌──────────────────┬──────────────────┬──────────────────────┐ ║
║ │ ▓▓▓▓▓            │ ▓▓▓▓▓            │ ▓▓▓▓▓               │ ║
║ │ 📊 TOTAL         │ ✅ CONCILIADOS   │ ❌ DISCREPANCIAS   │ ║
║ │                  │                  │                      │ ║
║ │ 1,250            │ 1,210            │ 40                   │ ║
║ │                  │                  │                      │ ║
║ │ transacciones    │ 96.8% éxito ✅   │ requieren revisión   │ ║
║ │ procesadas       │                  │ ⚠️                  │ ║
║ └──────────────────┴──────────────────┴──────────────────────┘ ║
║                                                                 ║
║ 📈 DISTRIBUCIÓN POR ORIGEN:                                    ║
║ 📝 Solo NetSuite: 25  │  🔄 En ambos: 1,185  │  💾 Solo BBDD: 40║
║                                                                 ║
╠════════════════════════════════════════════════════════════════╣
║ ARCHIVOS PROCESADOS                                            ║
║ 📄 NetSuite: conciliacion_ns_20240101.xlsx (2.5 MB)            ║
║ 📊 BBDD: conciliacion_bbdd_20240101.xlsx (1.8 MB)              ║
╠════════════════════════════════════════════════════════════════╣
║ [📥 EXPORTAR A EXCEL]  [📋 EXPORTAR A CSV]  [⬅️ VOLVER]        ║
╠════════════════════════════════════════════════════════════════╣
║ RESULTADOS DETALLADOS                                          ║
║ ┌──────────────────────────────────────────────────────────┐   ║
║ │  Fecha     │ Monto NS  │ Monto BBDD │ Diferencia │ Estado │   ║
║ │ 2024-01-01 │  500.00   │   500.00   │   0.00     │  ✅   │   ║
║ │ 2024-01-02 │  750.50   │   750.00   │   0.50     │  ⚠️   │   ║
║ │ 2024-01-03 │ 1200.00   │  1200.00   │   0.00     │  ✅   │   ║
║ │ ...        │   ...     │    ...     │   ...      │ ...   │   ║
║ └──────────────────────────────────────────────────────────┘   ║
║ [↑] [↓] Scroll | Página 1 de 50                               ║
╚════════════════════════════════════════════════════════════════╝
```

### 5. Ventana de Ingresos - NUEVO DISEÑO
```
╔════════════════════════════════════════════════════════════════╗
║ RESULTADO CONCILIACIÓN INGRESOS - ARGENTINA              X    ║
╠════════════════════════════════════════════════════════════════╣
║ [LOGO]                                                         ║
╠════════════════════════════════════════════════════════════════╣
║                     📊 ESTADÍSTICAS DE CONCILIACIÓN            ║
║ ┌──────────────────┬──────────────────┬──────────────────────┐ ║
║ │ ▓▓▓▓▓            │ ▓▓▓▓▓            │ ▓▓▓▓▓               │ ║
║ │ 📊 TOTAL         │ ✅ CONCILIADOS   │ ❌ DISCREPANCIAS   │ ║
║ │                  │                  │                      │ ║
║ │ 850              │ 820              │ 30                   │ ║
║ │                  │                  │                      │ ║
║ │ transacciones    │ 96.5% éxito ✅   │ requieren revisión   │ ║
║ │ procesadas       │                  │ ⚠️                  │ ║
║ └──────────────────┴──────────────────┴──────────────────────┘ ║
║                                                                 ║
╠════════════════════════════════════════════════════════════════╣
║ ARCHIVOS PROCESADOS                                            ║
║ 📄 NetSuite: ingresos_ns_20240101.xlsx (1.5 MB)               ║
║ 📊 BBDD: ingresos_bbdd_20240101.xlsx (1.2 MB)                 ║
╠════════════════════════════════════════════════════════════════╣
║ [📥 EXPORTAR A EXCEL]  [⬅️ VOLVER]                             ║
╠════════════════════════════════════════════════════════════════╣
║ 📊 MEDIOS DE PAGO (pestaña)                                    ║
║ ┌──────────────────────────────────────────────────────────┐   ║
║ │  Medio    │ NetSuite│ BBDD    │ Diferencia │ Estado │      │   ║
║ │ Visa      │ 5000.00 │ 5000.00 │    0.00    │  ✅   │      │   ║
║ │ Mastercard│ 3500.00 │ 3500.00 │    0.00    │  ✅   │      │   ║
║ │ American  │ 1500.00 │ 1480.00 │  20.00     │  ⚠️   │      │   ║
║ └──────────────────────────────────────────────────────────┘   ║
║                                                                 ║
║ 📊 CUENTAS CONTABLES (pestaña)                                 ║
║ ┌──────────────────────────────────────────────────────────┐   ║
║ │  Cuenta  │ NetSuite │  BBDD   │ Diferencia │ Estado │      │   ║
║ │ 42001    │ 10000.00 │ 10000.00│    0.00    │  ✅   │      │   ║
║ │ 42040    │  5000.00 │  5000.00│    0.00    │  ✅   │      │   ║
║ │ 43008    │  3000.00 │  2980.00│  20.00     │  ⚠️   │      │   ║
║ └──────────────────────────────────────────────────────────┘   ║
║                                                                 ║
╚════════════════════════════════════════════════════════════════╝
```

---

## 🎨 Tarjetas de Métrica - Detalles

### Estructura Detallada de Tarjeta
```
┌─────────────────────────────────┐
│ [████ Barra color (4px altura)] │ ← Indicador visual del tipo
│                                 │
│ [Emoji] Título                  │ ← Emoji + Título en gris
│                                 │
│ 1,250                           │ ← Valor grande, fuente 16px bold
│                                 │
│ transacciones procesadas        │ ← Descripción suave
│                                 │
└─────────────────────────────────┘
```

### Colores por Tipo

#### Tarjeta Total (Azul Rapyd)
```
Color barra: #003a70 (Azul Primario)
Valor color: #003a70
Emoji: 📊
```

#### Tarjeta Éxito (Verde)
```
Color barra: #10b981 (Verde)
Valor color: #10b981
Emoji: ✅
Descripción: 96.8% éxito ✅
```

#### Tarjeta Error (Coral)
```
Color barra: #ff6b35 (Coral Rapyd)
Valor color: #ff6b35
Emoji: ❌
Descripción: requieren revisión ⚠️
```

---

## 🎯 Paleta de Colores Visualizada

### Primarios
```
████ #003a70  Azul Rapyd Primario (Botones, títulos)
████ #ff6b35  Coral Rapyd Acción (Exportar, acciones)
████ #10b981  Verde Éxito (Conciliados, positivos)
████ #ef4444  Rojo Error (Errores, alertas)
████ #f8f9fa  Fondo Principal (Lienzo general)
```

### Secundarios
```
████ #0052a3  Azul Hover (Estado hover en botones)
████ #001f3f  Azul Pressed (Estado presionado)
████ #ff8560  Coral Hover (Hover en botones coral)
████ #e54e2a  Coral Pressed (Presionado en coral)
████ #ffffff  Blanco Tarjetas (Fondos de contenedores)
```

### Accesibilidad
```
████ #e8eef7  Gris Claro (Botones secundarios)
████ #64748b  Gris Subtítulo (Texto de soporte)
████ #94a3b8  Gris Muted (Información secundaria)
████ #cbd5e1  Gris Deshabilitado (Elementos inactivos)
████ #1a202c  Negro Texto (Texto principal oscuro)
```

---

## 🔘 Botones - Variantes

### Botón Primario (Accent)
```
┌─────────────────────┐
│ 🔐 CONCILIAR        │ ← Azul #003a70
└─────────────────────┘
    ↓ [hover]
┌─────────────────────┐
│ 🔐 CONCILIAR        │ ← Azul claro #0052a3
└─────────────────────┘
    ↓ [pressed]
┌─────────────────────┐
│ 🔐 CONCILIAR        │ ← Azul oscuro #001f3f
└─────────────────────┘
```

### Botón de Acción (Action - Coral)
```
┌─────────────────────┐
│ 📥 EXPORTAR         │ ← Coral #ff6b35
└─────────────────────┘
    ↓ [hover]
┌─────────────────────┐
│ 📥 EXPORTAR         │ ← Coral claro #ff8560
└─────────────────────┘
    ↓ [pressed]
┌─────────────────────┐
│ 📥 EXPORTAR         │ ← Coral oscuro #e54e2a
└─────────────────────┘
```

### Botón Secundario
```
┌─────────────────────┐
│ CANCELAR            │ ← Gris claro #e8eef7, texto azul
└─────────────────────┘
    ↓ [hover/pressed]
┌─────────────────────┐
│ CANCELAR            │ ← Gris más oscuro
└─────────────────────┘
```

---

## 📐 Espaciado y Tipografía

### Tamaños de Fuente
```
Title.TLabel       ▒▒▒▒▒▒▒ 18px bold (Títulos principales)
Subtitle.TLabel    ▒▒▒▒ 10px normal (Subtítulos)
Body.TLabel        ▒▒▒ 9px normal (Texto regular)
Rapyd.TLabel       ▒▒▒▒ 10px bold (Énfasis Rapyd)
Muted.TLabel       ▒▒ 8px normal (Texto secundario)
```

### Espaciado
```
Padding externo:        20px (Ventanas principales)
Padding tarjetas:       12px (Contenido de tarjetas)
Padding botones:        14px vertical, 10px horizontal
Margin entre elementos: 10px vertical, 5px horizontal
Border radius (tarjetas): 0px (rectangulares modernas)
```

---

## 🎭 Estados de Interfaz

### Estado Normal
```
Fondo: #f8f9fa (blanco gris muy claro)
Texto: #1a202c (negro suave)
Bordes: #cbd5e1 (gris claro)
```

### Estado Hover
```
Fondo: Se aclara/oscurece según elemento
Cursor: Cambia a pointer (mano)
Elemento: Sombra sutil si es interactivo
```

### Estado Deshabilitado
```
Fondo: #cbd5e1 (gris deshabilitado)
Texto: #94a3b8 (gris muted)
Opacidad: 0.6
Cursor: not-allowed
```

### Estado de Carga
```
Spinner: Animación (puede ser manual)
Fondo: Semi-transparente
Botones: Todos deshabilitados
```

---

## 📊 Indicadores de Estado

### Estados de Conciliación
```
✅ Éxito/Conciliado           (Verde #10b981)
❌ Error/Falta reconciliación (Rojo #ef4444)
⚠️ Advertencia/Revisar        (Naranja #f59e0b)
ℹ️ Información/Dato           (Azul #003a70)
🔄 Procesando/Cargando       (Animado)
```

### Estados de Transacción
```
✅ Conciliada                 (Verde + checkmark)
❌ Desconciliada             (Rojo + X)
⚠️ Diferencia detectada      (Naranja + exclamación)
🔒 Auditada/Bloqueada        (Azul + candado)
```

---

## 🖥️ Adaptatividad Responsiva

### Pequeña (< 600px)
```
- Sidebar: 80px (iconos solamente)
- Botones: Apilados verticalmente
- Tarjetas: Apiladas (1 columna)
- Fuente: Sin cambios (accesibilidad)
```

### Mediana (600-1000px)
```
- Sidebar: 120px (iconos + texto)
- Botones: 2 columnas
- Tarjetas: 2-3 columnas
- Fuente: Óptima
```

### Grande (> 1000px)
```
- Sidebar: 150px expandida
- Botones: 3+ columnas
- Tarjetas: 3 columnas
- Fuente: Amplia legibilidad
```

---

## ✨ Efecto Visual Completo

### Componiendo toda la página
```
┌─────────────────────────────────────────┐
│           FONDO #f8f9fa (claro)        │
│                                         │
│ ┌───────────────────────────────────┐  │
│ │ ▓▓▓ BARRA AZUL (Identificación)  │  │
│ │                                   │  │
│ │ ▒▒ Contenido de tarjeta           │  │
│ │ ▒▒ Más contenido                  │  │
│ │                                   │  │
│ └───────────────────────────────────┘  │
│                                         │
│ ┌───────┐ ┌────────┐ ┌──────────────┐ │
│ │Botón  │ │Botón   │ │ Botón Grande │ │
│ │Primario│ │Secundario│ │(Acción Coral)│ │
│ └───────┘ └────────┘ └──────────────┘ │
│                                         │
└─────────────────────────────────────────┘
```

---

**Versión**: 2.0
**Tema**: Rapyd Professional Fintech
**Estado**: ✅ Implementado
