# Sistema de Organigrama con ArangoDB

Sistema de gestión de organigrama desarrollado con Flask y ArangoDB, que permite administrar empleados, departamentos y jerarquías organizacionales mediante una interfaz web.

## Estructura del Proyecto

```
proyecto-arango/
├── screenshots             # Capturas de pantalla del sistema
├── app.py                  # Aplicación Flask con API REST
├── docker-compose.yml      # Orquestación de servicios Docker
├── Dockerfile             # Imagen Docker de la aplicación
├── requirements.txt       # Dependencias Python
├── templates/
│   └── index.html         # Interfaz web (SPA)
└── README.md             # Documentación
```

## Tecnologías

- **Backend**: Flask (Python 3.11)
- **Base de Datos**: ArangoDB (Base de datos de grafos)
- **Frontend**: HTML, TailwindCSS, JavaScript Vanilla
- **Containerización**: Docker & Docker Compose
- **Iconos**: Lucide Icons

## Requisitos Previos

### Para Docker (recomendado)
- Docker Engine 20.10+
- Docker Compose 2.0+
- Puerto 5000 y 8529 disponibles

### Para desarrollo local
- Python 3.8 o superior
- ArangoDB 3.11+
- pip (gestor de paquetes Python)
- venv (módulo de entornos virtuales)

## Configuración

### 1. Clonar o descargar el proyecto

```bash
cd proyecto-arango
```

### 2. Variables de entorno

Las credenciales por defecto están en `docker-compose.yml`:
- **Usuario ArangoDB**: `root`
- **Contraseña ArangoDB**: `root`
- **Puerto Flask**: `5000`
- **Puerto ArangoDB**: `8529`

### 3. Levantar los servicios

```bash
# Construir e iniciar los contenedores
sudo docker-compose up -d --build

# Ver logs en tiempo real
sudo docker-compose logs -f

# Detener los servicios
sudo docker-compose down
```

### 4. Acceder a la aplicación

- **Aplicación Web**: http://localhost:5000
- **ArangoDB Web UI**: http://localhost:8529
  - Usuario: `root`
  - Contraseña: `root`

## Estructura de la Base de Datos

### Colecciones

1. **empleados** (Documentos)
   ```json
   {
     "_key": "123456",
     "name": "Juan Pérez",
     "position": "Gerente",
     "department": "ventas"
   }
   ```

2. **departamentos** (Documentos)
   ```json
   {
     "_key": "ventas",
     "name": "Ventas"
   }
   ```

3. **jerarquia** (Aristas/Edges)
   ```json
   {
     "_key": "789012",
     "_from": "empleados/jefe_id",
     "_to": "empleados/empleado_id"
   }
   ```

### Relaciones

La colección `jerarquia` es una **colección de aristas (edges)** que define relaciones de tipo "reporta a" entre empleados:
- `_from`: ID del jefe/manager
- `_to`: ID del subordinado

## API REST

### Endpoints de Empleados

- `GET /api/data` - Obtener todos los datos
- `POST /api/empleados` - Crear empleado
- `DELETE /api/empleados/<key>` - Eliminar empleado

### Endpoints de Departamentos

- `POST /api/departamentos` - Crear departamento
- `DELETE /api/departamentos/<key>` - Eliminar departamento

### Endpoints de Jerarquía

- `POST /api/jerarquia` - Crear relación jerárquica
- `POST /api/jerarquia/eliminar` - Eliminar relación

### Endpoints Avanzados (Traversals)

- `GET /api/avanzado/superiores/<key>` - Obtener todos los jefes de un empleado
- `GET /api/avanzado/subordinates/<key>` - Obtener todos los subordinados de un empleado

Estos endpoints utilizan **AQL Traversals** para recorrer el grafo en profundidad (hasta 10 niveles).

## Características de la Interfaz

### 1. Gestión de Empleados
- Agregar nuevos empleados
- Asignar departamento
- Eliminar empleados
- Ver jefes y subordinados

### 2. Gestión de Departamentos
- Crear departamentos
- Eliminar departamentos
- Visualizar empleados por departamento

### 3. Visualización de Jerarquía
- Árbol organizacional interactivo
- Asignar relaciones jefe-subordinado
- Eliminar relaciones
- Vista recursiva desde cualquier nodo raíz

## Desarrollo Local (sin Docker)

### 1. Instalar ArangoDB localmente

```bash
# Ubuntu/Debian
curl -OL https://download.arangodb.com/9c169fe900ff79790395784287bfa82f0dc0059375a34a2881b9b745c8efd42e/arangodb312/DEBIAN/Release.key
sudo apt-key add - < Release.key
echo 'deb https://download.arangodb.com/9c169fe900ff79790395784287bfa82f0dc0059375a34a2881b9b745c8efd42e/arangodb312/DEBIAN/ /' | sudo tee /etc/apt/sources.list.d/arangodb.list
sudo apt-get install apt-transport-https
sudo apt-get update
sudo apt-get install arangodb3e=3.12.7-1
```

### 2. Crear y activar entorno virtual (recomendado)

```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
# En Linux/Mac:
source venv/bin/activate

# En Windows:
# venv\Scripts\activate
```

### 3. Configurar la aplicación

Modificar `app.py`:
```python
# Cambiar esta línea:
client = ArangoClient(hosts='http://arangodb:8529')

# Por esta:
client = ArangoClient(hosts='http://localhost:8529')
```

### 4. Instalar dependencias Python

```bash
# Con el entorno virtual activado
pip install -r requirements.txt
```

### 5. Ejecutar la aplicación

```bash
# Asegúrate de tener el entorno virtual activado
python app.py
```

**Nota:** Para desactivar el entorno virtual cuando termines:
```bash
deactivate
```
## Capturas de Pantalla

### Vista de Empleados
![Vista de Empleados](./screenshots/vistaEmpleados.png)
*Interfaz principal mostrando la lista de empleados con sus departamentos y opciones para ver jefes y subordinados*

### Vista de Departamentos
![Vista de Departamentos](./screenshots/vistaDepartamentos.png)
*Gestión de departamentos de la organización*

### Vista de Jerarquía
![Vista de Jerarquía](./screenshots/vistaJerarquia.png)
*Visualización del árbol organizacional con relaciones jerárquicas*

### ArangoDB Web Interface
![ArangoDB Web UI](./screenshots/arangodb-ui.png)
*Interfaz web de ArangoDB mostrando las colecciones y datos*


## Notas de Desarrollo

- La base de datos se inicializa automáticamente al arrancar la aplicación
- Las colecciones se crean si no existen
- Los datos persisten en volúmenes Docker

## Licencia

Este proyecto es de código abierto para fines educativos.
