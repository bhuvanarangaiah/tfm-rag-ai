# CLAUDE.md

TFM (Máster en IA, VIU, asignatura 09MIAR, 12 ECTS), two students. Research-type thesis: a controlled
evaluation of which RAG design decisions matter, and how much, for Q&A over AI ethics and regulation
documents in Spanish, contrasted with RAGBench. The contribution is the **evaluation**, not a chatbot.

Talk to the user in English. Everything delivered (memoria, protocol, README, slides) is in **Spanish**.

## Sources of truth
| What | Where |
|---|---|
| Tutor's project guide: phases, metrics, risks | `GuiaProyectoTFM.pdf` (local, gitignored) |
| University rules, dates, Hitos, format | `Guia TFM/*.pdf` (local, gitignored) |
| Question, hypotheses, factors, metrics, change log | `docs/protocolo.md` (`docs/protocolo.pdf` is its export) |
| Literature matrix, reference check, gap evidence | `docs/literature_matrix.csv`, `docs/referencias_guia.md`, `docs/notas_brecha.md` |
| AI-use log | `docs/registro_uso_ia.md` |
| Progress checklist | `README.md`, section "Estado" |

If this file disagrees with those, they win; fix this file.

## Deadlines: 2.ª convocatoria
| Date | Delivery | Content |
|---|---|---|
| **2027-01-11** | Hito 1 (up to 5%) | Introducción, estado del arte, marco teórico |
| **2027-01-25** | Hito 2 (up to 5%) | + descripción del problema, metodología, resultados preliminares |
| **2027-02-08** | Hito 3 (up to 20%, with tutor's criteria) | Full draft of the final memoria |
| **2027-03-01** | Depósito | Final version and all documents below |
| 2027-03-15 to 18 | Defensa | Slides uploaded the day before |

- Hitos are cumulative Word drafts. Each goes to the Aula activity **and** directly to the tutor.
- At least one Hito on time is mandatory to defend. The plan is to deliver all three.
- Fallback, 3.ª convocatoria: Hitos 02-15, 03-01, 03-15; depósito 04-12; defensa 04-26 to 30.
- The tutor guide's 18-week plan is longer than the time available. When planning, work back from the
  dates above, not from the week numbers.

### Depósito checklist (PDF)
- [ ] Memoria grupal, uploaded only by the portavoz: `TFM_APELLIDO1-APELLIDO2.pdf`
- [ ] Memoria individual, one per student: `TFM_APELLIDOS-NOMBRE.pdf`
- [ ] Code document
- [ ] Compromiso y definición de portavoz
- [ ] Anexo 1, solicitud de defensa
- [ ] Anexo 2, informe de autorización del director
- [ ] Certificado de notas from e-Secretaría (at most 2 subjects pending, all complementos passed)

No changes to the memoria after the final version goes to the tutor: that makes it NO APTO.

## Memoria rules
- 40–80 pages; under 40 is rejected (cover, indexes, bibliography and annexes don't count).
- A4, Arial or Helvetica 11 pt, 1.5 line spacing, 3 cm margins, VIU template from the Aula.
- Impersonal third person. Each main chapter starts on a new page.
- Resumen and Abstract of 200–300 words each; 5–7 keywords.
- APA 7. Citations and reference list must match one to one, alphabetical, hanging indent.
- Figures and tables numbered, with centred captions, and cited in the text.
- The title must not differ from the one assigned.
- Turnitin above 30% is NO APTO. Paraphrases need a citation too.
- University order: Resumen/Abstract, índice, 1 Introducción, 2 Objetivos, 3 Marco teórico (incl. estado del
  arte), 4 Desarrollo del proyecto, 5 Resultados y discusión, 6 Conclusiones, 7 Referencias, 8 Anexos.
  The tutor's guide suggests a different 8-chapter split; the university structure is the required one.
- Defence: 20 min in total (about 10 per student) + 15 min of questions; about 15 slides at most.

## AI use (VIU "Guía de uso de la IA", P11_G01)
Hiding AI use is a serious integrity offence, and improper use counts as plagiarism. AI may support analysis;
it must not produce the final content.
- **Memoria text:** the students write it. Claude gives outlines, evidence with sources, questions, critique,
  and grammar and style corrections. Do not write memoria sections for them to paste in.
- **Literature:** Claude helps find and check papers. The students read the key ones and verify every source.
- **Code:** Claude may write it; the students review, modify and must be able to explain it.
- **Data:** no personal, academic-record or confidential data in AI tools.
- The declaration annex names system and version per phase: literature, experimentation, writing. The official
  model text is on page 4 of the guide. It must describe what was really done.
- Keep a dated log in `docs/registro_uso_ia.md`: tool and version, task, data entered,
  how it influenced the result, who reviewed it. Propose an entry after each session that shapes the thesis.

## Research rules (non-negotiable)
1. Hypotheses and metrics are fixed **before** results. Later changes go in the change log of
   `docs/protocolo.md` (section 11) with a reason.
2. Freeze corpus and questions with version and date. Never change them during experiments.
3. Tune only on the dev split. The test split stays untouched until the final run.
4. Evaluate retrieval and generation separately.
5. Always run the controls: no retrieval, oracle retrieval, unanswerable questions.
6. The LLM judge is never the generator model, and is validated against human labels (~100 answers, kappa).
7. Report uncertainty: bootstrap CIs over questions and paired tests. No bare point estimates.
8. A refuted hypothesis is a valid result. Report it as it is.
9. Never invent references, numbers, licences or article citations. Check every reference at its source
   before citing, above all those marked † in the tutor's guide.
10. Corpus documents come only from the official source, with URL, licence and download date recorded in
    `data/corpus_manifest.csv`. Check the AI Act text in force, amendments included, on EUR-Lex.
11. The system is not legal advice; say so in the memoria and in any demo.

## Code and reproducibility
- Python 3.12 or 3.13. `bash setup_env.sh`, then `source .venv/bin/activate`. Dependencies are pinned in
  `requirements.txt`; `requirements-lock.txt` is the full freeze. Colab T4: `requirements-colab.txt`.
- Compute for now: MacBook M1 Pro, 16 GB RAM, Ollama installed. `bitsandbytes` needs CUDA, so local generation
  uses quantised models through Ollama, in the 4–8B range. Use MPS for embeddings and the reranker. Run one model at a time.
- One YAML per experiment in `configs/` (see `configs/example.yaml`), with a fixed seed. Temperature 0.
- Log per question: retrieved chunks with scores, answer, time per stage, tokens.
- Cache indexes and embeddings. Every table and figure must be reproducible from one config and one command.
- Keep document → chapter → article → section metadata on every chunk; metrics are at article level.

## Git
- One branch per line of work, then a pull request. The other student reviews before merging to `main`.
- The GitHub repo is **public**. Never commit personal documents, credentials, raw data, indexes or course
  PDFs. Check `git status` before staging; don't use `git add .`.
- `../tfm-rag` is another student's thesis. Read it for orientation only; never copy its code or text.
