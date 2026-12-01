
"""
db_handler.py: Módulo para gestionar SQLite y cargar el grafo.

Nombre: Yuli del Carmen Gutiérrez Rodríguez
Clase: Programación III
Profesor: Diego Ayala

Administra las tablas nodos y conexiones, realiza consultas
JOIN y permite reconstruir el grafo desde SQLite.
"""

import sqlite3
import pandas as pd
import streamlit as st
from grafo import Grafo

NODOS_RUTA = "nodos.db"


def inicializar_db() -> None:
    """Crea las tablas normalizadas de la base de datos."""
    try:
        with sqlite3.connect(NODOS_RUTA) as conn:
            conn.execute("PRAGMA foreign_keys = ON")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS nodos (
                    id_nodo INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS conexiones (
                    id_conexion INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_origen INTEGER NOT NULL,
                    id_destino INTEGER NOT NULL,
                    peso REAL NOT NULL CHECK (peso > 0),
                    FOREIGN KEY (id_origen)
                        REFERENCES nodos(id_nodo),
                    FOREIGN KEY (id_destino)
                        REFERENCES nodos(id_nodo),
                    CHECK (id_origen != id_destino)
                )
            """)

            conn.commit()

    except sqlite3.IntegrityError as error:
        st.error(f"Error de integridad al crear las tablas: {error}")
    except sqlite3.OperationalError as error:
        st.error(f"Error al crear las tablas: {error}")


def obtener_nodos() -> list:
    """Obtiene los nombres de los nodos registrados."""
    try:
        with sqlite3.connect(NODOS_RUTA) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT nombre FROM nodos ORDER BY nombre"
            )
            return [fila[0] for fila in cursor.fetchall()]

    except sqlite3.OperationalError as error:
        st.error(f"Error al consultar los nodos: {error}")
        return []
    except sqlite3.DatabaseError as error:
        st.error(f"Error en la base de datos: {error}")
        return []


def insertar_conexion(
    nodo_origen: str,
    nodo_destino: str,
    peso_tramo: float
) -> bool:
    """Registra una conexión y sus nodos si todavía no existen."""
    origen = nodo_origen.strip()
    destino = nodo_destino.strip()

    if not origen or not destino:
        st.warning("Los nombres de los nodos no pueden estar vacíos.")
        return False

    if origen == destino:
        st.warning("El origen y destino deben ser diferentes.")
        return False

    try:
        peso = float(peso_tramo)

        if peso <= 0:
            st.warning("El peso debe ser mayor que cero.")
            return False

        with sqlite3.connect(NODOS_RUTA) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cursor = conn.cursor()

            cursor.execute(
                "INSERT OR IGNORE INTO nodos (nombre) VALUES (?)",
                (origen,)
            )

            cursor.execute(
                "INSERT OR IGNORE INTO nodos (nombre) VALUES (?)",
                (destino,)
            )

            cursor.execute(
                "SELECT id_nodo FROM nodos WHERE nombre = ?",
                (origen,)
            )
            id_origen = cursor.fetchone()[0]

            cursor.execute(
                "SELECT id_nodo FROM nodos WHERE nombre = ?",
                (destino,)
            )
            id_destino = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO conexiones
                (id_origen, id_destino, peso)
                VALUES (?, ?, ?)
            """, (id_origen, id_destino, peso))

            conn.commit()

        st.success("Conexión registrada correctamente.")
        return True

    except ValueError:
        st.error("El peso debe ser un número válido.")
        return False
    except sqlite3.IntegrityError as error:
        st.error(f"Error de integridad: {error}")
        return False
    except sqlite3.OperationalError as error:
        st.error(f"Error al insertar la conexión: {error}")
        return False


def cargar_grafo() -> Grafo:
    """Reconstruye el grafo utilizando una consulta JOIN."""
    inicializar_db()
    grafo = Grafo()

    try:
        with sqlite3.connect(NODOS_RUTA) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    origen.nombre,
                    destino.nombre,
                    conexiones.peso
                FROM conexiones
                INNER JOIN nodos AS origen
                    ON conexiones.id_origen = origen.id_nodo
                INNER JOIN nodos AS destino
                    ON conexiones.id_destino = destino.id_nodo
            """)

            filas = cursor.fetchall()

            for origen, destino, peso in filas:
                grafo.agregar_arista(origen, destino, peso)

        return grafo

    except sqlite3.OperationalError as error:
        st.error(f"Error al consultar las conexiones: {error}")
        return grafo
    except sqlite3.DatabaseError as error:
        st.error(f"Error al cargar la base de datos: {error}")
        return grafo
    except (ValueError, TypeError, AttributeError) as error:
        st.error(f"Error al reconstruir el grafo: {error}")
        return grafo


def dataframe_conexiones() -> pd.DataFrame:
    """Devuelve las conexiones con sus nombres mediante JOIN."""
    try:
        with sqlite3.connect(NODOS_RUTA) as conn:
            consulta = """
                SELECT
                    conexiones.id_conexion,
                    origen.nombre AS origen,
                    destino.nombre AS destino,
                    conexiones.peso
                FROM conexiones
                INNER JOIN nodos AS origen
                    ON conexiones.id_origen = origen.id_nodo
                INNER JOIN nodos AS destino
                    ON conexiones.id_destino = destino.id_nodo
                ORDER BY conexiones.id_conexion
            """

            return pd.read_sql_query(consulta, conn)

    except sqlite3.OperationalError as error:
        st.error(f"Error al consultar las conexiones: {error}")
        return pd.DataFrame()
    except sqlite3.DatabaseError as error:
        st.error(f"Error en la base de datos: {error}")
        return pd.DataFrame()
