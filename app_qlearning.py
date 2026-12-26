import os
import pandas as pd
import psycopg
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Simulador Q-Learning + PostgreSQL", layout="wide")

# ============================================================
# CONFIGURACIÓN DE CONEXIÓN A POSTGRESQL
# ============================================================
PG_HOST = "localhost"
PG_PORT = 5432
PG_DB = "ia_ciberseguridad"
PG_USER = "postgres"
PG_PASSWORD = os.getenv("PGPASSWORD", "1ng3n13r1A@@")  # <-- Coloca aquí tu clave de pgAdmin 4

DATOS_LIBRO = [
    ("S0", "a", "S1", 2.0),
    ("S0", "b", "S2", -3.0),
    ("S1", "b", "S3", -1.0),
    ("S2", "a", "S1", 6.0),
    ("S2", "b", "S4", 10.0),
    ("S3", "a", "S1", -3.0),
    ("S3", "b", "S4", 6.0),
]


def conectar():
    return psycopg.connect(
        host=PG_HOST,
        port=PG_PORT,
        dbname=PG_DB,
        user=PG_USER,
        password=PG_PASSWORD,
    )


def leer_bd():
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT estado, accion, estado_siguiente, recompensa "
                "FROM entorno ORDER BY estado, accion;"
            )
            df_entorno = pd.DataFrame(
                cur.fetchall(),
                columns=["estado", "accion", "estado_siguiente", "recompensa"],
            )
            df_entorno["recompensa"] = df_entorno["recompensa"].astype(float)

            cur.execute(
                "SELECT estado, accion, valor_q "
                "FROM q_table ORDER BY estado, accion;"
            )
            df_q = pd.DataFrame(
                cur.fetchall(),
                columns=["estado", "accion", "valor_q"],
            )
            df_q["valor_q"] = df_q["valor_q"].astype(float)
    return df_entorno, df_q


def guardar_entorno(df_editado: pd.DataFrame):
    with conectar() as conn:
        with conn.cursor() as cur:
            for _, row in df_editado.iterrows():
                cur.execute(
                    """
                    UPDATE entorno
                    SET estado_siguiente = %s, recompensa = %s::numeric
                    WHERE estado = %s AND accion = %s;
                    """,
                    (
                        str(row["estado_siguiente"]),
                        float(row["recompensa"]),
                        str(row["estado"]),
                        str(row["accion"]),
                    ),
                )
        conn.commit()


def entrenar_bd(episodios: int, alpha: float, gamma: float, epsilon: float):
    with conectar() as conn:
        with conn.cursor() as cur:
            # Conversión explícita de tipos para coincidir con PostgreSQL
            cur.execute(
                "CALL entrenar_q_learning(%s::int, %s::numeric, %s::numeric, %s::numeric);",
                (int(episodios), float(alpha), float(gamma), float(epsilon)),
            )
        conn.commit()


def reiniciar_q(q_init: float):
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE q_table SET valor_q = %s::numeric;", (float(q_init),))
        conn.commit()


def restaurar_libro():
    with conectar() as conn:
        with conn.cursor() as cur:
            for estado, accion, sig, r in DATOS_LIBRO:
                cur.execute(
                    """
                    UPDATE entorno
                    SET estado_siguiente = %s, recompensa = %s::numeric
                    WHERE estado = %s AND accion = %s;
                    """,
                    (sig, r, estado, accion),
                )
            cur.execute("UPDATE q_table SET valor_q = 0;")
        conn.commit()


def calcular_ruta_optima(df_entorno: pd.DataFrame, df_q: pd.DataFrame):
    mejores_idx = df_q.groupby("estado")["valor_q"].idxmax()
    politica = df_q.loc[mejores_idx].set_index("estado")["accion"].to_dict()
    transiciones = {
        (r["estado"], r["accion"]): (r["estado_siguiente"], r["recompensa"])
        for _, r in df_entorno.iterrows()
    }

    estado = "S0"
    ruta = [estado]
    recompensa_total = 0.0
    visitados = set()

    while estado != "S4" and estado in politica and estado not in visitados:
        visitados.add(estado)
        accion = politica[estado]
        if (estado, accion) not in transiciones:
            break
        sig, r = transiciones[(estado, accion)]
        recompensa_total += r
        ruta.append(f"--({accion}, r={r:g})--> {sig}")
        estado = sig

    return " ".join(ruta), recompensa_total, (estado == "S4")


def generar_svg(df_entorno: pd.DataFrame, df_q: pd.DataFrame) -> str:
    pos = {
        "S0": (100, 140),
        "S1": (320, 65),
        "S2": (320, 215),
        "S3": (560, 65),
        "S4": (700, 185),
    }
    q_map = {(r["estado"], r["accion"]): r["valor_q"] for _, r in df_q.iterrows()}
    mejores = df_q.groupby("estado")["valor_q"].max().to_dict()

    svg = [
        '<svg viewBox="0 0 800 280" style="width:100%; height:290px; background:#0b1120; '
        'border-radius:10px; border:1px solid #334155; font-family:Segoe UI,sans-serif;">',
        "<defs>",
        '<marker id="arrow-gray" viewBox="0 0 10 10" refX="26" refY="5" markerWidth="7" '
        'markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#64748b"/></marker>',
        '<marker id="arrow-green" viewBox="0 0 10 10" refX="26" refY="5" markerWidth="7" '
        'markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#34d399"/></marker>',
        "</defs>",
    ]

    for _, row in df_entorno.iterrows():
        e, a, sig, r = row["estado"], row["accion"], row["estado_siguiente"], row["recompensa"]
        if e not in pos or sig not in pos:
            continue
        x1, y1 = pos[e]
        x2, y2 = pos[sig]
        q_val = q_map.get((e, a), 0.0)
        es_opt = q_val == mejores.get(e)
        color = "#34d399" if es_opt else "#64748b"
        marker = "url(#arrow-green)" if es_opt else "url(#arrow-gray)"
        sw = 3 if es_opt else 1.8

        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        dist = (dx**2 + dy**2) ** 0.5 or 1
        offset = -24 if (e, sig) in [("S1", "S3"), ("S3", "S1")] else 0
        cx, cy = mx - (dy / dist) * offset, my + (dx / dist) * offset

        svg.append(
            f'<path d="M {x1} {y1} Q {cx} {cy} {x2} {y2}" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" marker-end="{marker}"/>'
        )
        lx, ly = (cx, cy - 6) if offset else (mx, my - 8)
        etiqueta = f"{a} / r={r:g} | Q={q_val:.1f}"
        text_color = "#6ee7b7" if es_opt else "#cbd5e1"
        svg.append(
            f'<rect x="{lx-62}" y="{ly-12}" width="124" height="18" rx="4" '
            f'fill="#0f172a" stroke="{color}" stroke-width="0.8"/>'
        )
        svg.append(
            f'<text x="{lx}" y="{ly+1}" text-anchor="middle" fill="{text_color}" '
            f'font-size="11" font-weight="600">{etiqueta}</text>'
        )

    for nombre, (x, y) in pos.items():
        fill = "#065f46" if nombre == "S4" else ("#0369a1" if nombre == "S0" else "#1e293b")
        stroke = "#34d399" if nombre == "S4" else "#38bdf8"
        svg.append(f'<circle cx="{x}" cy="{y}" r="24" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
        svg.append(
            f'<text x="{x}" y="{y+5}" text-anchor="middle" fill="#f8fafc" '
            f'font-size="14" font-weight="bold">{nombre}</text>'
        )

    svg.append("</svg>")
    return "".join(svg)


# ============================================================
# INTERFAZ STREAMLIT
# ============================================================
st.title("Simulador Q-Learning conectado a PostgreSQL")

with st.sidebar:
    st.header("Hiperparámetros")
    episodios = st.number_input("Episodios", min_value=1, max_value=5000, value=100, step=10)
    alpha = st.slider("Alpha (Tasa de aprendizaje)", 0.05, 1.0, 0.5, 0.05)
    gamma = st.slider("Gamma (Descuento)", 0.0, 1.0, 1.0, 0.05)
    epsilon = st.slider("Epsilon (Exploración)", 0.0, 1.0, 0.3, 0.05)
    q_init = st.number_input("Valor Q inicial", value=0.0, step=1.0)

    st.divider()
    if st.button("Entrenar en PostgreSQL", type="primary", use_container_width=True):
        try:
            entrenar_bd(int(episodios), float(alpha), float(gamma), float(epsilon))
            st.toast("Entrenamiento completado en PostgreSQL")
            st.rerun()
        except Exception as e:
            st.error(f"Error al entrenar: {e}")

    if st.button("Reiniciar Tabla Q", use_container_width=True):
        try:
            reiniciar_q(float(q_init))
            st.toast("Tabla Q reiniciada")
            st.rerun()
        except Exception as e:
            st.error(f"Error al reiniciar: {e}")

    if st.button("Restaurar Datos del Libro", use_container_width=True):
        try:
            restaurar_libro()
            st.toast("Datos originales restaurados")
            st.rerun()
        except Exception as e:
            st.error(f"Error al restaurar: {e}")

    if st.button("Recargar desde PostgreSQL", use_container_width=True):
        st.rerun()

try:
    df_entorno, df_q = leer_bd()

    # Resumen de política óptima
    ruta_texto, rec_total, llego_meta = calcular_ruta_optima(df_entorno, df_q)
    if llego_meta:
        st.success(f"**Ruta óptima actual (π*):** `{ruta_texto}` | **Recompensa total:** `{rec_total:g}`")
    else:
        st.warning(f"**Ruta actual (sin llegar a S4):** `{ruta_texto}` — Entrena más episodios o ajusta recompensas.")

    # Gráfico en vivo
    st.subheader("Gráfico del Entorno y Política Óptima (π*)")
    components.html(generar_svg(df_entorno, df_q), height=305)

    # Tablas lado a lado
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("1. Tabla `entorno` (Editable)")
        df_editado = st.data_editor(
            df_entorno,
            use_container_width=True,
            hide_index=True,
            disabled=["estado", "accion"],
            column_config={
                "estado_siguiente": st.column_config.SelectboxColumn(
                    "estado_siguiente",
                    options=["S0", "S1", "S2", "S3", "S4"],
                    required=True,
                ),
                "recompensa": st.column_config.NumberColumn(
                    "recompensa", step=1.0, required=True
                ),
            },
        )
        if st.button("Guardar cambios en PostgreSQL", use_container_width=True):
            guardar_entorno(df_editado)
            st.toast("Entorno guardado en PostgreSQL")
            st.rerun()

    with col2:
        st.subheader("2. Tabla `q_table` y Política Óptima")
        mejores = df_q.groupby("estado")["valor_q"].transform("max")
        df_q_vista = df_q.copy()
        df_q_vista["óptima"] = df_q_vista["valor_q"].eq(mejores).map({True: "Sí (π*)", False: "-"})
        st.dataframe(df_q_vista, use_container_width=True, hide_index=True)

except Exception as e:
    st.error(f"Error de conexión con PostgreSQL: {e}")