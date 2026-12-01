# Proyecto Dijkstra con SQLite y Streamlit

**Asignatura:** Programación III  
**Estudiante:** Yuli del Carmen Gutiérrez Rodríguez  
**Código:** 211501982  
**Profesor:** Diego Ayala

## 1. Descripción del proyecto

Este proyecto implementa una aplicación web para representar un grafo no dirigido con conexiones ponderadas y encontrar la ruta de menor costo entre dos nodos mediante el algoritmo de Dijkstra.

La aplicación está desarrollada con Python y Streamlit. Los datos se almacenan en una base de datos local SQLite llamada `nodos.db`. La interfaz permite registrar conexiones, consultar los nodos disponibles, calcular rutas y visualizar la red.

## 2. Objetivo

Migrar el almacenamiento de la información del grafo a una base de datos SQLite, manteniendo el funcionamiento del algoritmo de Dijkstra y la interfaz de Streamlit. También se busca separar las responsabilidades del programa para que las operaciones de base de datos estén concentradas en un módulo independiente.

## 3. Tecnologías y herramientas

- **Python:** lenguaje de programación.
- **Streamlit 1.67.0:** creación de la interfaz web.
- **SQLite:** almacenamiento local de nodos y conexiones.
- **sqlite3:** módulo de Python utilizado para conectarse con SQLite.
- **Pandas 3.1.1:** manejo de datos tabulares.
- **DBeaver:** herramienta que puede utilizarse para inspeccionar la estructura y los registros de `nodos.db`.
- **Visual Studio Code:** edición y ejecución del código.
- **Git y GitHub:** control de versiones y alojamiento del repositorio.

## 4. Estructura del proyecto

La carpeta principal debe contener los siguientes archivos:

```text
UltimaEntrega/
│
├── app.py
├── db_handler.py
├── grafos.py
├── nodos.db
├── requirements.txt
└── README.md
```

### Función de cada archivo

| Archivo | Descripción |
|---|---|
| `app.py` | Contiene la interfaz de Streamlit, los formularios, los selectores y la presentación de resultados. |
| `db_handler.py` | Administra la conexión con SQLite, crea las tablas, registra conexiones y consulta los datos mediante `JOIN`. |
| `grafos.py` | Define las clases `Nodo` y `Grafo`, administra las conexiones en memoria y ejecuta Dijkstra. |
| `nodos.db` | Base de datos local donde se almacenan los nodos y las conexiones. |
| `requirements.txt` | Lista las dependencias de Python necesarias para ejecutar el proyecto. |
| `README.md` | Explica el proyecto, su instalación y su ejecución. |

> **Importante:** los nombres de los archivos deben coincidir con los imports del código. Como el módulo compartido se llama `grafos.py`, en `db_handler.py` debe utilizarse `from grafos import Grafo`. La aplicación debe guardarse como `app.py` para ejecutar el comando indicado en este documento.

## 5. Diseño de la base de datos

La información se organiza en dos tablas relacionadas:

### Tabla `nodos`

Almacena los nombres de los nodos del grafo.

| Campo | Descripción |
|---|---|
| `id_nodo` | Identificador único del nodo. Es la llave primaria. |
| `nombre` | Nombre del nodo. Es obligatorio y único. |

### Tabla `conexiones`

Almacena las conexiones entre dos nodos y el peso correspondiente.

| Campo | Descripción |
|---|---|
| `id_conexion` | Identificador único de la conexión. Es la llave primaria. |
| `id_origen` | Identificador del nodo de origen. Es una llave foránea. |
| `id_destino` | Identificador del nodo de destino. Es una llave foránea. |
| `peso` | Costo o distancia de la conexión. Debe ser mayor que cero. |

Las tablas están normalizadas: los nombres de los nodos se guardan una sola vez y las conexiones hacen referencia a ellos mediante sus identificadores. Se utilizan llaves primarias, llaves foráneas y restricciones para mantener la integridad de los datos.

Para mostrar los nombres de los nodos asociados con cada conexión, el módulo `db_handler.py` utiliza una consulta `INNER JOIN`. Las instrucciones SQL que reciben datos utilizan parámetros `?` para evitar construir consultas concatenando directamente los valores ingresados.

## 6. Arquitectura y funcionamiento

El programa separa la interfaz, la persistencia y la lógica del grafo:

1. **Interfaz (`app.py`):** presenta las opciones para registrar conexiones, seleccionar origen y destino, calcular rutas y visualizar la red.
2. **Persistencia (`db_handler.py`):** crea y consulta la base de datos SQLite, inserta nodos y conexiones y reconstruye el grafo a partir de los registros.
3. **Lógica (`grafos.py`):** representa los nodos y sus vecinos, valida las conexiones y calcula el camino de menor costo.

La aplicación utiliza `st.session_state` para conservar el objeto del grafo durante la sesión. Después de registrar una conexión correctamente, vuelve a cargar el grafo desde SQLite para mantener actualizada la información en memoria.

## 7. Algoritmo de Dijkstra

Dijkstra permite encontrar el camino de menor costo desde un nodo de origen hasta un nodo de destino cuando los pesos de las conexiones son positivos.

De forma general, el algoritmo:

1. Asigna una distancia inicial de cero al nodo de origen y una distancia infinita a los demás.
2. Utiliza una cola de prioridad para elegir el nodo pendiente con menor distancia.
3. Revisa los vecinos y calcula si pasar por el nodo actual ofrece una ruta de menor costo.
4. Actualiza las distancias y los nodos anteriores cuando encuentra una ruta mejor.
5. Reconstruye el camino desde el destino hasta el origen.

La aplicación muestra la secuencia de nodos que forman la ruta y el costo total. Si no existe un camino entre los nodos seleccionados, informa que no hay una ruta disponible.

## 8. Validaciones y manejo de errores

El proyecto incorpora validaciones para evitar datos incorrectos:

- Los nombres de origen y destino no pueden estar vacíos.
- Se eliminan espacios al inicio y al final de los nombres con `strip()`.
- El origen y el destino deben ser diferentes.
- El peso de una conexión debe ser un número válido y mayor que cero.
- La base de datos utiliza restricciones para proteger la integridad de sus registros.
- Se manejan errores específicos de SQLite y de validación, mostrando mensajes en la interfaz en lugar de interrumpir la aplicación con un traceback.

## 9. Instalación

### Requisitos previos

- Tener Python instalado.
- Tener acceso a una terminal.
- Contar con los archivos del proyecto en una misma carpeta.

### Paso 1. Descargar o clonar el repositorio

Clona el repositorio y entra a la carpeta del proyecto:

```powershell
git clone https://github.com/yuligutierrez0198-lang/UltimaEntrega.git
cd UltimaEntrega
```

Si ya descargaste el repositorio, abre directamente esa carpeta en Visual Studio Code.

### Paso 2. Crear un entorno virtual (opcional, recomendado)

En PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Paso 3. Instalar las dependencias

```powershell
python -m pip install -r requirements.txt
```

`sqlite3` no se instala por separado porque forma parte de la biblioteca estándar de Python.

## 10. Ejecución

Desde la carpeta principal del proyecto, ejecuta:

```powershell
streamlit run app.py
```

Streamlit abrirá la aplicación en el navegador. Si no se abre automáticamente, la terminal mostrará la dirección local para acceder.

## 11. Uso de la aplicación

1. Abre la aplicación desde el navegador.
2. En la sección para registrar conexiones, escribe el nodo de origen, el nodo de destino y el peso de la conexión.
3. Registra la conexión. Los nodos se crean si todavía no existen.
4. En la sección de cálculo de rutas, selecciona el origen y el destino.
5. Solicita el cálculo para consultar la ruta óptima y su costo total.
6. En la vista de red, consulta los nodos y las conexiones representadas gráficamente.

## 12. Inspección de la base de datos con DBeaver

Para revisar la base de datos:

1. Abre DBeaver.
2. Crea una conexión de tipo **SQLite**.
3. Selecciona el archivo `nodos.db` ubicado en la carpeta del proyecto.
4. Abre las tablas `nodos` y `conexiones` para consultar sus registros.
5. Revisa las columnas, llaves primarias y llaves foráneas para verificar la estructura de la base de datos.

La base de datos también puede consultarse con cualquier herramienta compatible con SQLite.

## 13. Alcance y consideraciones

La versión del código revisada permite crear la estructura de SQLite, registrar conexiones, consultar los datos con `JOIN`, reconstruir el grafo y calcular rutas con Dijkstra.

**La importación automática de registros desde un archivo CSV no aparece implementada en los módulos de código compartidos.** Si la entrega requiere migrar datos que ya existían en un CSV, debe agregarse y probarse ese proceso antes de afirmar que la migración automática está terminada.

Asimismo, el código compartido permite registrar conexiones y consultarlas; no se observan operaciones para editar o eliminar conexiones desde la interfaz.

## 14. Reflexión personal

Durante el desarrollo de este proyecto reforcé mis conocimientos sobre la implementación del algoritmo de Dijkstra y comprendí mejor cómo se puede integrar una base de datos SQLite en una aplicación desarrollada con Python y Streamlit.

Una de las partes más importantes fue separar el programa en módulos, ya que esto permite distinguir la interfaz, el manejo de los datos y la lógica del grafo. También aprendí la utilidad de las llaves primarias y foráneas, las restricciones de integridad y las consultas `JOIN` para relacionar información almacenada en distintas tablas.

Me gustó poder visualizar el grafo y observar cómo cambia la ruta óptima dependiendo de los pesos de las conexiones. También considero importante el uso de `st.session_state`, porque permite conservar información durante la interacción con la aplicación.

Como área de mejora, considero que puedo profundizar en las pruebas del programa, mejorar el manejo de errores y completar funciones adicionales para administrar los registros. También sería conveniente implementar y probar la importación de datos desde CSV para que el proceso de migración quede completo.

En general, este proyecto me ayudó a comprender que una aplicación no solo debe funcionar, sino que también debe organizarse correctamente, validar sus datos y facilitar su mantenimiento.

---

**Repositorio del proyecto:**  
https://github.com/yuligutierrez0198-lang/UltimaEntrega
