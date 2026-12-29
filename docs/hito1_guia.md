# Guía de redacción del Hito 1

**Entrega: 11-01-2027**, en Word, en la actividad del Aula **y** por correo al director.
Contenido exigido: introducción, estado del arte y marco teórico. Vale hasta un 5 % y cuenta para el requisito de entregar al
menos un hito.

> Esta guía da estructura, preguntas y fuentes. **El texto lo escriben los autores** (Guía de uso de la IA de la VIU). Los
> códigos L01-L54 remiten a `literature_matrix.csv`; las demás referencias están al final.

Extensión orientativa: 18-22 páginas. Tercera persona impersonal, Arial 11, interlineado 1,5, márgenes de 3 cm, APA 7.

---

## 1. Introducción (3-4 páginas; escribir al final)
| Apartado | Preguntas que debe responder | Fuentes |
|---|---|---|
| 1.1 Contexto y motivación | ¿Por qué un LLM no basta para consultar normativa? ¿Qué daño hace una cita falsa? | Ji et al. (2023); Dahl et al. (2024); Dantart (2026) |
| 1.2 Problema | ¿Qué no se sabe sobre las decisiones de diseño de un RAG en español? | `notas_brecha.md`, L02, L51 |
| 1.3 Pregunta e hipótesis | Copiar la pregunta y H1-H6 del protocolo, sin cambios | `protocolo.md`, 2 y 3 |
| 1.4 Alcance y datos | ¿Qué corpus se usa y para qué? ¿Qué queda fuera? | **Pendiente de la respuesta del director** |
| 1.5 Consideraciones éticas | ¿Cómo se protege a las personas? ¿Por qué no es asesoría legal? | Sweeney (2002); `diseno_bases_datos.md` |
| 1.6 Estructura del documento | Un párrafo por capítulo | — |

Los **objetivos** general y específicos forman el capítulo 2 en la estructura de la VIU. El Hito 1 no los exige, pero conviene
incluir media página: el director necesita verlos para valorar el resto.

## 3. Marco teórico (8-10 páginas; escribir primero)
Explicar los conceptos que el lector necesita para entender la metodología, nada más. En cada apartado: definición, cómo
funciona, límites y **para qué se usa en este trabajo**.

| Apartado | Preguntas | Fuentes |
|---|---|---|
| 3.1 Modelos de lenguaje | ¿Qué es un LLM? ¿Por qué alucina y por qué su conocimiento caduca? | Vaswani et al. (2017); Ji et al. (2023); Huang et al. (2025) |
| 3.2 Recuperación de información | ¿En qué se diferencian BM25 y la búsqueda densa? ¿Qué miden Recall@k, MRR y nDCG? | Robertson y Zaragoza (2009); Karpukhin et al. (2020); Thakur et al. (2021) |
| 3.3 Embeddings | ¿Cómo se convierte un texto en vector? ¿Qué aporta un modelo multilingüe? | Reimers y Gurevych (2019); M3-Embedding (2024); Muennighoff et al. (2023) |
| 3.4 Fusión y reordenación | ¿Qué hacen RRF y un cross-encoder? ¿Qué cuestan? | Cormack et al. (2009); Nogueira y Cho (2019) |
| 3.5 RAG | ¿Qué etapas tiene? ¿Dónde puede fallar cada una? | Lewis et al. (2020); Y. Gao et al. (2023); Barnett et al. (2024) |
| 3.6 Segmentación | ¿Qué estrategias hay y qué supone cada una en un texto con artículos? | L23, L04 |
| 3.7 Explicabilidad y evaluación | ¿Qué es fidelidad? ¿Por qué una cita correcta puede no ser fiel? ¿Qué límites tiene un juez LLM? | L44, L42, L43; Zheng et al. (2023) |
| 3.8 Almacenamiento: SQL, documental y vectorial | ¿Qué tipo de consulta resuelve bien cada uno? ¿Qué es convertir texto en SQL? | Codd; Douze et al. (2024); Shi et al. (2025) |
| 3.9 Anonimización | ¿Qué garantiza el k-anonimato y qué no? | Sweeney (2002); Machanavajjhala et al. (2007) |

3.8 y 3.9 dependen de que el director confirme el plan de dos conjuntos de datos. Dejarlos para el final del capítulo.

**Figura propia recomendada:** esquema del RAG con sus etapas y el tipo de error que puede aparecer en cada una.

## 3 bis. Estado del arte (6-8 páginas; escribir después)
En la plantilla de la VIU es un apartado del marco teórico. **Organizar por temas, no artículo por artículo.** Cada tema se
cierra con una frase que diga qué falta.

| Tema | Idea que hay que discutir | Trabajos |
|---|---|---|
| A. RAG en normativa y derecho | La estructura del documento ayuda, pero casi todo se queda en la recuperación | L01, L03, L04, L05 |
| B. RAG sobre regulación de IA | Hay sistemas y benchmarks, no comparaciones de configuraciones | L16, L17, L18 |
| C. Evaluar componentes juntos | Los componentes interactúan: no se pueden ordenar por separado | L20, L21, L22 |
| D. Cantidad y orden del contexto | ¿Es la posición o son los distractores? Los trabajos no coinciden | L36, L37, L26, L24 |
| E. Español y Latinoamérica | Muy poco trabajo, y con resultados que contradicen H2 y H3 | L02, L45, L51, DOG-RAG |
| F. Brecha | Un párrafo propio | `notas_brecha.md` |

**Tabla recomendada:** los seis trabajos más cercanos y, en la última fila, este TFM. Columnas: idioma, dominio, factores,
¿evalúa la generación?, ¿reparte la varianza?, ¿mide costo?

### Errores que restan nota aquí
- Resumir artículos uno tras otro sin compararlos.
- Ocultar los trabajos que contradicen las hipótesis. Citarlos da credibilidad.
- Escribir «primer estudio» o «no existe ningún trabajo». Mejor: «no se ha encontrado, en las bases consultadas...».
- Citar algo que solo se conoce por el resumen como si se hubiera leído.

---

## Calendario (2 horas al día)
| Día | Tarea | Resultado |
|---|---|---|
| Mar 29 dic | Escribir al director. Leer L02, capítulo 5 | 5 líneas de notas |
| Mié 30 | Leer L01 y L04 | Notas |
| Jue 31 | Leer L20 y L03 | Notas |
| Vie 1 ene | Descanso o recuperar retraso | — |
| Sáb 2 | Leer L44 y las secciones de métricas de L42. Buscar en Scopus, IEEE Xplore y Google Scholar | Notas y búsquedas anotadas |
| Dom 3 | Redactar 3.1 a 3.3 | ~3 páginas |
| Lun 4 | Redactar 3.4 a 3.6 y la figura | ~3 páginas |
| Mar 5 | Redactar 3.7 a 3.9 | ~3 páginas |
| Mié 6 | Estado del arte: temas A, B y C | ~4 páginas |
| Jue 7 | Estado del arte: temas D, E, brecha y tabla | ~3 páginas |
| Vie 8 | Introducción y objetivos | ~4 páginas |
| Sáb 9 | Correcciones, referencias APA, declaración de IA | Borrador completo |
| Dom 10 | Formato, ortografía y lectura final (también Oscar) | Word final |
| **Lun 11** | **Entregar por la mañana** en el Aula y enviar al director | Entregado |

Notas de lectura, cinco líneas por artículo: qué pregunta responde, con qué datos, qué encontró, qué límite tiene y para qué sirve
aquí. Con esas notas el estado del arte se escribe mucho más rápido.

## Antes de entregar
- [ ] Plantilla de la VIU y portada: título asignado, autores, director, mes y año, máster, logotipo
- [ ] Título idéntico al registrado
- [ ] Índice paginado; cada capítulo empieza en página nueva
- [ ] Cada cita está en la lista de referencias y al revés; orden alfabético y sangría francesa
- [ ] Figuras y tablas numeradas, con pie centrado y citadas en el texto
- [ ] Nada de datos personales ni capturas de registros
- [ ] Anexo con la declaración de uso de IA
- [ ] Oscar lo ha leído
- [ ] Subido al Aula y enviado al director

## Referencias que no están en la matriz (comprobadas el 29-12-2026)
| Referencia | Datos |
|---|---|
| Vaswani et al. (2017) | *Attention Is All You Need*. arXiv:1706.03762 |
| Ji et al. (2023) | *Survey of Hallucination in Natural Language Generation*. ACM Computing Surveys, 55(12), 1-38. doi:10.1145/3571730 |
| Huang et al. (2025) | *A Survey on Hallucination in Large Language Models*. ACM TOIS. doi:10.1145/3703155. Comprobar año, volumen y páginas |
| Dahl et al. (2024) | *Large Legal Fictions*. Journal of Legal Analysis, 16(1), 64-93. doi:10.1093/jla/laae003 |
| Robertson y Zaragoza (2009) | *The Probabilistic Relevance Framework: BM25 and Beyond*. Foundations and Trends in IR. doi:10.1561/1500000019. Comprobar volumen y páginas |
| Douze et al. (2024) | *The Faiss library*. arXiv:2401.08281 |
| Shi et al. (2025) | *A Survey on Employing LLMs for Text-to-SQL Tasks*. ACM Computing Surveys, 58(2), 1-37. doi:10.1145/3737873 |
| Sweeney (2002) | *k-Anonymity: A Model for Protecting Privacy*. IJUFKS, 10(5), 557-570. doi:10.1142/S0218488502001648 |
| Machanavajjhala et al. (2007) | *L-diversity*. ACM TKDD, 1(1), art. 3. doi:10.1145/1217299.1217302 |
| Codd | *A Relational Model of Data for Large Shared Data Banks*. **Sin confirmar**: Crossref solo mostró reediciones. Localizar la original (Communications of the ACM, 1970) |

Las de la guía del director están en `referencias_guia.md`. Falta citar la fuente oficial del AI Act (EUR-Lex) y de la UNESCO.
