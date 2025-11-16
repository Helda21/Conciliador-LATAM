# 🎨 Referencia Rápida - Estilos Rapyd

## Colores Principales

```python
# Colores Rapyd - Use siempre estos valores
RAPYD_BLUE = "#003a70"          # Azul profesional primario
RAPYD_BLUE_LIGHT = "#0052a3"    # Azul para hover
RAPYD_BLUE_DARK = "#001f3f"     # Azul para pressed
RAPYD_CORAL = "#ff6b35"         # Coral para acciones
RAPYD_CORAL_LIGHT = "#ff8560"   # Coral para hover
RAPYD_CORAL_DARK = "#e54e2a"    # Coral para pressed

SUCCESS = "#10b981"             # Verde para éxito
WARNING = "#f59e0b"             # Naranja para advertencias
DANGER = "#ef4444"              # Rojo para errores

BG_MAIN = "#f8f9fa"            # Fondo principal
BG_CARD = "#ffffff"            # Fondo de tarjetas
```

## Estilos de Botones

### Botón Primario (Rapyd Blue)
```python
ttk.Button(parent, text="Conciliar", style='Accent.TButton', command=callback)
```
- Color: #003a70
- Hover: #0052a3
- Pressed: #001f3f
- Texto: Blanco

### Botón de Acción (Coral)
```python
ttk.Button(parent, text="Exportar", style='Action.TButton', command=callback)
```
- Color: #ff6b35
- Hover: #ff8560
- Pressed: #e54e2a
- Texto: Blanco

### Botón Secundario
```python
ttk.Button(parent, text="Cancelar", style='Secondary.TButton', command=callback)
```
- Color: #e8eef7 (Azul claro)
- Texto: #003a70 (Azul oscuro)

### Botón de Éxito
```python
ttk.Button(parent, text="Guardar", style='Success.TButton', command=callback)
```
- Color: #10b981 (Verde)
- Texto: Blanco

## Estilos de Labels

### Título Principal
```python
tk.Label(parent, text="Conciliación TPV", style='Title.TLabel')
# Font: Segoe UI 18px bold
# Color: #003a70
```

### Subtítulo
```python
tk.Label(parent, text="Estadísticas", style='Subtitle.TLabel')
# Font: Segoe UI 10px
# Color: #718096
```

### Texto de Cuerpo
```python
tk.Label(parent, text="Información", style='Body.TLabel')
# Font: Segoe UI 9px
# Color: #1a202c
```

### Texto Muted (Secundario)
```python
tk.Label(parent, text="Secundario", style='Muted.TLabel')
# Font: Segoe UI 8px
# Color: #718096
```

### Etiqueta Rapyd (Énfasis)
```python
tk.Label(parent, text="Importante", style='Rapyd.TLabel')
# Font: Segoe UI 10px bold
# Color: #003a70
```

## Crear Tarjeta de Métrica

```python
def crear_tarjeta_metrica(parent, titulo, valor, subtitulo, emoji, color_fondo, color_texto):
    card = tk.Frame(parent, bg="white", relief=tk.RAISED, bd=0)
    card.pack(side="left", padx=5, pady=0, fill="both", expand=True)
    
    # Barra de color superior
    color_bar = tk.Frame(card, bg=color_fondo, height=4)
    color_bar.pack(side="top", fill="x")
    
    # Contenido
    content = tk.Frame(card, bg="white")
    content.pack(fill="both", expand=True, padx=12, pady=12)
    
    # Emoji + Título
    titulo_frame = tk.Frame(content, bg="white")
    titulo_frame.pack(fill="x", pady=(0, 4))
    tk.Label(titulo_frame, text=f"{emoji} {titulo}", font=("Segoe UI", 8, "bold"), 
            fg="#64748b", bg="white").pack(side="left")
    
    # Valor grande
    tk.Label(content, text=f"{valor:,}", font=("Segoe UI", 16, "bold"), 
            fg=color_texto, bg="white").pack(fill="x", pady=(4, 2))
    
    # Subtítulo
    tk.Label(content, text=subtitulo, font=("Segoe UI", 8), 
            fg="#94a3b8", bg="white").pack(fill="x", pady=(2, 0))

# Uso:
crear_tarjeta_metrica(frame, "Total", 1250, "registros", "📊", "#003a70", "#003a70")
```

## Frames Modernos

### Frame Básico
```python
ttk.Frame(parent)  # Fondo #f8f9fa, sin borde
```

### Frame Tarjeta
```python
ttk.Frame(parent, style='Card.TFrame')  # Fondo blanco, moderno
```

### Frame Etiquetado
```python
ttk.LabelFrame(parent, text="Titulo", font=("Segoe UI", 10, "bold"))
```

## Entrada de Texto (Entry)

```python
ttk.Entry(parent, width=30)
# Font: Segoe UI 9px
# Border: Sólido 1px
# Padding: 8px
```

## Pestañas (Notebook)

```python
notebook = ttk.Notebook(parent)
frame1 = ttk.Frame(notebook)
frame2 = ttk.Frame(notebook)

notebook.add(frame1, text="📊 Datos")
notebook.add(frame2, text="📈 Estadísticas")

# Indicador de selección: Rapyd Blue (#003a70)
# Fondo no seleccionado: #e8eef7
```

## Emojis Recomendados

```python
# Estados
"✅" - Éxito, conciliado
"❌" - Error, desconciliado
"⚠️" - Advertencia, revisar
"ℹ️" - Información
"🔄" - Procesando, en progreso

# Acciones
"📁" - Archivo
"📄" - Documento
"📊" - Datos, tabla
"📈" - Estadísticas
"📥" - Descargar/Exportar
"🔑" - Contraseña, acceso
"⚙️" - Configuración

# Contexto Financiero
"💱" - Cambio de divisas
"💾" - Base de datos
"📝" - Registro, lista
"🔍" - Búsqueda
```

## Aplicar Estilo Global

```python
# Al crear la ventana principal
root = tk.Tk()
root.geometry("800x600")

# Aplicar tema Rapyd
from rev_audit import AppStyle
AppStyle.apply(root)

# Ahora todos los widgets heredan los estilos
```

## Ejemplo Completo

```python
import tkinter as tk
import tkinter.ttk as ttk

root = tk.Tk()
root.geometry("600x400")

# Aplicar estilos Rapyd
AppStyle.apply(root)

# Frame principal
main_frame = ttk.Frame(root)
main_frame.pack(fill="both", expand=True, padx=20, pady=20)

# Título
tk.Label(main_frame, text="Conciliación", style='Title.TLabel').pack(pady=(0, 10))

# Tarjetas de estadísticas
stats_frame = tk.Frame(main_frame, bg="#f8f9fa")
stats_frame.pack(fill="x", padx=0, pady=10)

def crear_tarjeta(titulo, valor, emoji, color):
    card = tk.Frame(stats_frame, bg="white", relief=tk.RAISED, bd=0)
    card.pack(side="left", padx=5, fill="both", expand=True)
    
    color_bar = tk.Frame(card, bg=color, height=4)
    color_bar.pack(side="top", fill="x")
    
    content = tk.Frame(card, bg="white")
    content.pack(fill="both", expand=True, padx=12, pady=12)
    
    tk.Label(content, text=f"{emoji} {titulo}", font=("Segoe UI", 8, "bold"), 
            fg="#64748b", bg="white").pack(fill="x")
    
    tk.Label(content, text=f"{valor}", font=("Segoe UI", 14, "bold"), 
            fg=color, bg="white").pack(fill="x", pady=5)

# Crear tarjetas
crear_tarjeta("Total", "1,250", "📊", "#003a70")
crear_tarjeta("Conciliados", "1,210", "✅", "#10b981")
crear_tarjeta("Errores", "40", "❌", "#ff6b35")

# Botones
button_frame = ttk.Frame(main_frame)
button_frame.pack(fill="x", padx=0, pady=10)
button_frame.columnconfigure(0, weight=1)
button_frame.columnconfigure(1, weight=1)

ttk.Button(button_frame, text="Conciliar", style='Action.TButton').grid(row=0, column=0, padx=5, sticky="ew")
ttk.Button(button_frame, text="Exportar", style='Accent.TButton').grid(row=0, column=1, padx=5, sticky="ew")

root.mainloop()
```

## Paleta de Colores para Copiar/Pegar

```python
# Rapyd Professional Fintech Colors
COLORS = {
    "primary": "#003a70",           # Azul principal
    "primary_light": "#0052a3",     # Azul claro
    "primary_dark": "#001f3f",      # Azul oscuro
    "accent": "#ff6b35",            # Coral acción
    "accent_light": "#ff8560",      # Coral claro
    "accent_dark": "#e54e2a",       # Coral oscuro
    "success": "#10b981",           # Verde éxito
    "warning": "#f59e0b",           # Naranja alerta
    "danger": "#ef4444",            # Rojo error
    "background": "#f8f9fa",        # Fondo principal
    "surface": "#ffffff",           # Superficie tarjetas
    "text_primary": "#1a202c",      # Texto principal
    "text_secondary": "#718096",    # Texto secundario
    "border": "#e8eef7",            # Bordes y divisiones
    "disabled": "#cbd5e1",          # Elementos deshabilitados
}
```

---

**Versión**: 1.0
**Última actualización**: 2024
**Estado**: ✅ En producción
