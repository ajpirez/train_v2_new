# Detector de texto de IA frente a un modelo que no vio

Proyecto individual del módulo 3 de Experimentación computacional (Pablo Roman Asenjo, USACH).

Autor: Alejandro Jesús Pirez Prendes.

## Pregunta

Si entreno un detector sin una familia de IA, ¿el F1 baja al probarlo con esa familia?

H0: la mediana de esa caída es 0. H1: es mayor que 0. Alfa 0,05, una cola.

La caída es el F1 de las familias que sí entraron menos el F1 de la familia que quedó afuera. El Wilcoxon no usa las 100 filas. Usa 20 números, uno por semilla: el promedio de las cinco familias de ese corte.

## Estructura

```
notebooks/01_PoC_preliminar.ipynb          una corrida
notebooks/02_experimentos_hipotesis.ipynb  las 20 repeticiones
notebooks/03_prototipo_final.ipynb         lee los CSV y escribe la lectura
src/data_loader.py                         muestra y partición
src/models.py                              TF-IDF + logística
src/stats_tests.py                         Wilcoxon, intervalo y chequeo t
src/experiment.py                          las 20 repeticiones
entrega/Experimento.pptx                   presentación
entrega/Informe.docx                       informe
presentacion/                              presentación inicial
semana_2/                                  presentación de la corrida preliminar
```

## Datos

DAIGT V2: https://www.kaggle.com/datasets/thedrcat/daigt-v2-train-dataset

El archivo es `train_v2_drcat_02.csv`. En local va en `data/raw/`. No se sube a git. En Colab la notebook lo baja de Drive con el `DRIVE_FILE_ID` que ya trae.

Familias, una fuente cada una:

- GPT: `chat_gpt_moth`
- Llama: `llama2_chat`
- Mistral: `mistral7binstruct_v2`
- Claude: `darragh_claude_v7`
- Falcon: `falcon_180b_v1`
- Humanos: `persuade_corpus`

## Cómo se corre

`notebooks/02_experimentos_hipotesis.ipynb` hace las 20 repeticiones (5 familias por repetición, 100 entrenamientos). Cada F1 sale de 200 textos de una familia y los mismos 200 humanos. F1 visto es el promedio de las cuatro que entraron. Tarda unos diez minutos.

`notebooks/03_prototipo_final.ipynb` lee `results/` y no reentrena si los CSV ya están. Si faltan, repite las 100.

Salidas, que la notebook vuelve a crear (no van a git):

- `results/runs.csv`
- `results/inference.csv`
- `results/family_summary.csv`

## Colab

Repo: https://github.com/ajpirez/train_v2_new

Abrir la notebook, Runtime → Run all. La primera celda clona el repo. El CSV se descarga solo si no está en `data/raw/`.
