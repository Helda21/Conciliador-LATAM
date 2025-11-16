# 🎨 Aplicativo de Conciliación - Versión Moderna 2.0

> **UI Modernizada con Colores Rapyd | Tarjetas de Estadísticas Hermosas | Diseño Responsivo**

---

## 📋 Descripción General

Aplicación de escritorio (Tkinter) para conciliación de transacciones TPV e ingresos PSP con soporte para múltiples países:
- 🇦🇷 Argentina (AR)
- 🇵🇪 Perú (PE)
- 🇨🇱 Chile (CL)
- 🇵🇦 Panamá (PA)
- 🇨🇴 Colombia (CO)
- 🇲🇽 México (MX)
- 🇧🇷 Brasil (BR)

### ✨ Características Principales v2.0

- **Interfaz Moderna**: Colores Rapyd (#003a70 azul + #ff6b35 coral)
- **Tarjetas de Estadísticas**: Métricas visuales con emojis y barras de color
- **Diseño Responsivo**: PanedWindow con sidebar redimensionable
- **Tipografía Premium**: Segoe UI con tamaños optimizados
- **Indicadores Visuales**: Éxito ✅, Errores ❌, Advertencias ⚠️
- **Soporte Multi-País**: Detección automática de módulos por país

---

## 🚀 Instalación

### Requisitos
```bash
Python >= 3.14
pip install pandas pyexcel pillow openpyxl
```

### Archivos Principales
```
rev_audit.py              # Aplicación principal (3155 líneas)
├── AppStyle             # Colores y estilos Rapyd
├── LoginWindow          # Interfaz de login
├── ConciliadorApp       # Ventana principal (PanedWindow)
├── ResultWindowTPV      # Resultados TPV con tarjetas
└── IngresosResultWindow # Resultados Ingresos con tarjetas

Módulos de Conciliación por País:
├── conciliadorAR.py     # Argentina
├── conciliadorPE.py     # Perú
├── conciliadorCL.py     # Chile
├── conciliadorPA.py     # Panamá
├── conciliadorCO.py     # Colombia
├── conciliadorMX.py     # México
└── conciliadorBR.py     # Brasil
```

### Ejecución
```bash
python rev_audit.py
```

---

## 🎨 Sistema de Colores Rapyd

### Paleta Principal
| Elemento | Hex | Uso |
|----------|-----|-----|
| **Primario** | `#003a70` | Botones, títulos, navegación |
| **Acción** | `#ff6b35` | Exportar, acciones importantes |
| **Éxito** | `#10b981` | Conciliaciones exitosas |
| **Error** | `#ef4444` | Errores y alertas |
| **Fondo** | `#f8f9fa` | Fondo principal |

### Transiciones de Color
```python
# Botón primario
Reposo    → #003a70 (Azul)
Hover     → #0052a3 (Azul claro)
Presionado→ #001f3f (Azul oscuro)

# Botón de acción
Reposo    → #ff6b35 (Coral)
Hover     → #ff8560 (Coral claro)
Presionado→ #e54e2a (Coral oscuro)
```

---

## 📊 Tarjetas de Estadísticas

### Estructura
```
┌─────────────────────────────┐
│ [████ Barra color Rapyd]   │ ← Indicador visual
│                             │
│ 📊 Total de Registros       │ ← Emoji + Título
│ 1,250                       │ ← Valor principal (16px bold)
│ transacciones procesadas    │ ← Subtítulo descriptivo
│                             │
└─────────────────────────────┘
```

### Características
- ✅ Diseño card-based moderno
- ✅ Barra de color superior (4px)
- ✅ Valores dinámicos con formato de número
- ✅ Colores contextuales (Éxito=Verde, Error=Coral)
- ✅ Emojis descriptivos

### Ejemplos de Tarjetas

#### TPV Results
```
📊 Total           ✅ Conciliados      ❌ Discrepancias
1,250              1,210              40
transacciones      96.8% éxito        requieren revisión
```

#### Ingresos/Revenue
```
📊 Medios Pago     ✅ Cuentas          📈 Distribución
850                400                3 orígenes
registros          conciliadas        diferentes
```

---

## 🎯 Flujo de Uso

### 1. **Login**
```
┌──────────────────────┐
│  🔓 Login            │
│                      │
│  Usuario: [____]     │
│  Contraseña: [****]  │
│                      │
│  [🔐 Entrar]         │
└──────────────────────┘
```

### 2. **Seleccionar País**
```
┌─────────────────────────────────┐
│ ☰ Conciliador    │ Información │
│ ─────────────────┼─────────────│
│ 🇦🇷 Argentina   │ Selecciona  │
│ 🇵🇪 Perú       │ un país     │
│ 🇨🇱 Chile      │ para        │
│ 🇵🇦 Panamá     │ proceder    │
│ 🇨🇴 Colombia   │             │
└─────────────────────────────────┘
```

### 3. **Cargar Archivos**
```
Tipo TPV o Ingresos
↓
📁 Cargar NetSuite (CSV/Excel)
↓
📊 Cargar BBDD (CSV/Excel)
↓
✅ Estado de archivos
```

### 4. **Ver Resultados**
```
┌─────────────────────────────┐
│ Resultado Conciliación TPV  │
├─────────────────────────────┤
│ 📊 Estadísticas (Tarjetas)  │
├─────────────────────────────┤
│ 📄 Archivos Procesados      │
├─────────────────────────────┤
│ 📥 Exportar a Excel/CSV     │
├─────────────────────────────┤
│ [📊 Resultados con tabla]   │
└─────────────────────────────┘
```

---

## 🔧 API de Estilos

### Aplicar Tema Globalmente
```python
from rev_audit import AppStyle
import tkinter as tk

root = tk.Tk()
AppStyle.apply(root)  # Aplica todos los estilos Rapyd
```

### Estilos Disponibles

#### Labels
```python
# Título principal
tk.Label(parent, text="Conciliación", style='Title.TLabel')

# Subtítulo
tk.Label(parent, text="TPV", style='Subtitle.TLabel')

# Texto de cuerpo
tk.Label(parent, text="Información", style='Body.TLabel')

# Texto muted (gris)
tk.Label(parent, text="Secundario", style='Muted.TLabel')

# Énfasis Rapyd
tk.Label(parent, text="Importante", style='Rapyd.TLabel')

# Éxito
tk.Label(parent, text="✅ Completado", style='Success.TLabel')
```

#### Botones
```python
# Primario (Azul Rapyd)
ttk.Button(parent, text="Conciliar", style='Accent.TButton')

# Acción (Coral Rapyd)
ttk.Button(parent, text="Exportar", style='Action.TButton')

# Secundario
ttk.Button(parent, text="Cancelar", style='Secondary.TButton')

# Éxito
ttk.Button(parent, text="Guardar", style='Success.TButton')

# Peligro
ttk.Button(parent, text="Eliminar", style='Danger.TButton')
```

#### Frames
```python
# Frame normal
ttk.Frame(parent)

# Frame tarjeta (moderno)
ttk.Frame(parent, style='Card.TFrame')

# Frame etiquetado
ttk.LabelFrame(parent, text="Titulo")
```

---

## 📊 Métodos Clave

### AppStyle.apply(root)
Aplica tema Rapyd a toda la aplicación
```python
@staticmethod
def apply(root):
    """Aplica tema Rapyd-inspired (azul oscuro + coral) con estilos modernos"""
    # Configura todos los widgets ttk y estilos de fuentes
```

### TPVResultWindow._create_statistics()
Crea tarjetas de estadísticas para TPV
```python
def _create_statistics(self):
    """Crea las estadísticas de conciliación con tarjetas modernas Rapyd"""
    # Calcula totales, conciliados, discrepancias
    # Crea tarjetas visuales con colores contextuales
```

### IngresosResultWindow._create_statistics()
Crea tarjetas para ingresos/revenue
```python
def _create_statistics(self):
    """Crea las estadísticas con métricas de medios y cuentas"""
    # Combina estadísticas de múltiples fuentes
```

---

## 🎯 Indicadores Visuales

### Estados
```
✅ Éxito/Conciliado              (Verde #10b981)
❌ Error/Desconciliado          (Rojo #ef4444)
⚠️  Advertencia/Revisar          (Naranja #f59e0b)
ℹ️  Información                  (Azul #003a70)
🔄 Procesando/En progreso       (Animado)
```

### Contexto Financiero
```
📊 Datos/Estadísticas
📈 Incremento/Aumento
📁 Archivo/Documento
📄 Reporte/Documento
💱 Cambio de divisas
💾 Base de datos
📝 Registro/Nota
```

---

## 🔄 Características Responsivas

### PanedWindow Layout
```
┌────────────────────────────────────┐
│       SIDEBAR (ancho fijo)         │
│  ┌──────┐ ┌──────────────────────┐ │
│  │ 🇦🇷  │ │                      │ │
│  │ 🇵🇪  │ │   ÁREA PRINCIPAL    │ │
│  │ 🇨🇱  │ │   (se expande)      │ │
│  │ ⚙️   │ │                      │ │
│  └──────┘ └──────────────────────┘ │
│         ↑                          │
│    Redimensionable               │
└────────────────────────────────────┘
```

### Características
- ✅ Sidebar redimensionable
- ✅ Área principal adaptable
- ✅ Mouse wheel scrolling
- ✅ Botones de país con scroll
- ✅ Compatible con Windows/Linux/macOS

---

## 📝 Ejemplos de Uso

### Crear Tarjeta de Métrica Custom
```python
def crear_tarjeta_metrica(parent, titulo, valor, subtitulo, emoji, color_fondo, color_texto):
    card = tk.Frame(parent, bg="white", relief=tk.RAISED, bd=0)
    card.pack(side="left", padx=5, pady=0, fill="both", expand=True)
    
    # Barra de color
    color_bar = tk.Frame(card, bg=color_fondo, height=4)
    color_bar.pack(side="top", fill="x")
    
    # Contenido
    content = tk.Frame(card, bg="white")
    content.pack(fill="both", expand=True, padx=12, pady=12)
    
    tk.Label(content, text=f"{emoji} {titulo}", 
            font=("Segoe UI", 8, "bold"), fg="#64748b", bg="white").pack(fill="x")
    
    tk.Label(content, text=f"{valor:,}", 
            font=("Segoe UI", 16, "bold"), fg=color_texto, bg="white").pack(fill="x", pady=5)
    
    tk.Label(content, text=subtitulo, 
            font=("Segoe UI", 8), fg="#94a3b8", bg="white").pack(fill="x")

# Uso:
crear_tarjeta_metrica(frame, "Total", 1250, "registros", "📊", "#003a70", "#003a70")
```

### Usar Colores Rapyd
```python
from rev_audit import AppStyle

# Colores disponibles después de AppStyle.apply()
RAPYD_BLUE = "#003a70"
RAPYD_CORAL = "#ff6b35"
SUCCESS = "#10b981"

# Crear elemento con color Rapyd
tk.Label(parent, text="Importante", fg=RAPYD_BLUE).pack()
```

---

## 🛠️ Configuración Personalizada

### Cambiar Colores Rapyd
Editar en `AppStyle.apply()`:
```python
RAPYD_BLUE = "#003a70"     # ← Cambiar aquí
RAPYD_CORAL = "#ff6b35"    # ← O aquí
```

### Cambiar Tipografía
```python
# Editar en AppStyle.apply()
style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"))  # ← Tu fuente
```

### Personalizar Botones
```python
# Agregar nuevo estilo
style.configure("Custom.TButton", 
               background="#003a70",      # Rapyd Blue
               foreground="white",
               font=("Segoe UI", 10, "bold"))
```

---

## 📊 Estadísticas Capturadas

### TPV Results
- ✅ Total de registros
- ✅ Conciliados (con %)
- ✅ Discrepancias
- ✅ Distribución por origen (Solo NS, En ambos, Solo BBDD)

### Ingresos Results
- ✅ Medios de pago conciliados
- ✅ Cuentas contables reconciliadas
- ✅ Concepto-wise breakdown
- ✅ Totales diferencias por sección

---

## 🐛 Troubleshooting

### Las tarjetas no muestran colores
**Solución**: Asegurar que `AppStyle.apply(root)` se ejecuta antes de crear widgets

### Botones con estilo incorrecto
**Solución**: Usar `style='Accent.TButton'` exactamente (sin espacios)

### Ventana demasiado pequeña
**Solución**: Aumentar `minsize()` en `setup_ui()`

### PanedWindow no se expande
**Solución**: Configurar `grid_rowconfigure(weight=1)` en el grid principal

---

## 📚 Documentación Relacionada

- `MODERNIZATION_COMPLETE.md` - Detalles de cambios v2.0
- `STYLE_REFERENCE.md` - Referencia rápida de estilos
- `README_INTEGRACION_AUDITORIA.txt` - Integración de auditoría

---

## 🎓 Información de Versión

| Aspecto | Detalle |
|---------|---------|
| **Versión** | 2.0 - Modernización Rapyd |
| **Python** | >= 3.14 |
| **Framework** | Tkinter + ttk |
| **Líneas de Código** | 3155+ |
| **Colores** | Paleta Rapyd (#003a70 + #ff6b35) |
| **Fuente** | Segoe UI (moderna) |
| **Estado** | ✅ Producción |

---

## 📞 Soporte

Para problemas con:
- **Estilos**: Ver `STYLE_REFERENCE.md`
- **Conciliación**: Revisar módulo de país (`conciliadorXX.py`)
- **Auditoría**: Ver `README_INTEGRACION_AUDITORIA.txt`

---

**Última actualización**: 2024
**Mantenedor**: Equipo de Conciliaciones
**Licencia**: Privada
