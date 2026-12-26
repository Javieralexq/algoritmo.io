# ==========================================
# EJEMPLO 1: Red Bayesiana de la Alarma (Tema 7)
# ==========================================

# 1. Tablas de Probabilidad Condicional (CPT) y marginales
P_R = {'si': 0.001, 'no': 0.999}  # Probabilidad de Robo
P_T = {'si': 0.002, 'no': 0.998}  # Probabilidad de Temblor

# P(Alarma = si | Robo, Temblor)
P_A = {
    ('si', 'si'): 0.95,
    ('si', 'no'): 0.94,
    ('no', 'si'): 0.29,
    ('no', 'no'): 0.001
}

P_M = {'si': 0.7, 'no': 0.01}  # P(Mary llama = si | Alarma)
P_J = {'si': 0.9, 'no': 0.05}  # P(John llama = si | Alarma)


# Función auxiliar para probabilidades binarias ('si' / 'no')
def P_cond(v, p_si):
    return p_si if v == 'si' else 1 - p_si


# 2. Probabilidad conjunta completa: P(R, T, A, M, J)
def P(r, t, a, m, j):
    return (
        P_R[r]
        * P_T[t]
        * P_cond(a, P_A[(r, t)])
        * P_cond(m, P_M[a])
        * P_cond(j, P_J[a])
    )


# 3. Factor f(R, A, M, J) eliminando (marginalizando) la variable oculta T
def f(r, a, m, j):
    suma_T = (
        P_T['si'] * P_cond(a, P_A[(r, 'si')])
        + P_T['no'] * P_cond(a, P_A[(r, 'no')])
    )
    return (
        P_R[r]
        * suma_T
        * P_cond(m, P_M[a])
        * P_cond(j, P_J[a])
    )


# --- EJECUCIÓN DE LA CONSULTA ---
# Queremos calcular: P(R=si | A=si, M=si, J=no)

# Método A: Cálculo por Enumeración
n1 = sum(P('si', t, 'si', 'si', 'no') for t in ['si', 'no'])
x1 = sum(P('no', t, 'si', 'si', 'no') for t in ['si', 'no'])
P_enum = n1 / (n1 + x1)

# Método B: Cálculo por Eliminación de Variables
n2 = f('si', 'si', 'si', 'no')
x2 = f('no', 'si', 'si', 'no')
P_elim = n2 / (n2 + x2)

desc = "P(R=si | A=si, M=si, J=no)"
print(f"Enumeración:        {desc} = {P_enum:.4f} ({P_enum*100:.2f}%)")
print(f"Eliminación de Var: {desc} = {P_elim:.4f} ({P_elim*100:.2f}%)")
```[cite: 60, 61, 215]

---

### Cómo ejecutarlo y qué debes observar

1. En la terminal de VS Code, ejecuta:
   ```powershell
   python modulo3_bayes/alarma.py