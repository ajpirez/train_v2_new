# Detector de texto de IA frente a un modelo que no vio

Proyecto individual del módulo 3 de Experimentación computacional (Pablo Roman Asenjo, USACH). La pregunta es si un detector ya conocido mantiene su F1 cuando los ensayos de prueba vienen de un generador que no estuvo en el entrenamiento.

## Entrega 1 — 17 al 24 de noviembre

Presentación: `presentacion/Semana1_Problema_hipotesis_plan.pptx`.

No se entrena todavía. Esta entrega fija el problema, la hipótesis y el diseño.

**Problema.** Un clasificador entrenado con ensayos de modelos conocidos puede estar reconociendo el estilo de esos modelos, no “texto de IA” en general.

**Solución de referencia.** La competencia de Kaggle *LLM — Detect AI Generated Text* ya está resuelta. El camino que se usa aquí es TF-IDF de palabras (n-gramas de 1 y 2) más regresión logística. Afinar un transformer queda fuera.

**Datos.** [DAIGT V2](https://www.kaggle.com/datasets/thedrcat/daigt-v2-train-dataset). Con la semilla 42 se fija una muestra: 3.400 ensayos humanos de `persuade_corpus` y 1.000 textos de cada familia.

| Familia | Fuente en DAIGT |
| --- | --- |
| GPT | `chat_gpt_moth` |
| Llama | `llama2_chat` |
| Mistral | `mistral7binstruct_v2` |
| Claude | `darragh_claude_v7` |
| Falcon | `falcon_180b_v1` |

**Pregunta.** ¿El F1 de la clase “texto de IA” baja cuando el generador de la prueba no estuvo en el entrenamiento?

**Hipótesis.** H₀: dejar afuera al generador no baja el F1. H₁: el F1 del generador dejado afuera es menor. Wilcoxon de una cola, α = 0,05, sobre diez semillas. También se informa la caída mediana.

**Diseño.** En cada semilla, cada familia se deja afuera por turno. De cada familia, 800 textos entrenan y 200 quedan para probar. De los humanos, 3.200 entrenan y 200 prueban. Las dos pruebas usan esos mismos 200 humanos. La caída de la semilla es el promedio de las cinco familias. Ningún ensayo se usa a la vez para entrenar y para medir.

Regenerar la presentación:

```bash
python presentacion/generar_pptx_semana1.py
```

## Entregas siguientes

| Fecha | Qué se agrega |
| --- | --- |
| 1 dic | `notebooks/01_PoC_preliminar.ipynb`: una familia, una semilla, Colab público. |
| 8 dic | `notebooks/02_experimentos_hipotesis.ipynb`: cincuenta entrenamientos y el Wilcoxon. |
| 15 dic | `notebooks/03_prototipo_final.ipynb`: la caída por familia y el informe. |
