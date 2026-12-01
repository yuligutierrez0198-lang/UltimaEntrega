
"""
grafos.py: Clases para representar grafos y calcular rutas óptimas.

Nombre: Yuli del Carmen Gutiérrez Rodríguez
Código: 211501982
Clase: Programación III
Profesor: Diego Ayala

Este módulo define las clases Nodo y Grafo.
Permite administrar nodos, conexiones y ejecutar
el algoritmo de Dijkstra para encontrar caminos mínimos.

La persistencia de datos se administra exclusivamente
desde el módulo db_handler.py mediante SQLite.
"""

import heapq
from typing import Dict, List, Optional, Tuple


class Nodo:
    """Representa un nodo dentro del grafo."""

    def __init__(self, nombre: str) -> None:
        """
        Inicializa un nodo.

        Args:
            nombre: Nombre que identifica al nodo.
        """
        self.nombre: str = nombre
        self.vecinos: Dict[str, float] = {}


class Grafo:
    """Representa un grafo no dirigido con pesos."""

    def __init__(self) -> None:
        """Inicializa un grafo vacío."""
        self.nodos: Dict[str, Nodo] = {}

    def agregar_nodos(self, nombre: str) -> None:
        """
        Agrega un nodo al grafo si todavía no existe.

        Args:
            nombre: Nombre del nodo que se desea agregar.
        """
        nombre = nombre.strip()

        if not nombre:
            raise ValueError("El nombre del nodo no puede estar vacío.")

        if nombre not in self.nodos:
            self.nodos[nombre] = Nodo(nombre)

    def agregar_conexion(
        self,
        origen: str,
        destino: str,
        peso: float
    ) -> None:
        """
        Agrega una conexión bidireccional entre dos nodos.

        Args:
            origen: Nombre del nodo inicial.
            destino: Nombre del nodo final.
            peso: Costo o distancia de la conexión.

        Raises:
            ValueError: Si los datos de la conexión no son válidos.
        """
        origen = origen.strip()
        destino = destino.strip()

        peso = float(peso)

        if not origen or not destino:
            raise ValueError("Los nombres de los nodos son obligatorios.")

        if origen == destino:
            raise ValueError("Un nodo no puede conectarse consigo mismo.")

        if peso <= 0:
            raise ValueError("El peso debe ser mayor que cero.")

        self.agregar_nodos(origen)
        self.agregar_nodos(destino)

        self.nodos[origen].vecinos[destino] = peso
        self.nodos[destino].vecinos[origen] = peso

    def agregar_arista(
        self,
        origen: str,
        destino: str,
        peso: float
    ) -> None:
        """
        Agrega una arista al grafo.

        Este método permite mantener compatibilidad con
        db_handler.py, que utiliza agregar_arista().
        """
        self.agregar_conexion(origen, destino, peso)

    def dijkstra(
        self,
        inicio: str,
        destino: str
    ) -> Tuple[float, List[str]]:
        """
        Calcula el camino de menor costo mediante Dijkstra.

        Args:
            inicio: Nodo desde donde comienza el recorrido.
            destino: Nodo al que se desea llegar.

        Returns:
            Una tupla con el costo total y la lista de nodos
            que forman el camino más corto.

        Raises:
            ValueError: Si alguno de los nodos no existe.
        """
        inicio = inicio.strip()
        destino = destino.strip()

        if inicio not in self.nodos:
            raise ValueError(
                f"El nodo de origen '{inicio}' no existe."
            )

        if destino not in self.nodos:
            raise ValueError(
                f"El nodo de destino '{destino}' no existe."
            )

        distancias: Dict[str, float] = {
            nombre: float("inf")
            for nombre in self.nodos
        }

        anteriores: Dict[str, Optional[str]] = {
            nombre: None
            for nombre in self.nodos
        }

        distancias[inicio] = 0.0

        # Cola de prioridad para seleccionar la menor distancia.
        pendientes = [(0.0, inicio)]

        while pendientes:

            distancia_actual, nodo_actual = heapq.heappop(
                pendientes
            )

            # Ignoramos registros desactualizados.
            if distancia_actual > distancias[nodo_actual]:
                continue

            # Si llegamos al destino, terminamos.
            if nodo_actual == destino:
                break

            nodo = self.nodos[nodo_actual]

            # Revisamos los vecinos del nodo actual.
            for vecino, peso in nodo.vecinos.items():

                nueva_distancia = distancia_actual + peso

                if nueva_distancia < distancias[vecino]:

                    distancias[vecino] = nueva_distancia
                    anteriores[vecino] = nodo_actual

                    heapq.heappush(
                        pendientes,
                        (nueva_distancia, vecino)
                    )

        # Comprobamos si existe un camino.
        if distancias[destino] == float("inf"):
            return float("inf"), []

        # Reconstruimos el camino más corto.
        camino: List[str] = []
        actual: Optional[str] = destino

        while actual is not None:
            camino.append(actual)
            actual = anteriores[actual]

        camino.reverse()

        return distancias[destino], camino
