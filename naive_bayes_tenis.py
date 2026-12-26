# ============================================================
# EJEMPLO 2: Naive Bayes y Evaluación de Modelos (Tema 9)
# ============================================================
from sklearn.naive_bayes import CategoricalNB
from sklearn import metrics
import matplotlib.pyplot as plt

# 1. Datos de entrenamiento (mapeados a números)
# Clima: 0 = Lluvia, 1 = Nublado, 2 = Sol
Atributos = [[2], [1], [0], [0], [2], [2], [1], [0], [1], [1]]
# Juegan: 0 = No, 1 = Sí
Clases = [0, 1, 1, 0, 1, 1, 1, 0, 1, 1]

# 2. Entrenamiento del modelo Naive Bayes
modelo_nb = CategoricalNB()
modelo_nb.fit(Atributos, Clases)

# 3. Inferencia: ¿Se juega si hace sol (2)? ¿Y si llueve (0)?
Preguntas = [[2], [0]]
Predicciones = modelo_nb.predict(Preguntas)

nombres_clima = {0: "Lluvia", 1: "Nublado", 2: "Sol"}
for pregunta, prediccion in zip(Preguntas, Predicciones):
    clima = nombres_clima[pregunta[0]]
    resultado = "Sí" if prediccion == 1 else "No"
    print(f"Clima: {clima} ({pregunta[0]}) -> ¿Se juega?: {resultado} ({prediccion})")

# 4. Evaluación del modelo
# NOTA DEL LIBRO: Evaluar con los mismos datos de entrenamiento es solo para este ejemplo;
# en proyectos reales se deben separar datos de entrenamiento y prueba.
P_todo = modelo_nb.predict(Atributos)

accuracy = metrics.accuracy_score(Clases, P_todo)
precision = metrics.precision_score(Clases, P_todo)
recall = metrics.recall_score(Clases, P_todo)
f1 = metrics.f1_score(Clases, P_todo)
matrix = metrics.confusion_matrix(Clases, P_todo)

print(f"\nExactitud (Accuracy):    {accuracy:.2f}")
print(f"Precisión (Precision):   {precision:.2f}")
print(f"Sensibilidad (Recall):   {recall:.2f}")
print(f"F1-Score:                {f1:.2f}")
print(f"\nMatriz de Confusión:\n{matrix}")

# 5. Curva ROC y AUC
# [:, 1] toma la probabilidad predicha para la clase positiva (1 = Sí se juega)
probabilidades = modelo_nb.predict_proba(Atributos)[:, 1]
fpr, tpr, thresholds = metrics.roc_curve(Clases, probabilidades)
auc = metrics.roc_auc_score(Clases, probabilidades)

print(f"\nAUC: {auc:.2f}")

# Dibujar curva ROC
plt.figure()
plt.plot(fpr, tpr, label=f'ROC curve (AUC = {auc:.2f})')
plt.plot([0, 1], [0, 1], 'k--')  # Diagonal de referencia (azar)
plt.xlabel('Tasa de Falsos Positivos (FPR)')
plt.ylabel('Tasa de Verdaderos Positivos (TPR)')
plt.title('Curva ROC - Naive Bayes (Tenis)')
plt.legend(loc='lower right')
plt.show()