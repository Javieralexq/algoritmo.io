import psycopg

# 1. Datos de conexión a PostgreSQL
CONEXION = (
    "host=localhost "
    "port=5432 "
    "dbname=ia_ciberseguridad "
    "user=postgres "
    "password=1ng3n13r1A@@"
)

# 2. Conectar, entrenar el agente y consultar resultados
with psycopg.connect(CONEXION) as conn:
    with conn.cursor() as cur:
        # Reiniciar la tabla Q a 0
        cur.execute("UPDATE q_table SET valor_q = 0;")

        # Ejecutar el procedimiento almacenado de Q-Learning en PostgreSQL
        cur.execute("CALL entrenar_q_learning(100, 0.5, 1.0, 0.3);")
        conn.commit()

        # Leer la tabla Q actualizada
        cur.execute("SELECT estado, accion, valor_q FROM q_table ORDER BY estado, accion;")
        filas = cur.fetchall()

        print("=== TABLA Q DESDE POSTGRESQL ===")
        for estado, accion, valor_q in filas:
            print(f"Estado: {estado} | Acción: {accion} | Valor Q: {valor_q}")

        # Leer la mejor acción por estado (política óptima)
        cur.execute("""
            SELECT DISTINCT ON (estado) estado, accion, valor_q
            FROM q_table
            ORDER BY estado, valor_q DESC;
        """)
        print("\n=== POLÍTICA ÓPTIMA APRENDIDA ===")
        for estado, accion, valor_q in cur.fetchall():
            print(f"En {estado} -> elegir '{accion}' (Q = {valor_q})")