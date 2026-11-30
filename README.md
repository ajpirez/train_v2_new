# Detector de texto de IA frente a un modelo que no vio

Proyecto individual del módulo 3 de Experimentación computacional (Pablo Roman Asenjo, USACH).

## Objetivo general

Medir si la nota (F1) de un detector de texto de IA baja cuando la prueba usa un modelo de IA que no estuvo en el entrenamiento.

## Estructura del repo

```
proyecto_pablo/
├── notebooks/01_PoC_preliminar.ipynb   # Entrega 2
├── src/
│   ├── data_loader.py
│   ├── models.py
│   └── stats_tests.py                 # para Entrega 3
├── data/raw/                          # poner aquí train_v2_drcat_02.csv
├── results/metrics_summary.csv
├── semana_2/                          # presentación Entrega 2
├── presentacion/                      # presentación Entrega 1
└── requirements.txt
```

## Datos (DAIGT V2)

1. Descarga: https://www.kaggle.com/datasets/thedrcat/daigt-v2-train-dataset  
2. Deja el CSV como `data/raw/train_v2_drcat_02.csv`  
3. O súbelo a Drive (público) y define `DRIVE_FILE_ID` en Colab.

Para probar el código sin Kaggle (solo desarrollo local):

```bash
python scripts/make_smoke_csv.py
```

Ese CSV sintético **no** reemplaza DAIGT en la entrega real.

## Entrega 1 — 17–24 nov

- `presentacion/Semana1_Problema_hipotesis_plan.pptx`

## Entrega 2 — 1 dic (PoC)

Presentación: `semana_2/Semana2_PoC_preliminar.pptx`  
Notebook: `notebooks/01_PoC_preliminar.ipynb`

**Qué hace el PoC**
1. Deja afuera 1 IA (Claude por defecto).
2. Entrena TF-IDF + regresión logística con personas + las otras 4.
3. Calcula F1 visto, F1 no visto y la caída.
4. Guarda `results/metrics_summary.csv`.

En Colab: abre la notebook, cambia `REPO_URL` a tu GitHub, sube el CSV o pon `DRIVE_FILE_ID`, y haz **Runtime → Run all**.

## Entregas siguientes

| Fecha | Qué |
| --- | --- |
| 8 dic | 50 corridas + Wilcoxon (`02_experimentos_hipotesis.ipynb`) |
| 15 dic | Prototipo final + informe |

## Familias

| Familia | Fuente DAIGT |
| --- | --- |
| GPT | `chat_gpt_moth` |
| Llama | `llama2_chat` |
| Mistral | `mistral7binstruct_v2` |
| Claude | `darragh_claude_v7` |
| Falcon | `falcon_180b_v1` |
| Humanos | `persuade_corpus` |
