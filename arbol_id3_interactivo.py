# ============================================================
# ID3 INTERACTIVO: Ingresa datos y comprueba los cambios
# ============================================================
import math
from collections import Counter

# Datos iniciales del libro (Tema 10, Ejercicio 36)
DATOS_ORIGINALES = [
    {"edad": "< 18",  "saldo": "bajo",  "tarjeta": "No"},
    {"edad": "< 18",  "saldo": "alto",  "tarjeta": "No"},
    {"edad": "18-25", "saldo": "medio", "tarjeta": "Si"},
    {"edad": "18-25", "saldo": "alto",  "tarjeta": "Si"},
    {"edad": "18-25", "saldo": "medio", "tarjeta": "No"},
]

datos = [fila.copy() for fila in DATOS_ORIGINALES]


def entropia(ejemplos, objetivo="tarjeta"):
    total = len(ejemplos)
    if total == 0:
        return 0.0
    conteos = Counter(e[objetivo] for e in ejemplos)
    return -sum((c / total) * math.log2(c / total) for c in conteos.values())


def ganancia(ejemplos, atributo, objetivo="tarjeta"):
    e_global = entropia(ejemplos, objetivo)
    total = len(ejemplos)
    valores = set(e[atributo] for e in ejemplos)
    e_atr = sum(
        (len(sub) / total) * entropia(sub, objetivo)
        for v in valores
        for sub in [[e for e in ejemplos if e[atributo] == v]]
    )
    return e_global - e_atr


def id3(ejemplos, atributos, objetivo="tarjeta"):
    clases = [e[objetivo] for e in ejemplos]
    if len(set(clases)) == 1:
        return clases[0]
    if not atributos:
        return Counter(clases).most_common(1)[0][0]

    mejor = max(atributos, key=lambda a: ganancia(ejemplos, a, objetivo))
    arbol = {mejor: {}}
    restantes = [a for a in atributos if a != mejor]

    for valor in sorted(set(e[mejor] for e in ejemplos)):
        sub = [e for e in ejemplos if e[mejor] == valor]
        arbol[mejor][valor] = id3(sub, restantes, objetivo)
    return arbol


def mostrar_arbol(arbol, sangria=""):
    if isinstance(arbol, str):
        print(f"{sangria}-> {arbol}")
        return
    for atributo, ramas in arbol.items():
        for valor, subarbol in ramas.items():
            if isinstance(subarbol, str):
                print(f"{sangria}SI {atributo} == '{valor}' -> Tarjeta: {subarbol}")
            else:
                print(f"{sangria}SI {atributo} == '{valor}':")
                mostrar_arbol(subarbol, sangria + "    ")


def predecir(arbol, caso):
    if isinstance(arbol, str):
        return arbol
    atributo = next(iter(arbol))
    valor = caso.get(atributo)
    if valor in arbol[atributo]:
        return predecir(arbol[atributo][valor], caso)
    return "Desconocido (valor no entrenado)"


def mostrar_estado():
    print("\n" + "=" * 55)
    print(f"DATOS ACTUALES ({len(datos)} registros):")
    for i, d in enumerate(datos, 1):
        print(f"  {i}. Edad: {d['edad']:6} | Saldo: {d['saldo']:6} | Tarjeta: {d['tarjeta']}")

    print("\nMÉTRICAS:")
    print(f"  Entropía global: {entropia(datos):.3f}")
    print(f"  Ganancia(edad):  {ganancia(datos, 'edad'):.3f}")
    print(f"  Ganancia(saldo): {ganancia(datos, 'saldo'):.3f}")

    arbol = id3(datos, ["edad", "saldo"])
    print("\nÁRBOL DE DECISIÓN RESULTANTE:")
    mostrar_arbol(arbol, "  ")
    print("=" * 55)
    return arbol


# --- BUCLE INTERACTIVO ---
while True:
    arbol_actual = mostrar_estado()
    print("\nOpciones:")
    print("  [1] Agregar nuevo registro y ver cómo cambia el árbol")
    print("  [2] Probar una predicción con el árbol actual")
    print("  [3] Restaurar datos originales del libro")
    print("  [4] Salir")

    opcion = input("\nElige una opción (1-4): ").strip()

    if opcion == "1":
        edad = input("  Ingresa edad (ej. < 18, 18-25, > 25): ").strip()
        saldo = input("  Ingresa saldo (ej. bajo, medio, alto): ").strip()
        tarjeta = input("  ¿Concede tarjeta? (Si / No): ").strip().capitalize()
        if tarjeta in ("Si", "No") and edad and saldo:
            datos.append({"edad": edad, "saldo": saldo, "tarjeta": tarjeta})
            print("\nRegistro agregado. Recalculando árbol...")
        else:
            print("\nEntrada inválida. Usa 'Si' o 'No' para tarjeta.")

    elif opcion == "2":
        edad = input("  Edad del cliente a evaluar: ").strip()
        saldo = input("  Saldo del cliente a evaluar: ").strip()
        resultado = predecir(arbol_actual, {"edad": edad, "saldo": saldo})
        print(f"\n>>> Predicción del árbol: Tarjeta = {resultado}")

    elif opcion == "3":
        datos = [fila.copy() for fila in DATOS_ORIGINALES]
        print("\nDatos restaurados a los valores originales del libro.")

    elif opcion == "4":
        print("Saliendo...")
        break
    else:
        print("Opción no válida.")