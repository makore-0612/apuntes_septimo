"""
Análisis léxico de dos textos:
  - "La última inocencia", Alejandra Pizarnik
  - Fragmento del poema XXVI, Dulce María Loynaz

Requiere que existan en la misma carpeta:
  - pizarnik.txt   (texto completo del poema de Pizarnik)
  - loynaz.txt     (fragmento del poema XXVI de Loynaz)

Por derechos de autor, este script NO incluye el texto de los poemas:
debes pegarlo tú mismo dentro de esos dos archivos .txt (texto plano,
codificación UTF-8) antes de ejecutar.

PARTE 1: tokenización manual (sin librerías) -> tokens y types
PARTE 2: tokenización con spaCy -> tokens y types
PARTE 3: lematización y etiquetado POS con spaCy, conteo por categoría

Instalación necesaria para las partes 2 y 3:
    pip install spacy
    python -m spacy download es_core_news_sm
"""

import string
import os

# ----------------------------------------------------------------------
# PARTE 1: TOKENIZACIÓN MANUAL (SIN LIBRERÍAS)
# ----------------------------------------------------------------------

SIGNOS_PUNTUACION = string.punctuation + '¿¡«»—–“”‘’…'


def tokenizar_manual(texto):
    """
    Tokeniza un texto sin usar ninguna librería de NLP:
    - Pasa todo a minúsculas
    - Elimina signos de puntuación (los reemplaza por espacio)
    - Separa por espacios en blanco
    """
    texto = texto.lower()
    for signo in SIGNOS_PUNTUACION:
        texto = texto.replace(signo, ' ')
    tokens = texto.split()
    return tokens


def analizar_texto_manual(nombre, texto):
    tokens = tokenizar_manual(texto)
    types = set(tokens)

    print(f"--- {nombre} (tokenización manual, sin librerías) ---")
    print(f"Número de tokens: {len(tokens)}")
    print(f"Número de types:  {len(types)}")
    if len(tokens) > 0:
        print(f"Densidad léxica (types/tokens): {len(types) / len(tokens):.3f}")
    print()

    return tokens, types


# ----------------------------------------------------------------------
# PARTE 2 y 3: TOKENIZACIÓN, LEMATIZACIÓN Y POS CON spaCy
# ----------------------------------------------------------------------

def analizar_con_spacy(nlp, nombre, texto):
    doc = nlp(texto)

    # Tokens "reales" (sin espacios en blanco como tokens propios)
    tokens = [t.text for t in doc if not t.is_space]
    types = set(t.lower() for t in tokens)

    print(f"--- {nombre} (tokenización con spaCy) ---")
    print(f"Número de tokens: {len(tokens)}")
    print(f"Número de types:  {len(types)}")
    if len(tokens) > 0:
        print(f"Densidad léxica (types/tokens): {len(types) / len(tokens):.3f}")
    print()

    # Lematización (excluyendo signos de puntuación)
    lemas = [(t.text, t.lemma_) for t in doc if not t.is_space and not t.is_punct]
    print(f"--- {nombre} (lematización, primeros 20 ejemplos) ---")
    for palabra, lema in lemas[:20]:
        print(f"  {palabra:15s} -> {lema}")
    print()

    # Etiquetado POS y conteo por categoría
    conteo_pos = {}
    palabras_por_pos = {}
    for t in doc:
        if t.is_space:
            continue
        conteo_pos[t.pos_] = conteo_pos.get(t.pos_, 0) + 1
        palabras_por_pos.setdefault(t.pos_, []).append(t.text)

    print(f"--- {nombre} (conteo por categoría gramatical, POS) ---")
    for pos, cantidad in sorted(conteo_pos.items(), key=lambda x: -x[1]):
        ejemplos = ", ".join(palabras_por_pos[pos][:5])
        print(f"  {pos:8s}: {cantidad:4d}   (ej: {ejemplos})")
    print()

    return doc, conteo_pos


# ----------------------------------------------------------------------
# PROGRAMA PRINCIPAL
# ----------------------------------------------------------------------

def leer_texto(ruta):
    with open(ruta, encoding='utf-8') as f:
        return f.read()


def main():
    textos = {
        "La última inocencia - Alejandra Pizarnik": "pizarnik.txt",
        "Poema XXVI (fragmento) - Dulce María Loynaz": "loynaz.txt",
    }

    contenidos = {}
    for nombre, ruta in textos.items():
        if not os.path.exists(ruta):
            print(f"[AVISO] No se encontró el archivo '{ruta}'. "
                  f"Crea ese archivo con el texto de '{nombre}' antes de continuar.\n")
            continue
        contenidos[nombre] = leer_texto(ruta)

    if not contenidos:
        print("No hay textos para analizar. Crea pizarnik.txt y loynaz.txt y vuelve a ejecutar.")
        return

    print("=" * 70)
    print("PARTE 1: TOKENIZACIÓN MANUAL (SIN LIBRERÍAS)")
    print("=" * 70)
    for nombre, texto in contenidos.items():
        analizar_texto_manual(nombre, texto)

    print("=" * 70)
    print("PARTE 2 y 3: TOKENIZACIÓN, LEMATIZACIÓN Y POS CON spaCy")
    print("=" * 70)
    try:
        import spacy
    except ImportError:
        print("spaCy no está instalado. Ejecuta:\n"
              "  pip install spacy\n"
              "  python -m spacy download es_core_news_sm")
        return

    try:
        nlp = spacy.load("es_core_news_sm")
    except OSError:
        print("Falta el modelo de español de spaCy. Ejecuta:\n"
              "  python -m spacy download es_core_news_sm")
        return

    for nombre, texto in contenidos.items():
        analizar_con_spacy(nlp, nombre, texto)


if __name__ == "__main__":
    main()