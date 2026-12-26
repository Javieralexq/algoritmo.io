from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
import psycopg
from pathlib import Path

app = FastAPI()

# Cambia TU_CONTRASEÑA por tu clave de PostgreSQL
CONEXION = (
    "host=localhost "
    "port=5432 "
    "dbname=ia_ciberseguridad "
    "user=postgres "
    "password=TU_CONTRASEÑA"
)

HTML_PATH = Path(__file__).parent / "qlearning_simulador.html"


class CambioEntorno(BaseModel):
    estado: str
    accion: str
    estado_siguiente: str
    recompensa: float


class ParamsEntrenar(BaseModel):
    episodios: int = 100
    alpha: float = 0.5
    gamma: float = 1.0
    epsilon: float = 0.3


class ParamsReiniciar(BaseModel):
    q_init: float = 0.0


@app.get("/")
def inicio():
    return FileResponse(HTML_PATH)


@app.get("/api/datos")
def obtener_datos():
    with psycopg.connect(CONEXION) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT estado, accion, estado_siguiente, recompensa FROM entorno ORDER BY estado, accion;")
            entorno = [
                {"estado": r[0], "accion": r[1], "sig": r[2], "r": float(r[3])}
                for r in cur.fetchall()
            ]
            cur.execute("SELECT estado, accion, valor_q FROM q_table ORDER BY estado, accion;")
            q_table = [
                {"estado": r[0], "accion": r[1], "valor_q": float(r[2])}
                for r in cur.fetchall()
            ]
    return {"entorno": entorno, "q_table": q_table}


@app.post("/api/entorno")
def actualizar_entorno(cambio: CambioEntorno):
    with psycopg.connect(CONEXION) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE entorno
                SET estado_siguiente = %s, recompensa = %s
                WHERE estado = %s AND accion = %s;
                """,
                (cambio.estado_siguiente, cambio.recompensa, cambio.estado, cambio.accion),
            )
        conn.commit()
    return {"ok": True}


@app.post("/api/entrenar")
def entrenar(p: ParamsEntrenar):
    with psycopg.connect(CONEXION) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "CALL entrenar_q_learning(%s, %s, %s, %s);",
                (p.episodios, p.alpha, p.gamma, p.epsilon),
            )
        conn.commit()
    return obtener_datos()


@app.post("/api/reiniciar")
def reiniciar(p: ParamsReiniciar):
    with psycopg.connect(CONEXION) as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE q_table SET valor_q = %s;", (p.q_init,))
        conn.commit()
    return obtener_datos()


@app.post("/api/restaurar")
def restaurar_libro():
    datos_libro = [
        ("S0", "a", "S1", 2),
        ("S0", "b", "S2", -3),
        ("S1", "b", "S3", -1),
        ("S2", "a", "S1", 6),
        ("S2", "b", "S4", 10),
        ("S3", "a", "S1", -3),
        ("S3", "b", "S4", 6),
    ]
    with psycopg.connect(CONEXION) as conn:
        with conn.cursor() as cur:
            for estado, accion, sig, r in datos_libro:
                cur.execute(
                    """
                    UPDATE entorno
                    SET estado_siguiente = %s, recompensa = %s
                    WHERE estado = %s AND accion = %s;
                    """,
                    (sig, r, estado, accion),
                )
            cur.execute("UPDATE q_table SET valor_q = 0;")
        conn.commit()
    return obtener_datos()