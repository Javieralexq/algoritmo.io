# ============================================================
# EJEMPLO 3: Árbol de Decisión - Algoritmo ID3 (Tema 10)
# ============================================================
import math
from collections import Counter

# 1. Datos del problema (Tabla del libro, pág. 69 / Ejercicio 36)
datos = [
    {"edad": "< 18",  "saldo": "bajo",  "tarjeta": "No"},
    {"edad": "< 18",  "saldo": "alto",  "tarjeta": "No"},
    {"edad": "18-25", "saldo": "medio", "tarjeta": "Si"},
    {"edad": "18-25", "saldo": "alto",  "tarjeta": "Si"},
    {"edad": "18-25", "saldo": "medio", "tarjeta": "No"},
]


# 2. Función de Entropía de Shannon: E(C) = - sum(p * log2(p))
def entropia(ejemplos, objetivo="tarjeta"):
    total = len(ejemplos)
    if total == 0:
        return 0.0
    conteos = Counter(e[objetivo] for e in ejemplos)
    return -sum((c / total) * math.log2(c / total) for c in conteos.values())


# 3. Función de Ganancia de Información para un atributo
def ganancia(ejemplos, atributo, objetivo="tarjeta"):
    e_global = entropia(ejemplos, objetivo)
    total = len(ejemplos)
    valores = set(e[atributo] for e in ejemplos)

    e_atributo = 0.0
    for v in valores:
        subconjunto = [e for e in ejemplos if e[atributo] == v]
        e_atributo += (len(subconjunto) / total) * entropia(subconjunto, objetivo)

    return e_global - e_atributo


# 4. Algoritmo ID3 recursivo
def id3(ejemplos, atributos, objetivo="tarjeta"):
    clases = [e[objetivo] for e in ejemplos]

    # Caso base 1: todos los ejemplos son de la misma clase
    if len(set(clases)) == 1:
        return clases[0]

    # Caso base 2: no quedan atributos -> devolver la clase mayoritaria
    if not atributos:
        return Counter(clases).most_common(1)[0][0]

    # Elegir el atributo con mayor ganancia
    mejor = max(atributos, key=lambda a: ganancia(ejemplos, a, objetivo))
    arbol = {mejor: {}}

    restantes = [a for a in atributos if a != mejor]
    for valor in sorted(set(e[mejor] for e in ejemplos)):
        subconjunto = [e for e in ejemplos if e[mejor] == valor]
        arbol[mejor][valor] = id3(subconjunto, restantes, objetivo)

    return arbol


# --- EJECUCIÓN ---
print(f"Entropía global: {entropia(datos):.2f}")
for atr in ["edad", "saldo"]:
    print(f"Ganancia({atr}): {ganancia(datos, atr):.2f}")

arbol_aprendido = id3(datos, ["edad", "saldo"])
print("\nÁrbol de decisión aprendido:")
print(arbol_aprendido)