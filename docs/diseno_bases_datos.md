# Diseño: ¿JSON, SQL o base vectorial para los registros anonimizados?

> Versión 0.2, 29-12-2026. Borrador preparado con IA; pendiente de revisión de los autores y del tutor.
> **Escrito antes de obtener resultados.** Todo cambio posterior se anota al final con su motivo.

## Pregunta
¿Qué forma de almacenar y consultar registros estructurados permite responder mejor preguntas en español, y a qué costo?

## Datos
Registro anonimizado (k = 10): 735.116 registros publicados de 805.397 leídos; se suprimió el 8,73 %. Solo contiene
categorías: sexo, rango de edad, periodo de 5 años, departamento, tipo de hecho y presunto responsable. **No contiene texto.**

Datos vacíos en origen (sobre filas leídas): sexo 3,6 %, edad 19,0 %, periodo 15,9 %, departamento 17,5 %.

Límites: la supresión afecta más a los casos poco frecuentes y no está confirmado que cada fila sea una persona. Por eso los
datos sirven para comparar sistemas, **no para sacar conclusiones sobre la desaparición en Colombia**.

## Sistemas
| Sistema | Implementación | Cómo recupera |
|---|---|---|
| JSON | MongoDB 8.0.40 en Docker, con índices | Filtros y agregaciones sobre documentos |
| SQL | SQLite con índices | Filtros y agregaciones |
| Vectorial | FAISS, búsqueda exacta; `intfloat/multilingual-e5-base` (revisión d1287505) | Embedding de una frase que describe cada perfil; k = 20 |

Para la base vectorial se indexa cada **perfil distinto** una vez, con su número de registros. Sin esto, los primeros k
resultados serían copias del mismo perfil. Con k = 10 hay como máximo 73.511 perfiles.

## Dos niveles de comparación
1. **Motor.** Consultas escritas a mano, idénticas en significado. Mide latencia p50/p95, tiempo de carga y tamaño en disco.
2. **Sistema completo.** La misma pregunta en español para todos. En JSON y SQL un LLM local la convierte en consulta; en la
   vectorial se recuperan k perfiles y el LLM responde con ellos. Mide si la respuesta es correcta.

El nivel 2 es el que responde a la pregunta. Comparar solo consultas hechas a mano favorecería a JSON y SQL, porque la parte
difícil (entender la pregunta) la habría resuelto una persona.

Condiciones iguales en el nivel 2: mismo LLM (`qwen3.5:4b`, temperatura 0, semilla 42), misma descripción de campos y los
mismos dos ejemplos en SQL y JSON, que no están en el banco. Una consulta que no se puede ejecutar cuenta como fallo. El
prompt solo se ajusta con las 20 preguntas de desarrollo.

Limitación de latencia: SQLite y FAISS se ejecutan dentro del programa; MongoDB, en un contenedor y a través de la red local.
Parte de su latencia se debe a eso y no al modelo de datos.

## Preguntas
60 en total, 15 por tipo: 20 de desarrollo y 40 de prueba (`data/preguntas/bd_preguntas.json`). La respuesta correcta se calcula con pandas, aparte de los tres
sistemas.

| Tipo | Ejemplo |
|---|---|
| Filtro exacto | ¿Cuántos registros hay en Antioquia entre 2000 y 2004? |
| Agregación | ¿Qué departamento tiene más registros? |
| Lenguaje aproximado | ¿Cuántos registros hay de adolescentes en el Eje Cafetero? |
| Sin respuesta | ¿En qué municipio ocurrieron más casos? (el dato no existe) |

En las de lenguaje aproximado, la interpretación (qué edades, qué departamentos) está fijada en el campo `interpretacion`.

Pendiente de confirmar con el diccionario de datos: que `th_df` es desaparición forzada, `th_se` secuestro y `th_ru`
reclutamiento.

## Hipótesis
- **D1.** SQL y JSON superan a la vectorial en filtros exactos y agregaciones.
- **D2.** La ventaja de SQL y JSON se reduce en las preguntas de lenguaje aproximado.
- **D3.** Entre SQL y JSON no hay diferencia apreciable de exactitud; sí de latencia y tamaño.
- **D4.** La base vectorial responde indebidamente más preguntas sin respuesta.

## Análisis
Exactitud con intervalo de confianza del 95 % por bootstrap y comparaciones pareadas por pregunta (McNemar exacto) con
corrección de Holm. Latencia con repeticiones, en orden aleatorio y tras una ejecución de calentamiento. Con 40 preguntas de prueba solo se detectan diferencias
grandes; los resultados por tipo (unas 10 preguntas) son orientativos.

## Qué se podrá concluir
Qué opción conviene **para registros estructurados**. No se puede extender a documentos de texto: ahí la comparación es entre
búsqueda léxica, densa e híbrida (H3 del protocolo).

## Cambios
| Fecha | Cambio | Motivo |
|---|---|---|
| 29-12-2026 | MongoDB como base JSON; detalles del nivel 2 | Decisión de los autores; antes de ejecutar con los datos anonimizados |
| 29-12-2026 | Embedding fijado: multilingual-e5-base | Multilingüe, licencia MIT y tamaño adecuado para el equipo; antes de ejecutar con los datos anonimizados |
| 29-12-2026 | Mismo formato de respuesta y mismos ejemplos para SQL y JSON | En una prueba con registros ficticios, JSON fallaba por el formato pedido y no por la base de datos |
