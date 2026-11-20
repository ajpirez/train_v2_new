"""Genera la presentación de la semana 1, módulo 3."""

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

OUT = (
    r"D:\Escuela\2 do semestre\Experimentación computacional"
    r"\módulo 3 - Pablo Roman\proyecto_pablo"
    r"\presentacion\Semana1_Problema_hipotesis_plan.pptx"
)

W, H = Inches(13.333), Inches(7.5)
INK = RGBColor(0x14, 0x28, 0x36)
MUTED = RGBColor(0x5C, 0x67, 0x70)
TEAL = RGBColor(0x0C, 0x5E, 0x5A)
TEAL_DARK = RGBColor(0x08, 0x3D, 0x3B)
CREAM = RGBColor(0xF4, 0xF7, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xD5, 0xDE, 0xDC)
CLAY = RGBColor(0x8C, 0x3E, 0x1E)
SOFT = RGBColor(0xE5, 0xF2, 0xF0)
MINT = RGBColor(0xB7, 0xE0, 0xD8)

FONT = "Calibri"
FONT_SERIF = "Georgia"
TOTAL = 10


def set_run(run, text, size, color, bold=False, font=FONT, italic=False):
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    rpr = run._r.get_or_add_rPr()
    for tag in ("latin", "ea", "cs"):
        node = rpr.find(qn(f"a:{tag}"))
        if node is None:
            node = rpr.makeelement(qn(f"a:{tag}"))
            rpr.append(node)
        node.set("typeface", font)


def add_text(slide, l, t, w, h, text, size=18, color=INK, bold=False,
             align=PP_ALIGN.LEFT, font=FONT, italic=False, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = Emu(0)
    tf.margin_right = Emu(0)
    tf.margin_top = Emu(0)
    tf.margin_bottom = Emu(0)
    tf._txBody.bodyPr.set(
        "anchor",
        {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[anchor],
    )
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_before = Pt(0)
    p.space_after = Pt(0)
    set_run(p.add_run(), text, size, color, bold, font, italic)
    return box


def rect(slide, l, t, w, h, fill, line=None, radius=None):
    shape = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(shape, Inches(l), Inches(t), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    if radius is not None:
        s.adjustments[0] = radius
    s.shadow.inherit = False
    return s


def bg(slide, color=WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def footer(slide, page):
    rect(slide, 0, 7.22, 13.333, 0.28, CREAM)
    add_text(
        slide, 0.55, 7.24, 9.5, 0.22,
        "Alejandro Pirez Prendes  ·  Experimentación computacional, módulo 3",
        11, MUTED,
    )
    add_text(
        slide, 11.3, 7.24, 1.5, 0.22, f"{page}  /  {TOTAL}",
        11, MUTED, align=PP_ALIGN.RIGHT,
    )


def kicker(slide, text):
    rect(slide, 0.55, 0.32, 0.28, 0.08, TEAL)
    add_text(slide, 0.95, 0.24, 11, 0.28, text.upper(), 12, TEAL, bold=True)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def new(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    return slide


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    prs.core_properties.title = "Semana 1 — Problema, hipótesis y plan"
    prs.core_properties.subject = "Experimentación computacional, módulo 3"
    prs.core_properties.author = "Alejandro Jesús Pirez Prendes"
    prs.core_properties.category = "Entrega 1"

    # ----- 1. Portada -----
    s = new(prs)
    rect(s, 0, 0, 0.18, 7.5, TEAL)
    add_text(
        s, 0.75, 0.7, 11.5, 0.28,
        "UNIVERSIDAD DE SANTIAGO DE CHILE  ·  DOCTORADO, MENCIÓN INFORMÁTICA",
        13, TEAL, bold=True,
    )
    add_text(
        s, 0.75, 1.2, 11.8, 1.7,
        "Un detector de texto de IA\nfrente a un modelo que no vio",
        40, INK, bold=True, font=FONT_SERIF,
    )
    rect(s, 0.75, 3.55, 2.2, 0.05, TEAL)
    add_text(
        s, 0.75, 3.8, 11.5, 0.7,
        "Semana 1. Definición del problema, hipótesis y plan de experimentación.",
        18, MUTED,
    )
    rect(s, 0, 5.15, 13.333, 2.35, TEAL_DARK)
    cover = [
        (0.75, "Asignatura", "Experimentación computacional\nMódulo 3"),
        (4.85, "Profesor", "Pablo Roman Asenjo"),
        (8.7, "Estudiante", "Alejandro Jesús Pirez Prendes\nNoviembre 2026"),
    ]
    for x, label, body in cover:
        add_text(s, x, 5.4, 3.8, 0.35, label.upper(), 12, MINT, bold=True)
        add_text(s, x, 5.85, 3.9, 1.2, body, 18, WHITE, bold=True)
    notes(
        s,
        "Apertura. El proyecto toma un detector de texto generado por IA que ya funciona "
        "cuando conoce al modelo, y pregunta si ese resultado se mantiene con un modelo que no entró al entrenamiento. "
        "Hoy no hay resultados: esta entrega es el problema, la hipótesis y el plan.",
    )

    # ----- 2. Problema -----
    s = new(prs)
    kicker(s, "Definición del problema")
    add_text(
        s, 0.55, 0.62, 12.2, 0.7,
        "Puede estar reconociendo al modelo, no a la IA",
        30, INK, bold=True, font=FONT_SERIF,
    )
    rect(s, 0.55, 1.7, 12.2, 2.55, SOFT, radius=0.06)
    rect(s, 0.55, 1.7, 0.1, 2.55, TEAL)
    add_text(
        s, 0.95, 1.95, 11.5, 2.1,
        "Un clasificador entrenado con ensayos de ChatGPT, Llama o Mistral puede aprender el estilo de esos modelos. Frente a un modelo que no vio, el puntaje ya no dice lo que parece decir.",
        24, INK, font=FONT_SERIF,
    )
    points = [
        ("Lo que parece", "“Este texto fue escrito por una IA”."),
        ("Lo que puede estar pasando", "“Este texto se parece a los modelos con los que entrené”."),
        ("Por qué importa", "Un modelo nuevo deja al detector sin la evidencia que estaba usando."),
    ]
    for i, (title, body) in enumerate(points):
        x = 0.55 + i * 4.15
        rect(s, x, 4.55, 3.95, 2.35, CREAM, radius=0.08)
        add_text(s, x + 0.25, 4.75, 3.45, 0.7, title, 16, TEAL, bold=True)
        add_text(s, x + 0.25, 5.5, 3.45, 1.15, body, 16, INK)
    footer(s, 2)
    notes(
        s,
        "El problema no es construir otro detector. El problema es que un detector ya publicado puede deber su puntaje "
        "al estilo de los modelos que vio. Si llega un generador nuevo, esa evidencia desaparece. "
        "Las tres tarjetas: lo que el puntaje parece decir, lo que puede estar midiendo en realidad, y la consecuencia.",
    )

    # ----- 3. Soluciones -----
    s = new(prs)
    kicker(s, "Soluciones ya publicadas")
    add_text(
        s, 0.55, 0.62, 12.2, 0.6,
        "La tarea ya está resuelta. La pregunta nueva es otra.",
        30, INK, bold=True, font=FONT_SERIF,
    )
    cards = [
        (TEAL_DARK, WHITE, MINT, "La que voy a usar",
         "TF-IDF de palabras y un clasificador lineal.",
         "En la competencia de Kaggle este camino obtuvo puntajes altos y fue de los más eficientes."),
        (CREAM, INK, TEAL, "La más pesada",
         "Afinar DeBERTa o RoBERTa.",
         "También llega alto, con mucho más cómputo. No hace falta para esta pregunta."),
        (CREAM, INK, CLAY, "Lo que no miden",
         "Un generador dejado totalmente afuera.",
         "El ranking compara modelos dentro de la misma competencia. No aísla este factor."),
    ]
    for i, (fill, c1, c2, title, body, foot) in enumerate(cards):
        x = 0.55 + i * 4.15
        rect(s, x, 1.6, 3.95, 5.25, fill, radius=0.08)
        add_text(s, x + 0.28, 1.85, 3.4, 0.8, title, 16, c2, bold=True)
        add_text(s, x + 0.28, 2.75, 3.4, 1.7, body, 22, c1, bold=True, font=FONT_SERIF)
        add_text(s, x + 0.28, 4.7, 3.4, 1.8, foot, 16, c1)
    footer(s, 3)
    notes(
        s,
        "La competencia es LLM — Detect AI Generated Text, en Kaggle. "
        "El dataset de trabajo es DAIGT V2, de thedrcat: un CSV de unos 30 MB, con la columna source indicando el modelo. "
        "La solución de referencia es TF-IDF más un clasificador lineal, no un transformer. "
        "Esas soluciones ordenan detectores en un ranking. Este experimento fija el detector y varía si el generador estuvo en el entrenamiento.",
    )

    # ----- 4. Pregunta -----
    s = new(prs)
    kicker(s, "Pregunta de investigación")
    add_text(
        s, 0.55, 0.62, 12.2, 0.55,
        "Qué se quiere saber",
        32, INK, bold=True, font=FONT_SERIF,
    )
    rect(s, 0.55, 1.55, 12.2, 3.45, SOFT, radius=0.06)
    rect(s, 0.55, 1.55, 0.1, 3.45, TEAL)
    add_text(
        s, 0.95, 1.85, 11.45, 2.9,
        "¿El F1 de un clasificador TF-IDF baja cuando los ensayos de prueba vienen de un generador que no estuvo en el entrenamiento?",
        28, INK, font=FONT_SERIF,
    )
    add_text(
        s, 0.55, 5.25, 12.2, 1.6,
        "El detector, los hiperparámetros y los ensayos humanos quedan fijos. Lo único que cambia es si esa familia de modelos entró o no al entrenamiento.",
        18, MUTED,
    )
    footer(s, 4)
    notes(
        s,
        "Leer la pregunta. F1 es el puntaje de la lámina siguiente: qué tan bien encuentra los textos de IA sin llenarse de falsas alarmas. "
        "La comparación es dentro del mismo detector. No se pregunta cuál modelo de IA escribe mejor, ni cuál detector gana un ranking.",
    )

    # ----- 5. F1 -----
    s = new(prs)
    kicker(s, "La medida")
    add_text(
        s, 0.55, 0.62, 12.2, 0.55,
        "F1 junta dos errores en un solo número",
        32, INK, bold=True, font=FONT_SERIF,
    )
    blocks = [
        ("Precisión", "De los textos que marcó como IA, cuántos lo eran."),
        ("Recall", "De los textos que sí eran IA, cuántos encontró."),
        ("F1", "El equilibrio de las dos. Va de 0 a 1."),
    ]
    for i, (title, body) in enumerate(blocks):
        x = 0.55 + i * 4.15
        rect(s, x, 1.5, 3.95, 2.15, TEAL_DARK if i == 2 else CREAM, radius=0.08)
        add_text(s, x + 0.25, 1.68, 3.45, 0.45, title, 20, WHITE if i == 2 else INK, bold=True, font=FONT_SERIF)
        add_text(s, x + 0.25, 2.25, 3.45, 1.15, body, 16, MINT if i == 2 else INK)
    rect(s, 0.55, 3.9, 12.25, 2.95, CREAM, radius=0.08)
    add_text(s, 0.85, 4.1, 11.7, 0.4, "UN EJEMPLO, CON 10 TEXTOS DE IA", 13, TEAL, bold=True)
    add_text(
        s, 0.85, 4.6, 7.3, 1.9,
        "El detector marca 8 como IA. Seis lo eran y dos eran humanos. Se le escapan cuatro textos de IA.",
        18, INK,
    )
    add_text(
        s, 8.3, 4.55, 4.1, 1.9,
        "Precisión  6/8 = 0,75\nRecall  6/10 = 0,60\nF1  =  0,67",
        18, INK, bold=True, font=FONT_SERIF,
    )
    footer(s, 5)
    notes(
        s,
        "F1 es el puntaje de la clase “texto de IA”. Precisión: de los que llamó IA, cuántos lo eran. "
        "Recall: de los textos de IA, cuántos encontró. F1 = 2 · precisión · recall / (precisión + recall). "
        "En el ejemplo: 2 · 0,75 · 0,60 / 1,35 = 0,67. "
        "No uso el porcentaje de aciertos. Si casi todo es humano y el detector siempre dice “humano”, acierta mucho y su F1 de la clase IA es 0.",
    )

    # ----- 6. Plausibilidad -----
    s = new(prs)
    kicker(s, "Argumentos de plausibilidad")
    add_text(
        s, 0.55, 0.62, 12.2, 0.6,
        "Por qué se puede responder, y por qué espero una caída",
        28, INK, bold=True, font=FONT_SERIF,
    )
    args = [
        ("01", "El factor ya está en los datos",
         "DAIGT V2 marca el modelo en la columna source. No hay que generar texto nuevo para dejar una familia afuera."),
        ("02", "El detector cabe en Colab",
         "TF-IDF y una regresión logística corren en minutos. Cincuenta entrenamientos caben en la semana del avance parcial."),
        ("03", "Hay un antecedente de que el puntaje se mueve",
         "En un writeup de esa competencia, el mismo detector pasó de cerca de 0,96 a cerca de 0,86 al cambiar la prueba."),
        ("04", "La comparación queda aislada",
         "Misma cantidad de textos y los mismos humanos. Si el F1 cambia, el cambio viene del generador."),
    ]
    for i, (num, title, body) in enumerate(args):
        y = 1.5 + (i % 4) * 1.35
        rect(s, 0.55, y, 12.25, 1.22, CREAM, radius=0.08)
        add_text(s, 0.8, y + 0.28, 0.7, 0.6, num, 20, TEAL, bold=True, font=FONT_SERIF)
        add_text(s, 1.7, y + 0.12, 10.7, 0.4, title, 18, INK, bold=True)
        add_text(s, 1.7, y + 0.55, 10.7, 0.55, body, 15, MUTED)
    footer(s, 6)
    notes(
        s,
        "Cuatro argumentos. Primero, source ya trae el modelo: GPT en chat_gpt_moth, Llama en llama2_chat, Mistral en mistral7binstruct_v2, Claude en darragh_claude_v7 y Falcon en falcon_180b_v1. "
        "Segundo, el pipeline es el liviano, así que el experimento se puede terminar. "
        "Tercero, en el writeup de eficiencia de YellowLeaf, la versión 1 pasó de 0,963 público a 0,862 privado. "
        "Eso no prueba esta hipótesis: la prueba privada también cambia otras cosas. Solo muestra que el puntaje se mueve cuando cambian los textos. "
        "Cuarto, el diseño de las láminas siguientes aísla el factor.",
    )

    # ----- 7. Hipótesis -----
    s = new(prs)
    kicker(s, "Hipótesis")
    add_text(
        s, 0.55, 0.62, 12.2, 0.55,
        "Lo que el experimento puede sostener o descartar",
        30, INK, bold=True, font=FONT_SERIF,
    )
    rect(s, 0.55, 1.5, 6.0, 4.15, CREAM, radius=0.08)
    add_text(s, 0.85, 1.75, 5.4, 0.4, "H₀   NULA", 14, TEAL, bold=True)
    add_text(
        s, 0.85, 2.35, 5.4, 2.8,
        "Dejar afuera al generador no baja el F1.",
        26, INK, font=FONT_SERIF,
    )
    rect(s, 6.8, 1.5, 6.0, 4.15, TEAL_DARK, radius=0.08)
    add_text(s, 7.1, 1.75, 5.4, 0.4, "H₁   ALTERNATIVA", 14, MINT, bold=True)
    add_text(
        s, 7.1, 2.35, 5.4, 2.8,
        "El F1 del generador dejado afuera es menor que el F1 de los generadores vistos.",
        26, WHITE, font=FONT_SERIF,
    )
    add_text(
        s, 0.55, 5.85, 12.2, 1.1,
        "α = 0,05, con una prueba de Wilcoxon de una cola sobre diez semillas. Además del valor p, se informa la caída mediana del F1.",
        18, MUTED,
    )
    footer(s, 7)
    notes(
        s,
        "H₀ dice que dejar el generador afuera no baja el F1. H₁ dice que sí baja. "
        "La prueba es Wilcoxon de rangos con signo, unilateral, α = 0,05. "
        "La unidad es la semilla: en cada una se promedian las caídas de las cinco familias, y se contrasta esas diez diferencias. "
        "El valor p dice si la caída se distingue del ruido. La mediana dice de qué tamaño es. Una caída de 0,05 en F1 es el tamaño que voy a tratar como relevante al interpretar, aunque el contraste formal es contra cero.",
    )

    # ----- 8. Variables -----
    s = new(prs)
    kicker(s, "Datos y variables")
    add_text(
        s, 0.55, 0.58, 12.2, 0.5,
        "Qué se cambia, qué se mide y qué se deja fijo",
        28, INK, bold=True, font=FONT_SERIF,
    )
    add_text(s, 0.55, 1.3, 4.0, 0.3, "SE VARÍA", 13, TEAL, bold=True)
    add_text(s, 4.85, 1.3, 4.0, 0.3, "SE MIDE", 13, CLAY, bold=True)
    add_text(s, 9.15, 1.3, 3.7, 0.3, "SE MANTIENE FIJO", 13, INK, bold=True)

    rect(s, 0.55, 1.75, 4.05, 5.1, SOFT, radius=0.08)
    add_text(s, 0.8, 1.95, 3.6, 0.7, "La familia dejada afuera", 18, INK, bold=True)
    families = [
        "GPT · chat_gpt_moth",
        "Llama · llama2_chat",
        "Mistral · mistral7binstruct_v2",
        "Claude · darragh_claude_v7",
        "Falcon · falcon_180b_v1",
    ]
    for i, item in enumerate(families):
        add_text(s, 0.8, 2.75 + i * 0.58, 3.55, 0.5, item, 13, INK)

    rect(s, 4.85, 1.75, 4.05, 5.1, RGBColor(0xFB, 0xF3, 0xEE), radius=0.08)
    add_text(s, 5.1, 1.95, 3.6, 0.8, "F1 de la clase IA", 20, INK, bold=True, font=FONT_SERIF)
    add_text(
        s, 5.1, 2.85, 3.6, 3.6,
        "Con el mismo clasificador: el F1 de las familias que sí entraron, y el F1 de la que quedó fuera.\n\nLa caída de la semilla es el promedio de las cinco diferencias.",
        16, INK,
    )

    fixed = [
        "1000 textos por familia",
        "3400 ensayos humanos",
        "Mismo TF-IDF y misma logística",
        "Mismos 200 humanos en la prueba",
        "Semilla base 42",
    ]
    for i, item in enumerate(fixed):
        y = 1.75 + i * 1.02
        rect(s, 9.15, y, 3.65, 0.9, CREAM, radius=0.1)
        add_text(s, 9.35, y + 0.22, 3.3, 0.5, item, 15, INK)
    footer(s, 8)
    notes(
        s,
        "Humanos: 3400 ensayos de persuade_corpus. Cada familia de IA: 1000 textos, tomados una sola vez con semilla 42. "
        "El vectorizador es TfidfVectorizer de palabras, n-gramas de 1 y 2, máximo 20.000 rasgos, min_df 2. "
        "El clasificador es regresión logística. Los dos se congelan para todas las corridas. "
        "El vectorizador se ajusta solo con el entrenamiento. "
        "Se botan textos de menos de 200 caracteres y duplicados exactos. No se filtra por RDizzl3_seven: la pregunta es el generador, no el ranking de Kaggle. "
        "label 0 es humano y label 1 es generado; se confirma al abrir el CSV, antes de entrenar.",
    )

    # ----- 9. Diseño -----
    s = new(prs)
    kicker(s, "Diseño experimental")
    add_text(
        s, 0.55, 0.55, 12.2, 0.58,
        "Cada semilla deja afuera a las cinco familias",
        28, INK, bold=True, font=FONT_SERIF,
    )
    factors = [("5", "familias"), ("10", "semillas"), ("2", "condiciones"), ("10", "diferencias")]
    for i, (n, label) in enumerate(factors):
        x = 0.55 + i * 3.15
        rect(s, x, 1.35, 2.95, 1.45, TEAL_DARK if i == 3 else CREAM, radius=0.08)
        add_text(
            s, x + 0.1, 1.4, 2.75, 0.7, n, 32,
            WHITE if i == 3 else TEAL, bold=True, font=FONT_SERIF, align=PP_ALIGN.CENTER,
        )
        add_text(
            s, x + 0.1, 2.15, 2.75, 0.4, label, 16,
            MINT if i == 3 else MUTED, align=PP_ALIGN.CENTER,
        )
    steps = [
        ("Partición", "De cada familia, 800 textos entrenan y 200 quedan para probar. De los humanos, 3200 y 200."),
        ("Entrenamiento", "Entran las cuatro familias vistas. La familia dejada afuera no entra ni a entrenar ni de más a la prueba."),
        ("Las dos pruebas", "Misma cantidad, los mismos 200 humanos. Cambia solo el origen de los textos de IA."),
        ("Contraste", "Wilcoxon de una cola sobre las diez caídas, una por semilla. α = 0,05."),
    ]
    for i, (title, body) in enumerate(steps):
        y = 3.05 + (i % 4) * 1.0
        add_text(s, 0.55, y, 2.5, 0.85, title, 16, TEAL, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, 3.15, y, 9.6, 0.85, body, 16, INK, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 9)
    notes(
        s,
        "Por semilla hay cinco entrenamientos, uno por familia dejada afuera. En total, cincuenta entrenamientos. "
        "La prueba vista de una familia usa sus 200 textos reservados y los mismos 200 humanos. "
        "El F1 visto de esa vuelta es el promedio de las cuatro familias que sí entraron. El F1 no visto es el de la familia dejada afuera. "
        "La caída de la vuelta es F1 visto menos F1 no visto. La medición de la semilla es el promedio de sus cinco caídas. "
        "Ningún ensayo se usa a la vez para entrenar y para medir. "
        "Wilcoxon unilateral, alternativa de que la caída es positiva, α = 0,05, n = 10.",
    )

    # ----- 10. Plan -----
    s = new(prs)
    kicker(s, "Plan de trabajo")
    add_text(
        s, 0.55, 0.58, 8.2, 0.5,
        "Cuatro entregas, un solo experimento",
        28, INK, bold=True, font=FONT_SERIF,
    )
    weeks = [
        ("17–24 nov", "Esta entrega", "Problema, pregunta, hipótesis y diseño. Sin entrenar."),
        ("1 dic", "Prueba de concepto", "Una familia, una semilla, Colab público. Los dos F1, lado a lado."),
        ("8 dic", "Contraste", "Cinco familias, diez semillas, Wilcoxon y reporte parcial."),
        ("15 dic", "Cierre", "La caída por familia, la lectura del resultado y el informe."),
    ]
    for i, (when, title, body) in enumerate(weeks):
        y = 1.3 + i * 1.05
        rect(s, 0.55, y, 8.15, 0.95, CREAM, radius=0.08)
        add_text(s, 0.75, y + 0.22, 1.7, 0.5, when, 14, TEAL, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, 2.5, y + 0.06, 5.9, 0.32, title, 16, INK, bold=True)
        add_text(s, 2.5, y + 0.40, 5.9, 0.50, body, 13, MUTED)
    rect(s, 8.95, 1.3, 3.85, 5.15, TEAL_DARK, radius=0.08)
    add_text(s, 9.2, 1.5, 3.4, 0.4, "NO ENTRA AQUÍ", 13, MINT, bold=True)
    limits = [
        "Afinar un transformer.",
        "Competir en el ranking de Kaggle.",
        "Textos que no sean estos ensayos en inglés.",
        "Concluir que todo detector falla: solo se pone a prueba este.",
    ]
    for i, item in enumerate(limits):
        add_text(s, 9.2, 2.15 + i * 0.95, 3.4, 0.85, item, 15, WHITE)
    footer(s, 10)
    notes(
        s,
        "El plan sigue las cuatro fechas del programa. "
        "El 1 de diciembre el Colab tiene que correr completo desde otra cuenta: clona el repositorio, descarga el CSV por un enlace público y calcula los dos F1 de una sola familia. "
        "El 8 de diciembre están las cincuenta corridas y el Wilcoxon. "
        "El 15 se abre el promedio por familia, para ver si una sola familia arrastra el resultado, y se escribe el informe. "
        "Lo que no se afirma: que un transformer también caiga, ni que el detector falle en cualquier texto.",
    )

    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
