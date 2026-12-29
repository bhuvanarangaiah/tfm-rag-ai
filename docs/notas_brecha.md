# Notas para redactar la brecha (protocolo, sección 1)

> Material de apoyo preparado con IA. **No es el texto final.** El párrafo lo redactan los autores tras leer los artículos de
> prioridad alta. Los códigos L01-L54 remiten a `literature_matrix.csv`.

## ¿Existe ya algo casi idéntico?
No se ha encontrado un trabajo que reúna todos los elementos del nuestro, pero cada elemento por separado ya existe:

| Trabajo | Qué coincide | Qué le falta frente a nuestro plan |
|---|---|---|
| Singh (2026), L01 | Factorial en normativa, modelos mixtos, Pareto | Generación, híbrido, reranker, español |
| Bailez Martínez (2026), L02 | Legislación en español, oráculo, sin recuperación, abstención, juez validado | Reranker, descomposición de varianza, varios documentos de IA, réplica en otro benchmark |
| Butler y Butler (2026), L03 | Factorial legal hasta la generación, errores por etapa | Chunking, k, reranker, modelos abiertos, español |
| Vijaya Kumar et al. (2026), L20 | Factorial de chunking × recuperación × reranker | Generación, latencia y costo, español |
| Levy et al. (2026), L21 | Reparto de varianza en recuperación y fidelidad | Español, normativa, validación en un dominio concreto |
| Ford et al. (2026), L18; Virgolin et al. (2026), L17; Davvetas et al. (2026), L16 | Preguntas sobre el AI Act o regulación de IA | Comparación de configuraciones, español |

**Consecuencia:** no se puede afirmar «primer estudio factorial de RAG» ni «primer RAG sobre el AI Act». La novedad defendible es
la **combinación**: factores de recuperación *y* generación, normativa de IA en español, varianza, Pareto y réplica en RAGBench.

## Qué dice la evidencia sobre cada hipótesis
| Hipótesis | A favor | En contra o con matices |
|---|---|---|
| H1 | L03 (domina el embedding); L21 (recuperación y fidelidad dependen de factores distintos) | L26: el lector es determinante |
| H2 | L04, L05 y NitiBench (estructura); L23, L22 y L04 (el semántico no compensa) | L02: en el BOE el troceado fijo dentro del artículo no se distingue del troceado por párrafos |
| H3 | EncouRAGe (híbrido); L20 (el reranker ayuda siempre); L22 (reranker ~5 veces más lento) | L02: RRF empeora frente al denso en español; SciRet: un reranker fuera de dominio perjudica; Medrano et al.: la fusión se neutraliza tras el reranking |
| H4 | L36, Jin et al.; L24 (caída por encima de ~2.500 tokens) | L37: el sesgo de posición es marginal, la causa son los distractores; L26: depende del modelo |
| H5 | L20 y Barker et al.: los rankings cambian según el dominio | — |
| H6 | ClashEval: los LLM suelen adoptar el contexto | L39: el conflicto real es menos frecuente de lo supuesto, y la respuesta antigua dentro del contexto dificulta la actualización |

Las hipótesis siguen siendo válidas. H2 y H3 son las que tienen evidencia contraria **en español**, así que el resultado será
informativo en cualquier sentido.

## Decisiones de diseño que conviene revisar
1. **Tamaño del conjunto de prueba.** L02 calcula que con 28 preguntas solo detecta diferencias de ~0,07 en nDCG@10, y que
   detectar 0,03 exige unas 150. Con 200 preguntas en total, reservar la mayoría para prueba o declarar el límite.
2. **H2 necesita una definición precisa:** «tamaño fijo» que ignora los artículos frente a tamaño fijo *dentro* del artículo. L02
   solo probó lo segundo.
3. **Solape:** L24 no encuentra beneficio. Bastaría con dos niveles (0 y uno más).
4. **Reranker multilingüe**, no uno entrenado solo en inglés.
5. **Auditar el oráculo:** L45 encontró 35 de 135 ítems cuya evidencia estaba incompleta.
6. **Conflicto en el AI Act:** anotar si el fragmento recuperado contiene también el plazo antiguo (L39).
7. **Validar el juez pronto:** en L02 el juez no fue fiable en español. Conviene un piloto antes de la fase 6.

## Preguntas para redactar el párrafo
- ¿Qué se sabe con seguridad sobre el efecto del chunking en textos normativos? ¿En qué lenguas?
- ¿Qué parte de esa evidencia llega hasta la respuesta generada y cuál se queda en la recuperación?
- ¿Qué hay publicado en español? Véanse L51 (ninguno de los 41 artículos que revisa cubre jurisdicciones hispanohablantes de América Latina) y L02.
- En una frase: ¿qué podrá decir este TFM que ninguno de los seis trabajos de la tabla puede decir?

## Lectura recomendada antes del Hito 1 (en este orden)
1. **L02** Bailez Martínez (2026): capítulo 5
2. **L01** Singh (2026): completo, es corto
3. **L20** Vijaya Kumar et al. (2026)
4. **L03** Butler y Butler (2026)
5. **L04** Prior et al. (2026)
6. **L44** Wallat et al. (2025): base de la definición de explicabilidad
7. **L42** Friel et al. (2024): RAGBench y TRACe
8. **L37** Cuconasu et al. (2025): por el matiz a H4

## Límites de esta búsqueda
- Se consultaron arXiv, ACL Anthology, Crossref, CEUR-WS y búsqueda web. **Faltan Scopus, IEEE Xplore y Google Scholar**, que
  la guía pide y que requieren acceso propio.
- 29 trabajos se revisaron por secciones clave, 24 solo por el resumen y RagQuAS por su ficha. Ninguno se ha leído completo.
- Varios trabajos de 2026 son preprints sin revisión por pares.
