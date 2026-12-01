
"""
app.py: Interfaz web para calcular rutas óptimas con Dijkstra.

Nombre: Yuli del Carmen Gutiérrez Rodríguez
Clase: Programación III
Profesor: Diego Ayala

Aplicación desarrollada con Streamlit y SQLite.
Permite registrar conexiones, calcular rutas mínimas y
visualizar gráficamente los caminos encontrados.
"""

import json
import streamlit as st

from db_handler import (
    cargar_grafo,
    insertar_conexion,
    obtener_nodos
)


# ------------------------------------------------------------
# 1. CONFIGURACIÓN DE LA APLICACIÓN
# ------------------------------------------------------------

st.set_page_config(
    page_title="Dijkstra | Ballet Edition",
    page_icon="🩰",
    layout="wide"
)


# ------------------------------------------------------------
# 2. FUNCIONES AUXILIARES
# ------------------------------------------------------------

def generar_grafico(grafo, camino=None):
    """
    Genera un gráfico Graphviz de la red de nodos.

    El camino más corto se representa con color rosa.
    Los nodos de origen y destino también se destacan.
    """

    if camino is None:
        camino = []

    nombres = list(grafo.nodos.keys())

    if not nombres:
        return None

    # Asignamos identificadores internos a los nodos.
    identificadores = {
        nombre: f"n{i}"
        for i, nombre in enumerate(nombres)
    }

    # Identificamos las conexiones que pertenecen a la ruta.
    aristas_camino = {
        frozenset((camino[i], camino[i + 1]))
        for i in range(len(camino) - 1)
    }

    # Construimos el código Graphviz.
    lineas = [
        "graph G {",
        'graph [bgcolor="#FFF7FA", overlap=false, '
        'splines=true, nodesep=0.8, ranksep=1.0];',
        'node [shape=circle, style="filled", '
        'fillcolor="#FCE4EC", color="#D99BB9", '
        'fontcolor="#663B58", fontname="Arial", '
        'fontsize=12, width=0.8, height=0.8];',
        'edge [color="#C7A6B8", fontcolor="#79536B", '
        'fontname="Arial", fontsize=10, penwidth=1.5];'
    ]

    # Agregamos todos los nodos.
    for nombre in nombres:

        identificador = identificadores[nombre]
        etiqueta = json.dumps(str(nombre), ensure_ascii=False)

        if camino and nombre == camino[0]:
            lineas.append(
                f'{identificador} [label={etiqueta}, '
                'fillcolor="#F48FB1", color="#D81B60", '
                'penwidth=3, fontcolor="#4A1831"];'
            )

        elif camino and nombre == camino[-1]:
            lineas.append(
                f'{identificador} [label={etiqueta}, '
                'fillcolor="#F48FB1", color="#D81B60", '
                'penwidth=3, fontcolor="#4A1831"];'
            )

        elif nombre in camino:
            lineas.append(
                f'{identificador} [label={etiqueta}, '
                'fillcolor="#F8BBD0", color="#E91E63", '
                'penwidth=2.5];'
            )

        else:
            lineas.append(
                f'{identificador} [label={etiqueta}];'
            )

    # Agregamos las conexiones sin duplicarlas.
    conexiones_vistas = set()

    for origen, nodo in grafo.nodos.items():

        for destino, peso in nodo.vecinos.items():

            clave = frozenset((origen, destino))

            if clave in conexiones_vistas:
                continue

            conexiones_vistas.add(clave)

            id_origen = identificadores[origen]
            id_destino = identificadores[destino]

            # Comprobamos si la conexión pertenece al camino.
            if clave in aristas_camino:

                lineas.append(
                    f'{id_origen} -- {id_destino} '
                    f'[label="{peso:g}", color="#E91E63", '
                    'fontcolor="#C2185B", penwidth=4.5];'
                )

            else:

                lineas.append(
                    f'{id_origen} -- {id_destino} '
                    f'[label="{peso:g}"];'
                )

    lineas.append("}")

    return "\n".join(lineas)


def actualizar_grafo():
    """Recarga el grafo desde SQLite y actualiza la sesión."""

    st.session_state.grafo = cargar_grafo()


# ------------------------------------------------------------
# 3. INICIALIZACIÓN DEL GRAFO
# ------------------------------------------------------------

if "grafo" not in st.session_state:
    st.session_state.grafo = cargar_grafo()

if "resultado" not in st.session_state:
    st.session_state.resultado = None


# ------------------------------------------------------------
# 4. DISEÑO VISUAL: TEMA BALLET
# ------------------------------------------------------------

st.markdown("""
<style>

/* Fondo general */
.stApp {
    background-color: #FFF7FA;
}

/* Título principal */
.titulo-principal {
    color: #A65D83;
    text-align: center;
    font-size: 38px;
    font-weight: bold;
    margin-bottom: 5px;
}

/* Subtítulo */
.subtitulo {
    color: #987A9D;
    text-align: center;
    font-size: 17px;
    margin-bottom: 25px;
}

/* Encabezados */
h1, h2, h3 {
    color: #A65D83 !important;
}

/* Botones */
.stButton > button {
    background-color: #E8BBD0;
    color: #663B58;
    border-radius: 12px;
    border: 1px solid #D99BB9;
    font-weight: bold;
    padding: 8px 20px;
}

/* Efecto al pasar el cursor */
.stButton > button:hover {
    background-color: #D99BB9;
    color: white;
    border-color: #C77FA3;
}

/* Pestañas */
.stTabs [data-baseweb="tab"] {
    color: #A65D83;
    font-weight: bold;
}

/* Formularios */
div[data-testid="stForm"] {
    background-color: #FFF0F5;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #F0CADB;
}

/* Separadores */
hr {
    border-color: #E8BBD0;
}

</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------
# 5. ENCABEZADO
# ------------------------------------------------------------

st.markdown(
    '<div class="titulo-principal">🩰 DIJKSTRA 🩰</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitulo">'
    'Sistema de rutas y caminos mínimos | Ballet Edition'
    '</div>',
    unsafe_allow_html=True
)

st.markdown("---")


# ------------------------------------------------------------
# 6. CREACIÓN DE PESTAÑAS
# ------------------------------------------------------------

tab1, tab2, tab3 = st.tabs([
    "🌸 Calcular ruta",
    "🎀 Registrar conexiones",
    "🩰 Red de nodos"
])


# ============================================================
# PESTAÑA 1: CALCULAR LA RUTA MÁS CORTA
# ============================================================

with tab1:

    st.header("🌸 Calculadora de rutas")

    st.write(
        "Selecciona el nodo de origen y el nodo de destino "
        "para encontrar el camino más corto utilizando "
        "el algoritmo de Dijkstra."
    )

    nodos_disponibles = obtener_nodos()

    # Verificamos que existan nodos registrados.
    if len(nodos_disponibles) < 2:

        st.warning(
            "Necesitas registrar al menos dos nodos "
            "para calcular una ruta."
        )

    else:

        col1, col2 = st.columns(2)

        with col1:

            inicio = st.selectbox(
                "Nodo de origen",
                options=nodos_disponibles,
                key="origen_ruta"
            )

        with col2:

            destino = st.selectbox(
                "Nodo de destino",
                options=nodos_disponibles,
                key="destino_ruta"
            )

        if st.button(
            "✨ Calcular camino más corto",
            key="calcular"
        ):

            if inicio == destino:

                st.warning(
                    "El origen y el destino deben ser diferentes."
                )

                st.session_state.resultado = None

            else:

                try:

                    # Ejecutamos Dijkstra.
                    costo, camino = st.session_state.grafo.dijkstra(
                        inicio,
                        destino
                    )

                    # Guardamos el resultado.
                    st.session_state.resultado = {
                        "inicio": inicio,
                        "destino": destino,
                        "costo": costo,
                        "camino": camino
                    }

                except KeyError:

                    st.error(
                        "Uno de los nodos no existe en el grafo."
                    )

                    st.session_state.resultado = None

                except ValueError:

                    st.error(
                        "No fue posible calcular la ruta. "
                        "Verifica los datos de entrada."
                    )

                    st.session_state.resultado = None

                except (TypeError, AttributeError) as error:

                    st.error(
                        f"Error al procesar el grafo: {error}"
                    )

                    st.session_state.resultado = None

        # Recuperamos el resultado.
        resultado = st.session_state.resultado

        if resultado is not None:

            st.markdown("---")
            st.subheader("💗 Resultado del recorrido")

            if resultado["camino"]:

                st.success("¡Se encontró una ruta!")

                st.markdown("**Camino más corto:**")

                st.markdown(
                    " ➜ ".join(resultado["camino"])
                )

                st.metric(
                    label="Costo total de la ruta",
                    value=f'{resultado["costo"]:g}'
                )

                st.info(
                    f'Ruta calculada desde {resultado["inicio"]} '
                    f'hasta {resultado["destino"]}.'
                )

                # Visualización gráfica del camino.
                st.markdown("---")
                st.subheader("🌸 Visualización del camino encontrado")

                st.markdown(
                    """
                    <div style="
                        background-color: #FFF0F5;
                        padding: 12px;
                        border-radius: 10px;
                        color: #A65D83;
                    ">
                    💗 El camino más corto está resaltado en rosa.
                    Los demás caminos aparecen en tonos suaves.
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                grafico = generar_grafico(
                    st.session_state.grafo,
                    resultado["camino"]
                )

                if grafico:
                    st.graphviz_chart(
                        grafico,
                        use_container_width=True
                    )

            else:

                st.error(
                    f'No existe una ruta entre '
                    f'{resultado["inicio"]} y '
                    f'{resultado["destino"]}.'
                )


# ============================================================
# PESTAÑA 2: REGISTRAR NUEVAS CONEXIONES
# ============================================================

with tab2:

    st.header("🎀 Registrar una nueva conexión")

    st.write(
        "Agrega dos nodos y el peso de su conexión. "
        "Los datos se almacenarán en la base de datos SQLite "
        "nodos.db."
    )

    with st.form("formulario_conexion"):

        col1, col2, col3 = st.columns(3)

        with col1:

            origen_nuevo = st.text_input(
                "Nodo de origen",
                placeholder="Ejemplo: A"
            )

        with col2:

            destino_nuevo = st.text_input(
                "Nodo de destino",
                placeholder="Ejemplo: B"
            )

        with col3:

            peso_nuevo = st.number_input(
                "Peso de la conexión",
                min_value=0.000001,
                value=1.0,
                step=1.0
            )

        guardar = st.form_submit_button(
            "💗 Guardar conexión"
        )

    if guardar:

        origen_nuevo = origen_nuevo.strip()
        destino_nuevo = destino_nuevo.strip()

        if not origen_nuevo or not destino_nuevo:

            st.warning(
                "Debes ingresar ambos nodos."
            )

        elif origen_nuevo == destino_nuevo:

            st.warning(
                "El origen y el destino deben ser diferentes."
            )

        else:

            grafo = st.session_state.grafo

            conexion_existente = (
                origen_nuevo in grafo.nodos
                and destino_nuevo in grafo.nodos[origen_nuevo].vecinos
            )

            if conexion_existente:

                st.warning(
                    "Esta conexión ya existe. "
                    "No se registró nuevamente."
                )

            else:

                try:

                    # Guardamos los datos directamente en SQLite.
                    guardado = insertar_conexion(
                        origen_nuevo,
                        destino_nuevo,
                        peso_nuevo
                    )

                    if guardado:

                        # Actualizamos el grafo desde la base de datos.
                        actualizar_grafo()

                        # Limpiamos el resultado anterior.
                        st.session_state.resultado = None

                        st.success(
                            "¡Conexión registrada correctamente!"
                        )

                        st.write(f"**Origen:** {origen_nuevo}")
                        st.write(f"**Destino:** {destino_nuevo}")
                        st.write(f"**Peso:** {peso_nuevo:g}")

                        st.rerun()

                except ValueError as error:

                    st.warning(
                        f"Verifica los datos ingresados: {error}"
                    )

                except (TypeError, AttributeError) as error:

                    st.error(
                        f"Error al actualizar el grafo: {error}"
                    )


# ============================================================
# PESTAÑA 3: VISUALIZAR LA RED DE NODOS
# ============================================================

with tab3:

    st.header("🩰 Visualización de la red")

    st.write(
        "Consulta los nodos y conexiones que actualmente "
        "forman parte del grafo."
    )

    grafo = st.session_state.grafo

    lista_nodos = list(grafo.nodos.keys())

    # --------------------------------------------------------
    # TABLA DE NODOS
    # --------------------------------------------------------

    st.subheader("🌸 Nodos registrados")

    if lista_nodos:

        filas_nodos = [
            {"Nombre del nodo": nombre}
            for nombre in lista_nodos
        ]

        st.dataframe(
            filas_nodos,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Todavía no hay nodos registrados.")

    st.metric(
        "Total de nodos",
        len(lista_nodos)
    )

    st.markdown("---")

    # --------------------------------------------------------
    # TABLA DE CONEXIONES
    # --------------------------------------------------------

    st.subheader("🎀 Conexiones registradas")

    lista_conexiones = []
    conexiones_vistas = set()

    for origen, nodo in grafo.nodos.items():

        for destino, peso in nodo.vecinos.items():

            clave = frozenset((origen, destino))

            if clave not in conexiones_vistas:

                conexiones_vistas.add(clave)

                lista_conexiones.append({
                    "Origen": origen,
                    "Destino": destino,
                    "Peso": peso
                })

    if lista_conexiones:

        st.dataframe(
            lista_conexiones,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Todavía no hay conexiones registradas.")

    st.metric(
        "Total de conexiones",
        len(lista_conexiones)
    )

    st.markdown("---")

    # --------------------------------------------------------
    # GRÁFICO GENERAL DE LA RED
    # --------------------------------------------------------

    st.subheader("💗 Mapa de la red de nodos")

    resultado = st.session_state.resultado

    if resultado is not None and resultado["camino"]:

        st.info(
            "Se muestra la última ruta calculada, "
            "resaltada en rosa."
        )

        grafico = generar_grafico(
            grafo,
            resultado["camino"]
        )

    else:

        st.write(
            "Esta es la red completa. Cuando calcules una ruta, "
            "el camino seleccionado aparecerá resaltado en rosa."
        )

        grafico = generar_grafico(grafo)

    if grafico:

        st.graphviz_chart(
            grafico,
            use_container_width=True
        )

    # --------------------------------------------------------
    # INFORMACIÓN DEL PROYECTO
    # --------------------------------------------------------

    with st.expander("💗 Información del proyecto"):

        st.write(
            "Este sistema utiliza el algoritmo de Dijkstra "
            "para encontrar el camino de menor costo entre "
            "dos nodos de una red."
        )

        st.write(
            "Los nodos representan puntos de conexión y "
            "los pesos representan el costo de desplazamiento "
            "entre ellos."
        )

        st.write(
            "La información se almacena en la base de datos "
            "relacional nodos.db mediante SQLite."
        )

        st.write(
            "El grafo permanece en memoria mediante "
            "st.session_state durante la sesión."
        )


# ------------------------------------------------------------
# 7. PIE DE PÁGINA
# ------------------------------------------------------------

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align: center;
        color: #A65D83;
        padding: 15px;
        font-size: 14px;
    ">
        🩰 Proyecto de Programación III 🩰<br>
        Algoritmo de Dijkstra | Ballet Edition<br>
        Yuli del Carmen Gutiérrez Rodríguez
    </div>
    """,
    unsafe_allow_html=True
)
