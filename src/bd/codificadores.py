"""Codificadores de texto. El de prueba no necesita descargar ningún modelo."""
import numpy as np

# Versión exacta de cada modelo, para poder repetir los experimentos.
REVISIONES = {"intfloat/multilingual-e5-base": "d128750597153bb5987e10b1c3493a34e5a4502a"}


def de_prueba():
    """Bolsa de palabras con hashing: SOLO para comprobar el código, no para resultados."""
    from sklearn.feature_extraction.text import HashingVectorizer
    h = HashingVectorizer(n_features=512, norm="l2", alternate_sign=False, strip_accents="unicode")
    return lambda textos, es_consulta: h.transform(textos).toarray().astype(np.float32)


def modelo(nombre: str, prefijo_consulta: str = "", prefijo_pasaje: str = ""):
    import torch
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(nombre, revision=REVISIONES[nombre], local_files_only=True, device="mps" if torch.backends.mps.is_available() else "cpu")

    def f(textos, es_consulta):
        pre = prefijo_consulta if es_consulta else prefijo_pasaje
        return m.encode([pre + t for t in textos], batch_size=128, normalize_embeddings=True,
                        convert_to_numpy=True, show_progress_bar=len(textos) > 1000)
    return f
