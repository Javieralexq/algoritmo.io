@'
# EJEMPLO 1: Red Bayesiana de la Alarma (Tema 7)
P_R = {'si': 0.001, 'no': 0.999}
P_T = {'si': 0.002, 'no': 0.998}
P_A = {('si', 'si'): 0.95, ('si', 'no'): 0.94, ('no', 'si'): 0.29, ('no', 'no'): 0.001}
P_M = {'si': 0.7, 'no': 0.01}
P_J = {'si': 0.9, 'no': 0.05}

def P_cond(v, p_si):
    return p_si if v == 'si' else 1 - p_si

def P(r, t, a, m, j):
    return P_R[r] * P_T[t] * P_cond(a, P_A[(r, t)]) * P_cond(m, P_M[a]) * P_cond(j, P_J[a])

def f(r, a, m, j):
    suma_T = P_T['si'] * P_cond(a, P_A[(r, 'si')]) + P_T['no'] * P_cond(a, P_A[(r, 'no')])
    return P_R[r] * suma_T * P_cond(m, P_M[a]) * P_cond(j, P_J[a])

n1 = sum(P('si', t, 'si', 'si', 'no') for t in ['si', 'no'])
x1 = sum(P('no', t, 'si', 'si', 'no') for t in ['si', 'no'])
P_enum = n1 / (n1 + x1)

n2, x2 = f('si', 'si', 'si', 'no'), f('no', 'si', 'si', 'no')
P_elim = n2 / (n2 + x2)

desc = "P(R=si | A=si, M=si, J=no)"
print(f"Enumeracion:        {desc} = {P_enum:.4f} ({P_enum*100:.2f}%)")
print(f"Eliminacion de Var: {desc} = {P_elim:.4f} ({P_elim*100:.2f}%)")
'@ | Set-Content -Path modulo3/alarma.py -Encoding UTF8; python modulo3/alarma.py