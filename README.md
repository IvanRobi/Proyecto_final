# Sistema de Gestión de Inventario y Ventas — TECNO3F

## 🛠️ Pasos para Crear y Configurar la Aplicación

### 1. Crear la estructura del proyecto
Organizar las carpetas siguiendo el patrón MVC (backend) y modular (frontend):

```text
proyecto_tp/
├── app/
│   ├── controladores/      # Lógica de negocio y transacciones
│   ├── modelos/            # Consultas SQL parametrizadas
│   ├── rutas/              # Endpoints REST (productos, clientes, ventas)
│   ├── vistas/             # Schemas Pydantic
│   └── base_de_datos.py    # Conexión SQLite3 y creación de tablas
├── frontend/
│   ├── componentes/        # Widgets reutilizables y sidebar
│   ├── servicios/          # Llamadas HTTP con requests
│   ├── views/              # Pantallas y Pauta Desafío
│   ├── app.py              # MainWindow y navegación
│   └── config.py           # Constantes visuales y URL de la API
├── main.py                 # Servidor FastAPI / Uvicorn
├── run_gui.py              # Launcher de la interfaz gráfica
├── requisitos.txt          # Dependencias
└── .gitignore              # Ignorar .venv/, __pycache__/ y *.db

### 2. Preparar el entorno virtual e instalar dependencias
En la raíz del proyecto, crear el entorno virtual e instalar las librerías necesarias:

```bash
# Crear entorno virtual
python -m venv .venv

# Activar en Windows
.venv\Scripts\activate

# Activar en Linux / macOS
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Configurar la base de datos (`app/database.py`)
Utilizar `sqlite3.Row` para crear automáticamente las 4 tablas relacionales al iniciar:
* **`products`**: `id`, `name`, `price`, `stock`
* **`customers`**: `id`, `name`, `email`, `phone`
* **`sales`**: `id`, `customer_id`, `date`, `total`
* **`sale_details`**: `id`, `sale_id`, `product_id`, `quantity`, `unit_price`, `subtotal`

### 4. Desarrollar el Backend MVC (`app/` y `main.py`)
1. **Models & Controllers:** Implementar CRUD, consultas SQL con parámetros (`?`), búsqueda por email exacto (`/customers/search`), búsqueda parcial con `LIKE` (`/products/search`) y transacciones atómicas (`try...except` + `rollback`) al registrar ventas.
2. **Views (Schemas) & Routes:** Validar entradas/salidas con Pydantic y exponer los routers en `main.py`

### 5. Desarrollar el Frontend Modular (`frontend/` y `run_gui.py`)
1. Configurar `API_BASE_URL = "http://127.0.0.1:8000/products"` y estilos en `frontend/config.py`.
2. Conectar los servicios (`requests`) con las vistas de CustomTkinter implementando la búsqueda dinámica y fijado de cliente/producto.
3. Instanciar `MainWindow().mainloop()` en `run_gui.py`.

---

## Cómo Ejecutar la Aplicación

Abrir **dos terminales** con el entorno `.venv` activado:

* **Terminal 1 — Iniciar Backend:**
  ```bash
  python main.py
  ```

* **Terminal 2 — Iniciar Frontend:**
  ```bash
  python run_gui.py
  ```
