# tfm-rag-ai

Evaluación experimental de arquitecturas RAG para preguntas y respuestas sobre documentación en ética y regulación de la IA (corpus en español + contraste con RAGBench).

## Estructura
```
data/raw/            documentos originales (no se versionan)
data/processed/      texto extraído y chunks (no se versionan)
data/corpus_manifest.csv   fuente, licencia, URL, fecha, versión de cada documento
src/                 código (carga, chunking, recuperación, generación, evaluación)
configs/             un YAML por experimento
results/             salidas de experimentos
notebooks/           exploración y análisis
docs/protocolo.md    protocolo del TFM
```

## Entorno
Python **3.12 o 3.13** (3.9 y 3.10 ya están fuera de soporte). Verificado en 3.13.
```bash
bash setup_env.sh            # crea .venv, instala dependencias y genera requirements-lock.txt
source .venv/bin/activate
```
Para Colab (GPU T4): `pip install -r requirements-colab.txt`.

## Comparación JSON, SQL y vectorial
Diseño e hipótesis en `docs/diseno_bases_datos.md`. Requiere Docker y Ollama con `qwen3.5:4b`.
```bash
docker run -d --name tfm-mongo -p 127.0.0.1:27017:27017 -v tfm-mongo-datos:/data/db --memory 3g mongo:8.0.40 --wiredTigerCacheSizeGB 1
python src/bd/motor.py data/processed/registros_anonimizados.csv --salida results/bd_real --codificador intfloat/multilingual-e5-base
python src/bd/sistema.py data/processed/registros_anonimizados.csv --almacen results/bd_real --particion prueba
python src/bd/evaluar.py results/bd_real/respuestas_prueba.jsonl
```
Si el contenedor ya existe: `docker start tfm-mongo`. Pruebas: `python -m unittest discover -s tests`.

## Flujo de trabajo
- Una rama por línea de trabajo; cambios por *pull request* con revisión cruzada.
- No se suben datos, índices ni credenciales.
- Cada tabla y figura debe poder reproducirse con una config y un comando.

## Estado
- [ ] Fase 1: protocolo y organización (semanas 1–2)
  - [x] Repositorio creado
  - [x] Entorno fijado (Python 3.13, `requirements-lock.txt`)
  - [x] Protocolo completo (nombres, tutor, versión y fecha)
  - [ ] Hipótesis y métricas congeladas (etiqueta `protocol-v1.0` tras revisión cruzada)
  - [ ] Revisión cruzada y protección de `main` activadas

- [ ] Fase 2: revisión de literatura (semanas 1–4)
  - [ ] Búsqueda en Google Scholar, ACL Anthology, arXiv, Scopus, IEEE Xplore
  - [ ] Matriz de artículos completa (`docs/literature_matrix.csv`): borrador de 54 trabajos, falta lectura y revisión de los autores
  - [ ] Priorizados trabajos 2023–2026 que evalúan configuraciones (no solo presentan sistemas)
  - [ ] Revisado solapamiento con trabajos similares (hiperparámetros RAG, chunking, AI Act benchmark)
  - [ ] Párrafo de brecha cerrado en `docs/protocolo.md` (sección 1)
  - [x] Referencias marcadas `†` verificadas antes de citar (`docs/referencias_guia.md`)

- [ ] Fase 3: datos (semanas 2–6)
  - [ ] Documentos descargados desde fuente oficial (6–10) y registrados en `data/corpus_manifest.csv`
  - [ ] Texto extraído (PDF/HTML) y calidad de extracción medida (tablas, encabezados, notas al pie, numeración)
  - [ ] Estructura conservada (documento → capítulo → artículo → sección)
  - [ ] Banco de preguntas (200–300) construido y validado manualmente
  - [ ] Doble anotación ≥20 % con kappa de Cohen calculado
  - [ ] Preguntas interpretativas/generales excluidas o marcadas
  - [ ] Subconjuntos desarrollo/prueba separados
  - [ ] Corpus de RAGBench (EManual, TechQA, DelucionQA) reconstruido con evidencia definida
  - [ ] Corpus y preguntas congelados (versión y fecha registradas)
