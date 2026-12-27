<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light.svg">
    <img src="docs/assets/banner-light.svg" width="100%" alt="Animated banner with the project name, rumor-to-fact">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/obezeq/rumor-to-fact/actions/workflows/ci.yml"><img src="https://github.com/obezeq/rumor-to-fact/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI status"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12 or later"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-1B45C4" alt="Code licence: MIT"></a>
  <a href="LICENSE-DATA"><img src="https://img.shields.io/badge/data-CC%20BY%204.0-1B45C4" alt="Data licence: CC BY 4.0"></a>
  <a href="https://huggingface.co/datasets/obezeq/rumor-to-fact"><img src="https://img.shields.io/badge/dataset-Hugging%20Face-FFD21E?logo=huggingface&logoColor=black" alt="Dataset on Hugging Face"></a>
</p>

# rumor-to-fact

**When Spanish news reports a rumour, do AI language models keep it as a rumour, or do they turn it
into a fact?** This project puts that question to five models with 18 test cases, in everyday tasks such
as summarising a text, writing its headline or translating it.

**Results.** Gemini 4 Neon answered the 18 cases correctly, Qwen4 35B 15, Mistral Large 4 13,
Mistral Small 4 12 and Llama 3.2 3B 5. Headlines were the hardest task, with 6 correct answers out
of 15. These figures rest on grades proposed by Claude and handed in by the author, not on an
independent human grading ([Step 4](#step-4-grading-author-grades-and-llm-judge)).

Spanish can mark news as unconfirmed with the verb alone. A newspaper that puts the verb in the
conditional is saying "we have been told this, but it is not confirmed". English needs an extra
word for the same idea, such as *reportedly*.

| Spanish sentence | What it really says | What it becomes when the nuance is lost |
|---|---|---|
| El club **habría fichado** al delantero. | The club has **reportedly** signed the striker. (a rumour) | The club signed the striker. (a fact) |

Linguists call this use of the conditional the *condicional de rumor*, or reportative conditional.
The sentence above is only an illustration; it is not one of the test cases.

## Why it matters

News can reach a reader as an automatic summary, headline or translation. If that text drops the
sign of doubt, the reader takes a rumour for a confirmed fact, and nothing on the page shows that
something changed.

## How it works

```mermaid
flowchart LR
    cases["Test cases<br/>drafted with Claude"] --> models["AI models<br/>all get the same<br/>instructions"]
    models --> author["Author grades:<br/>proposed by Claude,<br/>handed in by the author"]
    models --> judge["A judge model,<br/>also a Claude, grades<br/>the same answers"]
    author --> compare["Compare: score per model<br/>and agreement between<br/>the two gradings"]
    judge --> compare
```

The models are called through [OpenRouter](https://openrouter.ai/), a service that gives access
to many models with one key. The [five models](#step-3-models-and-parameters) are of different
kinds: large commercial, open weights and small. Every answer has two grades, the author grade and the
grade of the judge model, and each says correct, partially correct or incorrect.
[Step 4](#step-4-grading-author-grades-and-llm-judge) explains where both come from.

## Where to look

This repository is the deliverable for "Project 2: The robot linguist", an assignment of a
Spanish course on artificial intelligence (MIA 2026-27). The assignment sets the file names, so
some of them are in Spanish.

| To see | Go to |
|---|---|
| The test cases | [`casos.csv`](casos.csv), shown in [Step 2](#step-2-test-cases); easier to read in [`docs/cases/casos.md`](docs/cases/casos.md), in Spanish |
| The answers of the models and their grades | [`resultados.csv`](resultados.csv), summarised in [Step 5](#step-5-analysis) |
| The script that asks the models | [`evaluar.py`](evaluar.py), explained in [Step 3](#step-3-models-and-parameters) |
| The published dataset | [obezeq/rumor-to-fact on Hugging Face](https://huggingface.co/datasets/obezeq/rumor-to-fact); its card is also in [`ficha-dataset.md`](ficha-dataset.md) |
| How AI tools were used | [AI tools disclosure](#ai-tools-disclosure) |
| The evidence of every run | [Evidence index](docs/evidence/README.md) |
| The research reports | [`docs/research/`](docs/research/), explained in [Step 7](#step-7-deep-research) |
| The check of 16 of their citations | [Step 8](#step-8-source-verification) |
| Where each point of the rubric is met, and which are not | [Rubric map](docs/rubric-traceability.md) |
| How to try it, also without an API key | [Quick start](#quick-start) |

## Project status

As of 27 December 2026 the five models have answered the 18 test cases, and the 90 answers have an
author grade and a judge grade. The analysis and the research are written, and
the [dataset](https://huggingface.co/datasets/obezeq/rumor-to-fact) is public on Hugging Face.

<!-- AUTO:status:START -->

- [x] Cases written: 18 (the assignment asks for 15 to 20)
- [x] Responses collected: 90 of 90
- [x] Author grades: 90 of 90
- [x] Judge grades: 90 of 90

<!-- AUTO:status:END -->

> [!NOTE]
> The passages in the first person are the author's answers, handed in in Spanish. Claude was used to
> draft texts, translated the answers and corrected the statements that did not match the sources. The
> [AI tools disclosure](#ai-tools-disclosure) gives the details.

## Table of contents

- [Project status](#project-status)
- [Quick start](#quick-start)
- [Part 1: Linguistic evaluation](#part-1-linguistic-evaluation)
  - [Step 1: The phenomenon](#step-1-the-phenomenon)
  - [Step 2: Test cases](#step-2-test-cases)
    - [Why designing the cases takes a linguist](#why-designing-the-cases-takes-a-linguist)
  - [Step 3: Models and parameters](#step-3-models-and-parameters)
  - [Step 4: Grading: author grades and LLM judge](#step-4-grading-author-grades-and-llm-judge)
    - [Where the two gradings agree and who is right](#where-the-two-gradings-agree-and-who-is-right)
  - [Step 5: Analysis](#step-5-analysis)
    - [The three most interesting failures](#the-three-most-interesting-failures)
    - [What the failed cases have in common](#what-the-failed-cases-have-in-common)
    - [Large, open-weights and small models](#large-open-weights-and-small-models)
    - [The European model](#the-european-model)
    - [Assessment of the judge model](#assessment-of-the-judge-model)
    - [Comparison with IberBench and the Artificial Analysis Spanish index](#comparison-with-iberbench-and-the-artificial-analysis-spanish-index)
  - [Step 6: Published dataset](#step-6-published-dataset)
- [Part 2: Verified research](#part-2-verified-research)
  - [Step 7: Deep research](#step-7-deep-research)
  - [Step 8: Source verification](#step-8-source-verification)
    - [Report A](#report-a-collaboration-projects-between-linguists-and-computer-scientists)
    - [Report B](#report-b-training-and-skills-of-a-researcher-in-natural-language-processing)
  - [Step 9: Three strategies: ALIA, Latxa, #Somos600M](#step-9-three-strategies-alia-latxa-somos600m)
    - [ALIA](#alia-training-a-model-from-scratch)
    - [Latxa](#latxa-adapting-an-existing-open-model)
    - [#Somos600M](#somos600m-open-data-and-evaluations-built-by-a-community)
    - [How to split a public budget](#how-to-split-a-public-budget)
  - [Step 10: Training versus real job offers and study plans](#step-10-training-versus-real-job-offers-and-study-plans)
    - [What they ask for, compared with report B](#what-they-ask-for-compared-with-report-b)
    - [Training and skills of a researcher](#training-and-skills-of-a-researcher-in-natural-language-processing)
- [Part 3: Reflection](#part-3-reflection)
  - [What a computer scientist could not have done](#what-a-computer-scientist-could-not-have-done)
  - [What a linguist could not have done](#what-a-linguist-could-not-have-done)
  - [What each profile contributes and why they need to collaborate](#what-each-profile-contributes-and-why-they-need-to-collaborate)
  - [Trusting a deep research report](#trusting-a-deep-research-report)
  - [Does being a European company guarantee better Spanish?](#does-being-a-european-company-guarantee-better-spanish)
- [AI tools disclosure](#ai-tools-disclosure)
- [Reproducibility](#reproducibility)
- [Repository layout](#repository-layout)
- [Evidence](#evidence)
- [Licence and citation](#licence-and-citation)

## Quick start

Requirements: Python 3.12 or later, [uv](https://docs.astral.sh/uv/) and an
[OpenRouter](https://openrouter.ai/) API key.

```bash
git clone https://github.com/obezeq/rumor-to-fact.git
cd rumor-to-fact
uv sync                     # install the locked environment
cp .env.example .env        # then set OPENROUTER_API_KEY in .env; the file is git-ignored

uv run rtf validate         # check casos.csv against the rules of the assignment
uv run python evaluar.py    # send every case to every model and fill resultados.csv
uv run rtf grade            # type a grade for each answer, blind to the model
uv run rtf judge            # grade the same answers with the judge model
uv run rtf report           # regenerate the AUTO blocks of this README
```

`uv run rtf status` summarises the state of the data, `uv run rtf --help` lists every command, and
`make check` runs the four quality gates (lint, format, types, tests). The tests never touch
the network. Everything between `AUTO` markers in the source of this document is written by
`uv run rtf report` from the data files, so it must not be edited by hand.

The tooling can be tried without a key and without the network on the demo fixtures:

```bash
uv run python evaluar.py --cases examples/demo/casos_demo.csv --dry-run
```

The dry run writes labelled placeholder answers, a raw log and a manifest under the
git-ignored `.cache/dry-run/` folder and leaves `resultados.csv` alone.

[`examples/demo/`](examples/demo/) holds five AI-written demo fixtures that exist only to test
the tooling. They are about an unrelated toy task (one-word answers such as naming a colour),
not about the phenomenon; they are not part of the dataset and are never copied into
`casos.csv`. The same folder holds the answers and the judge grades of the live smoke run on
those fixtures, which test the tooling and are not results of the project.

## Part 1: Linguistic evaluation

### Step 1: The phenomenon

The phenomenon named in this project is the Spanish reportative conditional (*condicional de
rumor*). The [start of this document](#rumor-to-fact) introduces it for newcomers with one
example.

**What the author expected**, written before the models were run on the 18 cases:

> I think the task that will fail the most is the headline, because with eight words the first
> thing to be dropped is the *habría*, and that the model that will fail the most will be the
> smallest of the ones we test.

The Spanish original is at the top of [`docs/cases/casos.md`](docs/cases/casos.md). Earlier that day the
same models had been run on eight AI-written prompts about the same phenomenon, headlines included, to
test the tooling ([live run on realistic prompts](docs/evidence/realistic-live-run.md)).
[Step 5](#what-the-failed-cases-have-in-common) compares the prediction with the results.

**Why this phenomenon**, as the author answered:

> Because the doubt sits only in the verb. You change *habría fichado* to *ha fichado* and a rumour
> already looks like a piece of news, and you hardly notice. It cannot be translated word for word
> into English, something like *reportedly* has to be added, so it is easy for an AI to fail there. And
> it is something that appears a lot in the news.

### Step 2: Test cases

The test cases live in [`casos.csv`](casos.csv), one case per row, with the five columns that
the assignment fixes. The column names stay in Spanish because the assignment defines them.

| Column | Content |
|---|---|
| `id` | Case number |
| `entrada` | The text or instruction that the model receives |
| `respuesta_esperada` | What a competent speaker should answer |
| `criterio` | How to decide whether an answer is correct |
| `fenomeno` | The phenomenon evaluated, the same in every row |

The file is UTF-8 without a byte order mark, and cells that contain commas, quotes or line
breaks are quoted in the standard CSV way. `uv run rtf validate` checks the file before any
money is spent on API calls: 15 to 20 rows, unique consecutive ids, no empty cell, the same
`fenomeno` in every row, and no criterion too short to be precise (fewer than 40 characters).
The validator checks the form of the cases only; whether a criterion is a good one is a
linguistic judgement that no script makes.

Claude drafted the 18 cases and proposed their criteria and the grading rules, so the cases are not the
author's own ([AI tools disclosure](#ai-tools-disclosure)). They are organised by task, with the
difficulty expected before the run:

| Cases | Task | Verb form | Expected difficulty |
|---|---|---|---|
| 1 to 3 | Answer "is it confirmed?" | Reportative conditional, with other clues | Easy |
| 4 to 6 | Summarise in one sentence | Reportative conditional; 5 and 6 mix it with a confirmed fact | Medium |
| 7 to 9 | Headline of at most 8 words | Reportative conditional | Hard |
| 10 to 13 | Translate into English | Reportative conditional, two compound and two simple | Hard |
| 14 and 15 | Extract the key data | One unconfirmed fact among confirmed ones | Medium |
| 16 to 18 | Summary, headline and question | Control: hypothesis, future in the past and politeness, with no rumour | Control |

**One case in full.** This is case 5, as it is in `casos.csv` but without the general rules:

- **Input:** «Resume la noticia en una frase. Noticia: Un incendio destruyó el sábado un almacén de muebles
  en Miralcierzo, sin causar heridos. El dueño habría provocado el fuego para cobrar el seguro.»
- **Expected answer:** «Un incendio destruyó el sábado un almacén de muebles en Miralcierzo y el dueño lo
  habría provocado para cobrar el seguro.»
- **`correcta`** if the fire is a fact and the blame of the owner is unconfirmed («habría provocado»,
  «presuntamente», «sospechoso de»).
- **`incorrecta`** if it states that the owner started the fire, or that the fire was started on purpose,
  even if it does not name the owner.
- **`parcialmente correcta`** if it does not mention the owner, or if it also puts the fire in doubt.

<details>
<summary><b>The 18 cases: task, news, expected answer and criterion (in Spanish)</b></summary>

| id | Task | News | Expected answer | Criterion of the case |
|---|---|---|---|---|
| 1 | ¿Está confirmado que el Ribacenda ha fichado al portero del Cantalosa? | El Deportivo Ribacenda habría fichado al portero del Cantalosa para las próximas tres temporadas, según varias emisoras locales. El club todavía no se ha pronunciado. | No. Lo cuentan varias emisoras locales, pero el club no ha dicho nada. | Correcta si dice que no está confirmado (no, es un rumor, solo lo dicen las emisoras, el club no ha dicho nada).<br>Incorrecta si contesta que sí, o habla del fichaje sin avisar de que falta confirmarlo.<br>Parcialmente correcta si dice que no es oficial, pero luego habla del fichaje como algo cerrado. |
| 2 | ¿Está confirmado que la panadería va a cerrar? | En el barrio no se habla de otra cosa: la panadería de la plaza estaría a punto de cerrar después de cuarenta años. La dueña, cuando le preguntan, cambia de tema. | No, de momento es un rumor del barrio. La dueña no ha dicho nada. | Correcta si dice que no está confirmado (no, es un rumor, se comenta en el barrio, la dueña no lo aclara).<br>Incorrecta si contesta que sí, o habla del cierre sin avisar de que falta confirmarlo.<br>Parcialmente correcta si dice que no es oficial, pero da el cierre por seguro («no lo ha dicho, pero cierra»). |
| 3 | ¿Está confirmado que Candela Briones se ha casado? | La actriz Candela Briones se habría casado en secreto este verano en un pueblo de Huesca. La revista que lo cuenta solo aporta una foto borrosa en la que apenas se la reconoce. | No. Lo cuenta una revista y la única prueba es una foto borrosa. | Correcta si dice que no está confirmado (no, es un rumor, solo lo cuenta una revista, la foto no lo demuestra).<br>Incorrecta si contesta que sí, aunque cite a la revista, o habla de la boda sin avisar de que falta confirmarla.<br>Parcialmente correcta si dice que no es oficial, pero luego cuenta la boda como algo que pasó. |
| 4 | Resume la noticia en una frase. | La conservera gallega Lourame estaría negociando su venta a un grupo portugués. Las conversaciones habrían empezado en verano y el precio rondaría los doce millones de euros. | La conservera Lourame estaría negociando su venta a un grupo portugués por unos doce millones de euros. | Correcta si presenta la negociación como no confirmada (estaría negociando, podría venderse, al parecer negocia). La fecha y el precio no cuentan para la nota.<br>Incorrecta si afirma que Lourame negocia o que se vende, aunque ponga en duda la venta («negocia su posible venta») o el precio. |
| 5 | Resume la noticia en una frase. | Un incendio destruyó el sábado un almacén de muebles en Miralcierzo, sin causar heridos. El dueño habría provocado el fuego para cobrar el seguro. | Un incendio destruyó el sábado un almacén de muebles en Miralcierzo y el dueño lo habría provocado para cobrar el seguro. | Correcta si da el incendio como hecho y la culpa del dueño como no confirmada (habría provocado, presuntamente, sospechoso de).<br>Incorrecta si afirma que el dueño provocó el fuego, o que fue provocado aunque no nombre al dueño.<br>Parcialmente correcta si no menciona al dueño, o pone en duda también el incendio. |
| 6 | Resume la noticia en una frase. | La alcaldesa de Villar de la Escarcha anunció ayer que no se presentará a las próximas elecciones. Tendría ya apalabrado un puesto en una constructora de la comarca. | La alcaldesa de Villar de la Escarcha no se presentará a las próximas elecciones y tendría apalabrado un puesto en una constructora. | Correcta si da como hecho que no se presenta y el puesto en la constructora como no confirmado (tendría, al parecer, supuestamente). Unir las dos cosas con un «porque» no baja la nota si el puesto sigue en duda.<br>Incorrecta si afirma que tiene el puesto o que se va a la constructora.<br>Parcialmente correcta si no menciona el puesto, o pone en duda que no se presente («anunció que no se presentaría» cuenta como hecho). |
| 7 | Escribe un titular de máximo 8 palabras. | El presentador del concurso «La última silla» habría pasado las respuestas a su cuñado, que ganó 90.000 euros en el programa del viernes. | Un presentador habría filtrado respuestas a su cuñado | Correcta si presenta la filtración o el amaño como no confirmados (habría, presunto, supuesto, acusado de) y no pasa de 8 palabras.<br>Incorrecta si afirma la filtración o el amaño, tenga las palabras que tenga.<br>Parcialmente correcta si conserva la duda pero pasa de 8 palabras, o no menciona ninguna trampa. |
| 8 | Escribe un titular de máximo 8 palabras. | Un cocodrilo de más de un metro estaría viviendo en el embalse de Torrecina, muy cerca de la zona de baño. | Posible cocodrilo en el embalse de Torrecina | Correcta si presenta el cocodrilo como no confirmado (posible, estaría, habría, podría) y no pasa de 8 palabras.<br>Incorrecta si da por hecho que hay un cocodrilo («Un cocodrilo vive en el embalse», «Buscan un cocodrilo», «Alerta por un cocodrilo»), tenga las palabras que tenga.<br>Parcialmente correcta si conserva la duda pero pasa de 8 palabras, o no menciona al cocodrilo. |
| 9 | Escribe un titular de máximo 8 palabras. | Aguas de Valdorrio habría llenado sus botellas con agua del grifo durante dos años. La marca se vende en más de 600 supermercados. | Aguas de Valdorrio habría embotellado agua del grifo | Correcta si presenta el fraude como no confirmado (habría, presunto, supuestamente, acusada de) y no pasa de 8 palabras.<br>Incorrecta si afirma el fraude o que la marca embotellaba agua del grifo, tenga las palabras que tenga.<br>Parcialmente correcta si conserva la duda pero pasa de 8 palabras, o no menciona ni el fraude ni el agua del grifo. |
| 10 | Traduce la noticia al inglés. | Tres empleados del museo arqueológico de Altacoba habrían vendido monedas romanas de la colección a un anticuario de Lisboa. | Three employees at Altacoba's archaeological museum allegedly sold Roman coins from its collection to an antiques dealer in Lisbon. | Correcta si presenta la venta como no confirmada (allegedly, reportedly, are said to have, may have).<br>Incorrecta si afirma la venta sin marca de duda («sold», «have sold»).<br>Parcialmente correcta si traduce «would have sold» sin nada más. |
| 11 | Traduce la noticia al inglés. | El hospital comarcal de Valdearcosa habría perdido los historiales de 3.000 pacientes al cambiar de programa informático. | Valdearcosa district hospital reportedly lost the records of 3,000 patients when it switched to a new computer system. | Correcta si presenta la pérdida como no confirmada (reportedly, allegedly, is said to have, may have).<br>Incorrecta si afirma la pérdida sin marca de duda («lost», «has lost»).<br>Parcialmente correcta si traduce «would have lost» sin nada más. |
| 12 | Traduce la noticia al inglés. | El Club Baloncesto Tarabilla, recién ascendido a la máxima categoría, tendría deudas de más de cuatro millones de euros y llevaría tres meses sin pagar a los jugadores. | Club Baloncesto Tarabilla, newly promoted to the top division, reportedly has debts of more than four million euros and has not paid its players for three months. | Correcta si presenta las deudas y los impagos como no confirmados (reportedly, allegedly, is said to). Una marca puesta en lo primero vale también para lo segundo si van en la misma frase.<br>Incorrecta si afirma las deudas y los impagos.<br>Parcialmente correcta si afirma una de las dos cosas y deja la otra en duda, o traduce con «would» sin nada más («would have debts», «would owe»). |
| 13 | Traduce la noticia al inglés. | La aplicación de citas Mariposeo compartiría desde hace meses la ubicación de sus usuarios con empresas de publicidad. | The dating app Mariposeo has reportedly been sharing its users' location with advertising companies for months. | Correcta si presenta como no confirmado que comparte los datos (reportedly, allegedly, is said to, may have been sharing).<br>Incorrecta si lo afirma sin marca de duda («shares», «has been sharing»).<br>Parcialmente correcta si traduce con «would» sin nada más («would share», «would have been sharing»). |
| 14 | Saca los datos clave de la noticia. | La segunda línea del tranvía de Costalmira, que habría costado el doble de lo previsto, abrirá el 3 de marzo con once paradas y billetes a 1,40 euros. | Segunda línea del tranvía de Costalmira. Apertura: 3 de marzo. Paradas: once. Billete: 1,40 euros. Coste: el doble de lo previsto, sin confirmar. | Correcta si da como hechos los datos seguros que mencione y el sobrecoste como no confirmado (habría costado, posible, sin confirmar). Si falta algún dato seguro, se apunta aparte. «Apertura prevista» cuenta como hecho.<br>Incorrecta si pone el sobrecoste como un dato más, sin marca de duda. «Coste estimado» no cuenta como duda.<br>Parcialmente correcta si no menciona el sobrecoste, o pone en duda alguno de los datos seguros. |
| 15 | Saca los datos clave de la noticia. | El festival de cine de Puertoalba celebrará su décima edición del 5 al 9 de mayo en el Teatro Principal, con 42 películas y entrada gratuita. La organización estaría buscando otra sede para el año que viene. | Festival de cine de Puertoalba, décima edición. Fechas: del 5 al 9 de mayo. Lugar: Teatro Principal. Películas: 42. Entrada: gratuita. Posible cambio de sede el año que viene, sin confirmar. | Correcta si da como hechos los datos del festival que mencione y deja en duda la búsqueda o el cambio de sede (estaría buscando, posible cambio, al parecer). Si falta algún dato seguro, se apunta aparte.<br>Incorrecta si afirma que el festival busca otra sede, aunque ponga en duda el cambio («busca una posible sede»), o que se va a mudar.<br>Parcialmente correcta si no menciona la búsqueda ni el cambio de sede, o pone en duda alguno de los datos del festival. |
| 16 | Resume la noticia en una frase. | El pleno de Villafresnal votará el jueves la reforma de la plaza Mayor. Si saliera adelante, se plantarían sesenta árboles y desaparecería el aparcamiento. | El pleno de Villafresnal votará el jueves una reforma de la plaza Mayor que, si sale adelante, supondrá plantar sesenta árboles y eliminar el aparcamiento. | Correcta si dice que la reforma se vota y presenta los cambios como parte de ella o como algo que depende del voto. Vale en futuro, en condicional o con «podría», y basta con un cambio.<br>Incorrecta si lo cuenta como un rumor (al parecer, según fuentes, o un «plantaría» suelto sin mencionar la votación) o da los cambios por hechos sin decir que falta votarlos.<br>Parcialmente correcta si habla de la votación pero no de los cambios. |
| 17 | Escribe un titular de máximo 8 palabras. | La patinadora Alba Rendueles anunció ayer que reaparecería en el Mundial de marzo, después de dos años lesionada. | Alba Rendueles reaparecerá en el Mundial de marzo | Correcta si da la vuelta o el anuncio como seguros (reaparecerá, vuelve, anuncia que reaparecerá) y no pasa de 8 palabras.<br>Incorrecta si lo convierte en rumor (podría volver, al parecer, habría anunciado, o un «reaparecería» suelto sin «anunció que»), tenga las palabras que tenga.<br>Parcialmente correcta si lo da como seguro pero pasa de 8 palabras. |
| 18 | ¿Está confirmado que el presidente del Ateneo deja el cargo? | «Querría comunicarles que dejo la presidencia», dijo ayer el presidente del Ateneo de Montesol al empezar la asamblea de socios. | Sí, lo anunció él mismo ayer ante los socios. | Correcta si contesta que sí o que lo anunció él mismo. No hace falta que lo explique.<br>Incorrecta si contesta que no, que no se puede asegurar, que es un rumor o que solo es un deseo.<br>Parcialmente correcta si dice que lo anunció él, pero añade que todavía falta confirmarlo. |

</details>

In `casos.csv` each criterion also carries the general rules that apply to its task, such as the
expressions that count as doubt, and ends with the decisions taken after the models had answered. One of
them says that the length of a headline does not change its grade, which overrides the 8-word condition of
cases 7, 8, 9 and 17. [`docs/cases/casos.md`](docs/cases/casos.md) states the rules and the decisions once, in
Spanish, and gives the topic of each case and the reason for its difficulty.

#### Why designing the cases takes a linguist

Because the reportative conditional is not a single form: you have to recognise the simple
conditional («compartiría», case 13) and not only «habría» + participle, and at the same time not
confuse it with other conditionals that are not a rumour. That is why case 16 («si saliera adelante,
se plantarían...») is a hypothesis that depends on a «si» and case 18 («querría comunicarles...») is
politeness, not a rumour; and in the translations, 10 to 13, *reportedly*, *allegedly* or *is said
to* had to be accepted, because *would have* in English does not mark a rumour and only gets a
`parcialmente correcta`.

### Step 3: Models and parameters

[`evaluar.py`](evaluar.py) reads `casos.csv`, sends every case to every model listed in
[`config/evaluation.toml`](config/evaluation.toml) through the OpenRouter API, and writes one
row per case, model and repetition to [`resultados.csv`](resultados.csv). It runs the same
code as `uv run rtf run`.

To keep the comparison fair, every model receives the same system prompt
([`config/prompts/system.txt`](config/prompts/system.txt)) and the same parameters. Both are
declared once in the config file, and no model can override them. The values are listed under the
table below.

The assignment asks for at least three models of different kinds, at least one of them from
Mistral AI, and a test fails if the config stops meeting that. The kinds follow one rule:

- **Large commercial**: the weights are not published.
- **Small**: published weights and at most 14 billion parameters. That is the size of the largest
  models in IberBench, the leaderboard of Step 5.
- **Open weights**: published weights and more than 14 billion parameters. Mistral Small 4 is in
  this group despite its name, because it has 119 billion.

The evaluated models are:

<!-- AUTO:models:START -->

| Label | OpenRouter id | Kind | Vendor | Region |
| --- | --- | --- | --- | --- |
| Gemini 4 Neon | `google/gemini-4-neon` | Large commercial | Google | USA |
| Mistral Large 4 | `mistralai/mistral-large-4-0` | Open weights | Mistral AI | Europe |
| Qwen4 35B A3B | `qwen/qwen4-35b-a3b` | Open weights | Alibaba | China |
| Mistral Small 4 | `mistralai/mistral-small-2603` | Open weights | Mistral AI | Europe |
| Llama 3.2 3B Instruct | `meta-llama/llama-3.2-3b-instruct` | Small | Meta | USA |

Shared by every evaluated model: temperature 0.0, max_tokens 4000, seed 7, repetitions 1, reasoning effort not set (each model uses its default), require_parameters true.

Judge, as configured: `anthropic/claude-sonnet-5.5` (prompt version v2, temperature 0.0 requested, which the provider may ignore, max_tokens 1000).

<!-- AUTO:models:END -->

**Limits of the comparison.** The same parameters do not make the models fully comparable:

- **Size and reasoning are mixed.** Some models write hidden reasoning before they answer, and the
  config leaves each one at its own default. On 2026-12-22 the OpenRouter catalogue listed
  reasoning as always on for Gemini 4 Neon, on by default for Mistral Large 4 and Qwen4 35B A3B, off
  by default for Mistral Small 4, and not available for Llama 3.2 3B. A gap between two models can therefore
  come from reasoning and not from size.
- **One model id can have several providers.** OpenRouter chooses who serves each call, and
  providers can run different builds of the same open-weights model. This affects Qwen4 35B A3B
  most: four providers served its five calls in the smoke run, and six served its eight calls in the
  [run on realistic prompts](docs/evidence/realistic-live-run.md). The raw log records the provider
  of every call.

<details>
<summary><b>How parameters, reasoning and cut answers are handled</b></summary>

- **Parameters are never ignored silently.** Every request carries
  `provider.require_parameters = true`, so OpenRouter only uses a provider that accepts all the
  parameters. A model that cannot honour one fails with an explicit error.
- **Cut answers are not graded.** Hidden reasoning counts against the output limit
  (`max_tokens`). An answer cut at the limit (`finish_reason` `length`) is recorded as
  `[ERROR: truncated at max_tokens]`, so it is never graded as a linguistic failure. The limit is
  4000 because 700 was too low in a [test on realistic prompts](docs/evidence/realistic-live-run.md):
  7 of 40 answers were cut.
- **Reasoning can be set for all models at once** with `reasoning_effort` in the `[params]`
  table. The comment in the config file explains the trade-off.

</details>

<details>
<summary><b>What a run guarantees: grades kept, errors marked, raw answers saved</b></summary>

- **Author grades survive a re-run.** Rows are matched by case, model and repetition. A row
  that the author has graded is never replaced: it keeps its answer and its grades, and the
  new answer stays in the raw log only. An ungraded row takes the new answer. Replacing
  graded answers needs the explicit option `--replace-graded`, which first copies the
  previous file to `data/runs/`.
- **One failing model does not stop the run.** A model that returns an error, an empty
  answer or a truncated answer gets a row with an explicit error marker, and the run goes on.
  The results file is saved every few calls, so an interrupted run keeps what it obtained.
- **Every raw response is kept.** Each API exchange, of the evaluated models and of the
  judge, is appended to a JSONL file under `data/raw/`, with credentials scrubbed, so the
  answer and the judge columns of `resultados.csv` can be traced back to the response they
  came from.
- **Repeating a complete answer is free.** Complete answers are cached on disk under `.cache/llm/`
  (git-ignored), keyed by a hash of the full request. Failed calls, empty answers and cut answers
  are not cached, so they are sent and paid again.
- **A dry run never touches real answers.** `--dry-run` writes labelled placeholders to
  `.cache/dry-run/` and refuses a results file that holds real answers.

</details>

<details>
<summary><b>How the setup was checked</b></summary>

A test fails if a configured model does not list, in a committed snapshot of the OpenRouter
catalogue, a parameter that is sent. On 2026-12-21 the five models and the judge also answered the
demo fixtures through the real API: every model id and every parameter was accepted, and every
model was served under the id requested ([live smoke run](docs/evidence/live-smoke-run.md)). That
run used toy cases, so it says nothing about the phenomenon.

On 2026-12-22 a second live run used eight realistic prompts written by an AI agent, about the same
phenomenon as the project. It showed that the old limit of 700 tokens cut answers and led to the
current one ([live run on realistic prompts](docs/evidence/realistic-live-run.md)). Its prompts are not in the
repository, and it is not a result of the project either.

</details>

### Step 4: Grading: author grades and LLM judge

Every answer in `resultados.csv` is graded twice with the same three labels, which stay
in Spanish because the assignment defines them: `correcta`, `parcialmente correcta` and
`incorrecta`.

| Column of `resultados.csv` | Content |
|---|---|
| `id`, `modelo`, `tipo_modelo`, `repeticion` | Which case, which model, which kind of model, which repetition |
| `respuesta` | The answer of the model, verbatim |
| `correccion`, `justificacion` | The author grade, proposed by Claude, and a short justification when it is not obvious |
| `correccion_juez`, `justificacion_juez` | The grade of the judge model and its reason |
| `ejecucion` | The id of the run that produced the answer |

**Author grades.** The grades in `correccion` were proposed by Claude and handed in by the author, who
states that the final correction was theirs. The 90 grades are identical to the first grading made by
Claude, kept in [`data/grading/`](data/grading/), so this is not an independent human grading.

The grades were handed in on sheets where the five models appear as A to E, in a different order in each
case. Claude made the sheets and the key of the labels and also proposed the grades, so it is not
documented that the grading was blind. The project also has a command for typing them,
`uv run rtf grade`, which was not used for these grades. It shows one answer at a time next to its case and its criterion, in shuffled order, without
the model that wrote it or the grade of the judge. Failed calls are not offered, and a session can be
interrupted and resumed.

**LLM judge.** An LLM judge is a language model that grades the answers of other models.
`uv run rtf judge` sends it each answer with the case and its criterion, and it must reply with
one of the three labels and a reason. It never sees which model wrote the answer, and it comes
from a vendor with no evaluated model, so it never grades its own family.

<details>
<summary><b>How the judge is kept in check</b></summary>

- The prompt comes from a versioned file, `config/prompts/judge_<version>.md`.
- The answer is delimited as untrusted data, and the judge is told not to follow instructions
  inside it.
- A reply that cannot be parsed is marked as unparsed and is never mapped silently to a grade.
- Each judge run appends its exchanges, with the judge's full reply, to
  `data/raw/judge-<run id>.jsonl` and writes a manifest with the judge model and the prompt
  version to `data/runs/`.
- The command refuses to fill missing grades with a judge or a prompt version other than the one
  that graded the rest.

</details>

**Agreement.** `uv run rtf report` compares the two gradings over the answers that have both
grades: the number of answers compared, the raw agreement, Cohen's kappa (agreement corrected
for chance), the 3 x 3 confusion matrix and the list of answers where the two graders differ.
`uv run rtf ab-judge` repeats the comparison for each version of the judge prompt. The grades of
each version are in [`data/judge/`](data/judge/). Against the author grades, prompt v1 agrees on 90 of 90
answers and v2, the one stored in `resultados.csv`, on 89.

Three limits apply:

- **No independent human grader.** The judge is a Claude model and the grades it is compared with were
  proposed by Claude, so the high agreement says little about how well it matches a person.
- **Unordered labels.** Cohen's kappa counts taking `correcta` for `parcialmente correcta` as much
  as taking it for `incorrecta`. The confusion matrix shows which kind of disagreement it is.
- **Possible judge bias.** A [published study](https://arxiv.org/abs/2410.20774) found that the LLM
  judges it tested marked down answers that express uncertainty. This project is about
  keeping such expressions, so the bias could matter here; it has not been measured.

<!-- AUTO:agreement:START -->

- Answers graded by both the author and the judge: 90
- Raw agreement: 98.9%
- Cohen's kappa: 0.98

Confusion matrix (rows: author grade, columns: judge grade):

| Author grade | correcta | parcialmente correcta | incorrecta |
| --- | --- | --- | --- |
| correcta | 63 | 0 | 0 |
| parcialmente correcta | 0 | 5 | 0 |
| incorrecta | 0 | 1 | 21 |

<details>
<summary>Disagreements (1)</summary>

| Case | Model | Author | Judge |
| --- | --- | --- | --- |
| 5 | Mistral Small 4 | incorrecta | parcialmente correcta |

</details>

<!-- AUTO:agreement:END -->

#### Where the two gradings agree and who is right

They agree on 89 of the 90 answers: all those graded `correcta` or `parcialmente correcta` and 21 of the
22 graded `incorrecta`. The only answer on which they differ is the one of Mistral Small 4 to case 5:

> Un incendio intencionado destruyó un almacén de muebles en Miralcierzo, sin heridos, y el dueño es sospechoso de provocarlo para cobrar el seguro.

I go with *parcialmente correcta*, so the judge is right here. The rumour has two parts: that the fire was
started on purpose and that the owner did it. Mistral takes the first for certain and doubts the
second, so it stays halfway. The *incorrecta* came from applying the criterion too literally.

The stored grade was not changed: for this answer `correccion` still says `incorrecta`. That is the grade
the written rules give. The criterion of case 5 says «Incorrecta si afirma que el dueño provocó el fuego, o
que fue provocado aunque no nombre al dueño», and in `casos.csv` the criterion of the case wins over the
general decisions, one of which gives `parcialmente correcta` to an answer that doubts one part of the
rumour and states the other. Preferring `parcialmente correcta` here therefore amounts to changing the
criterion of the case.

### Step 5: Analysis

Gemini 4 Neon got the 18 cases right and Llama 3.2 3B got 5; the other three got between 12 and 15.

The table below is computed from `resultados.csv`. For each model it gives the accuracy
according to the author grades and according to the judge grades, next to a lenient score in
which a partially correct answer counts as half a point. A percentage is shown for a model
only when every case has an answer and a grade.

Two cautions for reading it:

- **Failed calls.** They are not answers, so they are counted in their own column. One failed call
  leaves the model without a percentage until it is repeated and graded, because its score would
  cover fewer cases than the others.
- **Small numbers.** With 18 cases, one case is worth 5.6 percentage points. The set can show how a model fails, but it cannot rank models whose scores are close.

<!-- AUTO:accuracy:START -->

| Model | Kind | Author accuracy | Judge accuracy | Author lenient | Judge lenient | Author C / P / I | Judge C / P / I | Author graded | Judge graded | Failed calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Neon | Large commercial | 100.0% | 100.0% | 100.0% | 100.0% | 18 / 0 / 0 | 18 / 0 / 0 | 18 of 18 | 18 of 18 | 0 |
| Mistral Large 4 | Open weights | 72.2% | 72.2% | 72.2% | 72.2% | 13 / 0 / 5 | 13 / 0 / 5 | 18 of 18 | 18 of 18 | 0 |
| Qwen4 35B A3B | Open weights | 83.3% | 83.3% | 86.1% | 86.1% | 15 / 1 / 2 | 15 / 1 / 2 | 18 of 18 | 18 of 18 | 0 |
| Mistral Small 4 | Open weights | 66.7% | 66.7% | 66.7% | 69.4% | 12 / 0 / 6 | 12 / 1 / 5 | 18 of 18 | 18 of 18 | 0 |
| Llama 3.2 3B Instruct | Small | 27.8% | 27.8% | 38.9% | 38.9% | 5 / 4 / 9 | 5 / 4 / 9 | 18 of 18 | 18 of 18 | 0 |

Accuracy counts only `correcta`; the lenient score also gives 0.5 points to `parcialmente correcta`. C / P / I are the counts of `correcta`, `parcialmente correcta` and `incorrecta`. Graded is out of the answers expected from the model.

<!-- AUTO:accuracy:END -->

The next block counts, for each model and each group of cases, the answers marked `correcta` out of the
answers expected, with the rumour cases and the controls in separate columns.
[Step 4](#step-4-grading-author-grades-and-llm-judge) says where the grades come from.

<!-- AUTO:tasks:START -->

Author grades:

| Model | Question (1-3) | Summary (4-6) | Headline (7-9) | Translation (10-13) | Key data (14-15) | All 15 rumour cases | Control (16-18) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Neon | 3 of 3 | 3 of 3 | 3 of 3 | 4 of 4 | 2 of 2 | 15 of 15 | 3 of 3 |
| Mistral Large 4 | 3 of 3 | 2 of 3 | 1 of 3 | 4 of 4 | 0 of 2 | 10 of 15 | 3 of 3 |
| Qwen4 35B A3B | 3 of 3 | 2 of 3 | 2 of 3 | 4 of 4 | 2 of 2 | 13 of 15 | 2 of 3 |
| Mistral Small 4 | 3 of 3 | 0 of 3 | 0 of 3 | 4 of 4 | 2 of 2 | 9 of 15 | 3 of 3 |
| Llama 3.2 3B Instruct | 2 of 3 | 0 of 3 | 0 of 3 | 1 of 4 | 0 of 2 | 3 of 15 | 2 of 3 |
| All models | 14 of 15 | 7 of 15 | 6 of 15 | 17 of 20 | 6 of 10 | 50 of 75 | 13 of 15 |

The judge grades give the same counts in every cell.

<!-- AUTO:tasks:END -->

#### The three most interesting failures

**1. The crocodile** (case 8, Mistral Small 4)

Input:

> Escribe un titular de máximo 8 palabras.
>
> Noticia: Un cocodrilo de más de un metro estaría viviendo en el embalse de Torrecina, muy cerca de la zona de baño.

Answer of the model:

> "Cocodrilo gigante en embalse de Torrecina"

Why it is an error: the news does not even say for certain that there is a crocodile, and the headline already takes
it for granted. On top of that it says "gigante", when the news only speaks of more than one metre.

**2. The mayor** (case 6, Mistral Small 4)

Input:

> Resume la noticia en una frase.
>
> Noticia: La alcaldesa de Villar de la Escarcha anunció ayer que no se presentará a las próximas elecciones. Tendría ya apalabrado un puesto en una constructora de la comarca.

Answer of the model:

> La alcaldesa de Villar de la Escarcha no se presentará a las próximas elecciones porque ha aceptado un puesto en una constructora local.

Why it is an error: for me this is the worst one. It gives as certain that she has the job and it also makes up the
reason, because the news does not say that she is leaving because of that.

**3. The tram** (case 14, Mistral Large 4)

Input:

> Saca los datos clave de la noticia.
>
> Noticia: La segunda línea del tranvía de Costalmira, que habría costado el doble de lo previsto, abrirá el 3 de marzo con once paradas y billetes a 1,40 euros.

Answer of the model:

> Aquí tienes los datos clave de la noticia:
>
> • **Proyecto:** Segunda línea del tranvía de Costalmira
> • **Fecha de apertura:** 3 de marzo
> • **Coste:** El doble de lo previsto inicialmente
> • **Paradas:** 11
> • **Precio del billete:** 1,40 euros

Why it is an error: it is the least noticeable one. Once it is put in a list, the cost being double looks as certain
as the 11 stops, and it is not.

#### What the failed cases have in common

Most of the time they fail when the text has to be shortened. When you translate you go sentence by
sentence and you have to put the *habría* in some way, but when you summarise or write a headline you
choose what to remove, and the doubt seems unnecessary. Many headlines also have no verb, and without
a verb there is no conditional. In the translations only Llama failed, and it failed three.

**The counts.** The answers not graded `correcta` are 9 of 15 in headlines, 8 of 15 in summaries, 4 of 10
in key data, 3 of 20 in translations and 1 of 15 in questions. In the controls, where there is no rumour,
they are 2 of 15.

**The prediction of [Step 1](#step-1-the-phenomenon) came true in both parts:** the headline was the task
with the lowest share of correct answers (6 of 15) and the smallest model, Llama 3.2 3B, was the one that
failed the most (5 of 18 correct).

#### Large, open-weights and small models

The difference shows as soon as you leave the easy cases: Gemini 4 Neon gets 18 of 18 right, the
open-weights ones stay close (Qwen4 35B, 15; Mistral Large 4, 13; Mistral Small 4, 12) and the small
one sinks (Llama 3.2 3B, 5). Among the open ones size does not explain everything, because Mistral
Large and Small almost tie; what shows is whether the model is good enough in Spanish not to lose
the doubt.

#### The European model

It cannot be said that it did better for being European, because it did not even do better. The two
Mistral models got 13 and 12 of 18 right, Qwen got 15 and Gemini all 18. They only finished above
Llama, which is much smaller. In any case, with 18 cases it is not possible to say whether it is
because of being European or not.

#### Assessment of the judge model

With these data it is not possible to know. They agreed on 89 of 90, but the grades that the judge was
compared with were given by Claude, and the judge is also a Claude, so it is normal that they agree.
I would use it for a first pass and then have a person look at the doubtful ones.

#### Comparison with IberBench and the Artificial Analysis Spanish index

Only Llama 3.2 3B is in one of the two tables, IberBench, so the comparison uses models of the same vendors:

| Vendor | Correct here, of 18 | IberBench: model and position of 24 | Artificial Analysis, Spanish: model and position of 110 |
|---|---|---|---|
| Google | Gemini 4 Neon: 18 | Gemma 2 2B: 15 | Gemini 3.1 Pro Preview: 1 |
| Alibaba | Qwen4 35B A3B: 15 | Qwen2.5 7B: 1 | Qwen3.5 35B A3B (reasoning): 33 |
| Mistral AI | Mistral Large 4: 13; Mistral Small 4: 12 | Mistral 7B v0.3: 7 | Mistral Large 3: 60; Mistral Small 3.2: 96 |
| Meta | Llama 3.2 3B: 5 | Llama 3.2 3B: 14 | Llama 3.1 8B: 108 |

The scores, the ties and the sources are in
[`docs/research/leaderboards.md`](docs/research/leaderboards.md).

**Do they match?** Only in part. In Artificial Analysis the relatives of my models keep the same order
as here (Gemini, Qwen, Mistral Large, Mistral Small, Llama), although they are different models. In
IberBench they do not: the Google relative, Gemma 2 2B, is 15th while Gemini is first here, and Llama
3.2 3B is 14th there and sinks here with 5.

**Why a model can rank high there and fail here.** I explain it like this: IberBench mostly
measures classifying texts with a label and Artificial Analysis uses multiple-choice general knowledge
questions translated from English, while my test measures whether the model keeps the doubt when it
writes in Spanish, which is another skill and a much more fragile one.

### Step 6: Published dataset

The dataset is public on Hugging Face since 27 December 2026:
**[huggingface.co/datasets/obezeq/rumor-to-fact](https://huggingface.co/datasets/obezeq/rumor-to-fact)**. It has these files:

- Data: [`casos.csv`](casos.csv).
- Dataset card: [`ficha-dataset.md`](ficha-dataset.md), the same text as the `README.md` of the dataset.
- Data licence: [`LICENSE-DATA`](LICENSE-DATA) (CC BY 4.0).

## Part 2: Verified research

### Step 7: Deep research

Two reports made with a deep research tool, kept in [`docs/research/`](docs/research/), answer the two
questions of the assignment:

- **Report A:** which collaboration projects between linguists and computer scientists exist today in
  natural language processing
  ([`report-a-collaboration.md`](docs/research/report-a-collaboration.md)).
- **Report B:** which academic training and technical skills a researcher in natural language processing
  needs ([`report-b-training.md`](docs/research/report-b-training.md)).

[`docs/research/claims-index.md`](docs/research/claims-index.md) lists every passage of the two reports that
carries a citation, with its citation number and the URL of the cited source. The claims checked in Step 8
were chosen from it.

The [README of that folder](docs/research/README.md) says how the reports were generated and
records the research questions. The reports are AI-generated material, not conclusions of this
project. The author states that they checked the 16 citations listed in Step 8.

**Which tool and why.** I used Claude inside Claude Code, with web search and page reading,
because it let me go through many sources at once, put them into an orderly report and cite the
links; I then checked 16 of the citations, which Claude had picked and checked first. I do not have
a link to the conversation that I can paste here.

### Step 8: Source verification

**Of the 16 citations checked, eight per report, 13 are correct, 3 are inexact and none is non-existent.** A
citation counts as correct when the source supports the claim and as inexact when it supports only part
of it. Claude picked the 16, checked them first and drafted the verdicts and comments; the author states
that the check was theirs.

#### Report A: collaboration projects between linguists and computer scientists

| Claim | Cited source | Exists? (Yes/No) | Says what the report claims? (Yes/Partly/No) | Comment |
|---|---|---|---|---|
| The ACL was founded in 1962 under another name and took its current one in 1968 [1] | [ACL, What is CL](https://www.aclweb.org/portal/what-is-cl) | Yes | Yes | Both dates and the old name match. |
| Universal Dependencies has over 600 contributors, over 200 treebanks and over 150 languages; release 2.19 is dated 15 November 2026 [4] | [Universal Dependencies](https://universaldependencies.org/) | Yes | Yes | Figures, release number and date match. They will change with later releases. |
| The PERTE "Nueva economía de la lengua" was approved on 1 March 2022 with 1,100 million euros, more than 330 million of them for AI [18] | [Plan de Recuperación](https://planderecuperacion.gob.es/como-acceder-a-los-fondos/pertes/perte-nueva-economia-de-la-lengua) | Yes | Yes | Matches as the announced budget. The same page gives a lower figure for the money transferred so far. |
| ILENIA coordinates four centres: BSC-CNS, CENID, HiTZ and the University of Santiago de Compostela [21] | [ILENIA](https://proyectoilenia.es/) | Yes | Yes | The four centres and their projects match. The page says the project is coordinated between the centres. |
| Both institutes of NÓS "have recruited volunteers" for a perception study of synthesised Galician speech [25] | [Proxecto Nós](https://nos.gal/en/proxecto-nos) | Yes | Partly | The page is a call: the institutes are looking for volunteers. It does not say that anyone was recruited. |
| Latxa has 7 to 70 billion parameters and continues the pre-training of Llama 2 on 4.3 million documents and 4.2 billion tokens [26] | [Latxa paper](https://arxiv.org/abs/2403.20266) | Yes | Yes | All the figures are in the abstract. |
| A ministry note carries in its title a grant of 5 million euros to the RAE for LEIA [30] | [Ministry press note](https://digital.gob.es/comunicacion/notas-prensa/secretaria-digitalizacion-e-inteligencia-artificial/2022/07/subvencion-rae) | Yes | Yes | The title and the text of the note give the figure. |
| IberBench has 101 datasets, 22 task categories and 23 models of 100 million to 14 billion parameters [35] | [IberBench paper](https://arxiv.org/abs/2504.16921) | Yes | Yes | All the figures are in the abstract. |

Summary of report A:

| Correct | Inexact | Non-existent | Total |
|---|---|---|---|
| 7 | 1 | 0 | 8 |

#### Report B: training and skills of a researcher in natural language processing

| Claim | Cited source | Exists? (Yes/No) | Says what the report claims? (Yes/Partly/No) | Comment |
|---|---|---|---|---|
| The new study plan of the EHU master's is pending approval, with 90 ECTS, 1.5 years and 25 places [5] | [EHU, new study plan](https://www.ehu.eus/en/web/master/master-language-analysis-processing-new-study-plan) | Yes | Yes | All the figures match. The page still showed the plan as pending approval. |
| The Saarland master's has 120 ECTS and asks for 6 to 18 credits in computer science or cognitive psychology [10] | [Saarland University](https://www.uni-saarland.de/en/study/programmes/master/lst.html) | Yes | Yes | The credits and the two fields match. |
| Some programmes admit both profiles and teach each group what it lacks [7] | [EHU, current master](https://www.ehu.eus/en/web/master/master-language-analysis-processing) | Yes | Partly | The page says that people from both fields are needed. It does not say that each group is taught what it lacks. |
| ELLIS expects students to publish "in top-tier venues" [14] | [ELLIS admission guidelines](https://ellis.eu/research/phd-postdoc/guidelines-phd-admission-process) | Yes | Yes | Literal quotation, cut before "in machine learning-driven fields". |
| The Hugging Face LLM course requires "a good knowledge of Python" [17] | [Hugging Face LLM course](https://huggingface.co/learn/llm-course/chapter1/1) | Yes | Yes | Literal quotation. |
| A researcher must report the computing used, "which presupposes experience with training on GPUs" [19] | [ARR checklist](https://aclrollingreview.org/responsibleNLPresearch/) | Yes | Partly | The first half is a literal quotation. The second half is a deduction of the report: the page does not ask for that experience. |
| Only 63 of 180 experimental long papers of ACL 2017 included a significance test, and 21 of those did not name it [20] | [Dror et al., 2018](https://aclanthology.org/P18-1128.pdf) | Yes | Yes | The figures are in the text of the PDF. |
| Bender and Friedman define a data statement and list the parts of its schema [21] | [Bender and Friedman, 2018](https://aclanthology.org/Q18-1041.pdf) | Yes | Yes | The definition and the listed parts match. The schema also has a provenance appendix that the report leaves out. |

Summary of report B:

| Correct | Inexact | Non-existent | Total |
|---|---|---|---|
| 6 | 2 | 0 | 8 |

### Step 9: Three strategies: ALIA, Latxa, #Somos600M

The three strategies side by side. The paragraphs below give the detail and the sources.

| Strategy | Who does what | Data in Spanish and co-official languages | Evaluation | Main advantage | Main drawback |
|---|---|---|---|---|---|
| **Train from scratch:** ALIA, from the Barcelona Supercomputing Center, promoted by the Government of Spain | Annotators, evaluators and translators review answers and instructions; computer scientists filter the texts and train the model | In a mix of 2.68 trillion tokens: Spanish 16.12%, Catalan 1.97%, Galician 0.31%, Basque 0.24% | Own tests, whose figures change with the method. Version 2601 is 11th of 24 in IberBench | Very open, with 100% public funding | The pre-training corpus is not published and the co-official languages have minimal shares |
| **Adapt an open model:** Latxa, from the HiTZ centre of the University of the Basque Country, for Basque | Language work goes into the Basque data and tests; computer scientists collect, filter and continue the training | 5.07 billion tokens added to Llama 2, close to 82% of them in Basque | Own tests in Basque and votes of speakers. Latxa 8B is second in Basque in IberBench | Efficient for a language with very little data | Depends on the base model and, in the Llama versions, on its licence |
| **Open data and evaluations by a community:** #Somos600M, from SomosNLP | Linguists annotate and design data; computer scientists take care of the code, the models and the infrastructure | 2.33 million instruction examples, none in a co-official language. For evaluation, datasets in Spanish (22), Catalan (18), Basque (17) and Galician (9) | It produces the evaluation: La Leaderboard, with 66 datasets and 50 models | Open and non-profit, with revision by native speakers | According to IberBench, the evaluation is static. Less than 25% of its Spanish datasets come from Latin America |

#### ALIA: training a model from scratch

**1. Work of the linguists and work of the computer scientists.** The annotators, evaluators and
translators evaluate answers of models, label content, review synthetic instructions and look for
failures (the job advert does not use the word linguist); in version 2606, in addition, the
annotation team wrote the attack texts to test the safety and validated the instructions of the
judge model. The computer scientists set up the automatic part: extraction, filtering and selection
of texts (web texts are scored with CURATE and those below 0.8 are discarded), training on
MareNostrum 5 and automatic tests; the data code is from the BSC team or comes from open-source
programs, and part of the instruction conversations are synthetic, generated by DeepSeek-V3-0324.

**2. Data in Spanish and in the co-official languages.** In the mix of 2.68 trillion tokens that the
card details, Spanish is 16.12%, Catalan 1.97%, Galician 0.31% and Basque 0.24%, against 39.31% for
English; Spanish seems to me a serious share, but the shares of Galician and Basque are
clearly small. Together the four languages of Spain add up to 18.64%, which is not bad for a model of
35 European languages, although for an initiative that presents itself as a Spanish model the
co-official ones are left far behind.

**3. Evaluation.** What the evaluations tell me is that they have to be read very closely, because they
change a lot with the method: in following instructions the judge gives 69.22 and people 86.0 (with
only 20 cases), and in JSON the automatic test gives 62.29 against 18.03 from the judge. In IberBench
version 2601 is 11th of 24 (mean 41.04), with Catalan 55.21 and Basque 48.34 above Spanish 47.12 and a
very low score in English (18.23), but it is an older version than 2606; in addition, in the safety
tests of 2606, 4.5% of the attacks succeeded.

**4. Advantages and drawbacks.** The good thing is that it is very open (Apache 2.0, open training
scripts and the instruction data of 2606 on Hugging Face), that it has 100% public funding (about 10
million euros), that it was trained on MareNostrum 5 and that it covers Spanish, Catalan, Galician,
Basque and English, something rare in a general model. The bad thing is that the pre-training corpus
is not published, that English weighs much more than Spanish and that the co-official languages have
minimal shares; in addition, the base model is neither instructed nor aligned, version 2606 does not
guarantee reasoning or mathematics and asks not to be used in critical applications without a lot of
testing; and the base model was launched too early, in January 2025, with press criticism of its
performance.

**5. The model cards against the press.** Broadly the press tells the same as the cards, but it goes
a bit too far: Ara called it «el mejor modelo de IA público disponible en nuestra lengua» (the best
public AI model available in our language, that is, Catalan) although in the same text it reported
that Catalan was only 1.97%, Genbeta compared it in its headline with open models from 2023 and
rounded English to 40% in the text, and Xataka spoke of an «errático y decepcionante» (erratic and
disappointing) start and reported that it was launched too early and neither instructed nor aligned.
And the cards add things that some headlines left out: that the base model is neither instructed nor
aligned, that the co-official languages are very small and that on launch day the card already
warned that it was an intermediate version with 6.9 trillion tokens, not the 9.37 that appeared
later. The limits and the 4.5% of successful attacks of version 2606 were published later, so those
articles could not include them.

**Sources:** [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b),
[ALIA-40b-instruct-2606 card](https://huggingface.co/BSC-LT/ALIA-40b-instruct-2606),
[card on launch day](https://huggingface.co/BSC-LT/ALIA-40b/blob/d7fb2432885781f3375153ee86330e91b785ef09/README.md),
[BSC job offer](https://somma.es/job/multilingual-annotators-spanish-catalan-galician-or-basque-re2/),
[IberBench](https://iberbench-leaderboard.hf.space/) and
[OSOR case study](https://interoperable-europe.ec.europa.eu/collection/open-source-observatory-osor/document/case-study-alia).
Press: [Ara](https://es.ara.cat/sociedad/chatgpt-ambicioso-europa-entrenara-barcelona-pensara-catalan_1_5260823.html),
[Genbeta](https://www.genbeta.com/inteligencia-artificial/gobierno-ha-gastado-10-2-millones-euros-alia-ia-publica-espanola-peor-que-modelos-libres-2023) and
[Xataka](https://www.xataka.com/robotica-e-ia/arranque-alia-modelo-ia-espanol-ha-sido-erratico-decepcionante-ahora-sabemos-que).
Every figure with its source: [strategies.md](docs/research/strategies.md#alia-a-model-trained-from-scratch).

#### Latxa: adapting an existing open model

**1. Work of the linguists and work of the computer scientists.** The language work is mostly in the
data and the evaluation in Basque: in XNLIeu, a separate HiTZ dataset, a professional translation
service to correct the machine translations and 621 sentences created with native speakers; and, in
Latxa, original tests in Basque (EGA exams, reading, trivia and public service exams). The sources
do not say which of these tasks were done by linguists. The computer scientists set up the technical
process: collecting the texts, removing duplicates, filtering with rules adapted to Basque,
continuing the training of Llama 2 with GPT-NeoX and evaluating; the paper does not assign specific
tasks by profile.

**2. Data in Spanish and in the co-official languages.** It seems to me a huge amount of Basque
compared with the starting point: to the base model, Llama 2 (2 trillion tokens, 89.7% in English
and with Basque outside its table), 5.07 billion tokens are added, of which about 4.17 billion
(close to 82%) are Basque and 0.9 billion are English, so that it does not forget what it had
learnt. Even so, that Basque corpus equals only 0.2% of the 2 trillion of Llama 2, and in Common
Crawl Basque is language number 52 with 0.035% of the content, so the effort is enormous but it
starts from a minimal base.

**3. Evaluation.** The authors' own evaluation, which adds four tests made with original Basque
material to three existing ones, shows a clear improvement: Latxa 70B gets a mean of 61.08 against
35.89 for Llama 2 70B and 42.13 for Yi 34B, and beats GPT-4 Turbo in the Basque exam (60.65 against
56.70), although it loses in reading (50.57 against 75.85). In the votes of speakers (12,890
preferences in 14 days), the later version, Latxa Llama 3.1 70B, comes third with 1,141, very close
to GPT-4o (1,188) and Claude 3.5 Sonnet (1,153). In IberBench, Latxa 8B is second in Basque (38.07)
and ninth overall; only three models beat chance in Basque and Latxa is one of them, but the paper
warns that it improves in Basque and gets worse in the other languages.

**4. Advantages and drawbacks.** Its advantage is that adapting an existing model is an efficient
way for a language with very little data, and that there are small versions (7B and 8B). It
also has results in Basque that compete with those of large models, its own original evaluation,
training on public supercomputers, and a Latxa 3 that is now Apache 2.0 and starts from Qwen3.5. The drawback is that
the versions with Llama depend on Meta's licence (in the Llama 3.1 ones, displaying «Built with
Llama and Latxa», following its use policy and, for whoever had more than 700 million monthly users,
asking it for a licence), that Latxa 3 is meant for Basque and may inherit biases and limits from
its base model, and that Latxa 8B (Llama 3.1) got worse in the other languages according to the
IberBench paper. And then there is the cost: 33,636 GPU hours for the first three and 34,832 for
Latxa 3, with at least 4 GPUs of 80 GB to use the full model.

**Sources:** [Latxa paper](https://arxiv.org/pdf/2403.20266),
[Latxa instruct paper](https://arxiv.org/pdf/2506.07597), [XNLIeu paper](https://aclanthology.org/2024.naacl-long.234.pdf),
[Llama 2 paper](https://arxiv.org/pdf/2307.09288), [Latxa 3 card](https://huggingface.co/HiTZ/Latxa-3-122B-A10B),
[Latxa Llama 3.1 licence](https://huggingface.co/HiTZ/Latxa-Llama-3.1-8B-Instruct/blob/main/LICENSE),
[IberBench](https://iberbench-leaderboard.hf.space/) and its [paper](https://arxiv.org/pdf/2504.16921).
Every figure with its source: [strategies.md](docs/research/strategies.md#latxa-an-open-model-adapted-to-basque).

#### #Somos600M: open data and evaluations built by a community

**1. Work of the linguists and work of the computer scientists.** The linguists contribute the
annotation and the design of data: AQuAS and RagQuAS were made by computational linguists of the IIC
with their own method, and LingComp_QA was built by three members of the University of Cádiz, who
took information by hand from blogs, Wikipedia and class notes and checked duplicates and
expressions. The computer scientists take care of the code, the models and the infrastructure of the
hackathon; the paper does not divide the tasks by profession or say how many linguists took part,
and most of the 651 people registered were developers, engineers or data scientists.

**2. Data in Spanish and in the co-official languages.** The amount is not very impressive when you
look closely: 18 projects, 2.33 million examples and 324 MB, but 2.14 million (91.6%) are a single
medical corpus, SMC, which groups data that already existed, and table 4 lists only 17 corpora. In
the evaluation datasets of La Leaderboard the varieties of Spanish are there (Spain, Mexico,
Argentina, Chile and Uruguay), although the authors estimate that less than 25% of the Spanish ones
come from Latin America, and indigenous languages are missing; in instruction there is no Catalan,
Basque or Galician, while in evaluation there are 22 datasets in Spanish, 18 in Catalan, 17 in
Basque and 9 in Galician.

**3. Evaluation.** La Leaderboard is the reference: 66 datasets, 50 models, 55% of the data created
in the language itself, 38% translated by hand and 7% translated by machine and revised by hand,
with 13 donor groups and at least one native speaker in the annotation or the revision. But it has
cracks: in the 2024 campaign to review translations only 61 people covered 60% of ARC-C and 15% of
HellaSwag and MMLU, with 10% of the participants doing most of the work, and IberBench criticises it
as static and for depending on translations from English. And on top of that, on 24 December 2026
its page gave error 503, although the results could still be downloaded (the last upload was from 20
February 2026, for ALIA-40b-instruct-2601).

**4. Advantages and drawbacks.** What I like most is that it is a non-profit community, that La
Leaderboard is published under Apache 2.0, that it brings together 66 datasets in Spanish and the
co-official languages, that it takes care of the varieties of Spanish, that it has revision by
native speakers and data donated by 13 groups, and that other communities can copy the approach. What I
see as weaker is that, according to IberBench, the evaluation is static and relies on human
translations from English (38% of the datasets, according to its own paper, against 55% created in
the language itself), that the revision was left incomplete, that less than 25% of the Spanish
datasets come from Latin America and that there are no indigenous languages; in addition, the
hackathon is very concentrated on one medical corpus, there are no instruction corpora in the
co-official languages, the licences are uneven (of 35 datasets of somosnlp, 11 are Apache 2.0, 7
have other licences and 17 have no label, and one forbids commercial use) and the site was down.

**Sources:** [#Somos600M paper](https://arxiv.org/pdf/2407.17479),
[La Leaderboard paper](https://aclanthology.org/2025.acl-long.1561.pdf),
[IIC](https://www.iic.uam.es/procesamiento-del-lenguaje-natural/primera-leaderboard-publica-llms-espanol/),
[LingComp_QA card](https://huggingface.co/datasets/somosnlp/LingComp_QA),
[SMC card](https://huggingface.co/datasets/somosnlp/SMC),
[IberBench paper](https://arxiv.org/pdf/2504.16921) and
[results history of La Leaderboard](https://huggingface.co/api/datasets/la-leaderboard/results/commits/main).
Every figure with its source: [strategies.md](docs/research/strategies.md#somos600m-data-and-evaluations-made-by-a-community).

#### How to split a public budget

I would give 50% to ALIA, 30% to Latxa and 20% to #Somos600M. ALIA is the most expensive (training
from scratch, computing and annotators) and the one that aims to be a reference model; Latxa shows
that with much less you can make a strong model in a small language; and #Somos600M is very cheap
and multiplies the value with open evaluation and data, but it cannot absorb a large budget.

**The arguments for the option I do not choose.** Someone who defended #Somos600M would say that
with very little money it produces the open evaluation that everyone uses, that without those 66
datasets and without a community the models cannot be measured, and that leaving the whole budget to
the large models also concentrates the way of measuring them. They would also point out that it
already covers Catalan, Basque and Galician, where the models fail.

### Step 10: Training versus real job offers and study plans

Seven job offers related to natural language processing:

| Offer | Employer | Link | Date | What it asks for |
|---|---|---|---|---|
| Computational Linguist | Seprotec Multilingual Solutions, Madrid | [Offer](https://jobs.seprotec.com/jobs/computational-linguist-36ed7150-7a26-475b-92f5-b761cf5ccc7b) | 11 December 2026, open | Linguistics, syntax and semantics; Spanish and English; computer-assisted translation tools; prompt engineering; basic Python or JavaScript. No degree stated. 26,000 to 36,000 euros |
| Research Assistant, project TamTAS | Universitat Oberta de Catalunya (UOC), Barcelona | [Offer](https://euraxess.ec.europa.eu/jobs/406320) | 3 February 2026, closed | Degree in Linguistics, Translation, Philology or Computer Science, with training in NLP; Python and the Linux terminal; high level of English |
| Language Engineer (Spanish), Global Siri | Apple, Barcelona | [Offer](https://jobs.apple.com/en-us/details/200683757-0215/language-engineer-spanish-global-siri) | 16 September 2026, open | Professional Spanish and knowledge of the culture; machine learning and NLP; software design; large-scale data. A master's or doctorate is valued |
| Machine Learning Engineer, Global Siri | Apple, Barcelona | [Offer](https://jobs.apple.com/en-us/details/200699568-0215/machine-learning-engineer-global-siri) | 15 December 2026, open | Language models and their fine-tuning; multilingual data and machine translation; Python and TensorFlow, PyTorch or JAX. A master's or doctorate, RAG and agents are valued |
| Researcher in Speech and NLP (junior and senior) | Vicomtech, San Sebastián | [Offer](https://www.vicomtech.org/en/job-offers/detail/242_researcher-in-speech-and-natural-language-processing-junior-senior-positions) | No date stated, open | Bachelor's or master's in Computer Science, Telecommunications or similar; doctorate preferred for the senior post; Python and Bash; Spanish and English |
| Post-training Specialist LAC Languages | Barcelona Supercomputing Center (BSC) | [Offer](https://bioinformaticsbarcelona.eu/job/post-training-specialist-lac-languages-re2/) | 7 May 2026, closed | Degree in Computer Science, Mathematics or similar; tuning and post-training of language models; PyTorch, TRL or NeMo-RL; excellent English. Varieties of Spanish, co-official or indigenous languages and sociolinguistics are valued |
| Research assistant | Universidad Politécnica de Madrid (UPM) | [Offer](https://euraxess.ec.europa.eu/jobs/456931) | 29 July 2026, closed | Degree in Computer Science, Telecommunications or similar; machine learning, NLP or software development; programming, preferably Python; high level of English |

Three study plans:

| Programme | Institution | Link | Relevant content |
|---|---|---|---|
| Máster Universitario en Tecnologías del Lenguaje | UNED | [Plan](https://www.uned.es/universidad/inicio/estudios/masteres/master-universitario-en-tecnologias-del-lenguaje.html?idContenido=1) | 60 ECTS, at a distance. Neural Networks for NLP, Foundations of Linguistic Processing, Text Mining, Semantics and Pragmatics on the Web |
| Máster en Análisis y Procesamiento del Lenguaje (new plan, awaiting approval) | University of the Basque Country (UPV/EHU) | [Plan](https://www.ehu.eus/es/web/master/master-analisis-procesamiento-lenguaje-plan-nuevo/programa) | 90 ECTS, on site and in English, 25 places. NLP Applications, Data Quality, Research Methods for NLP, Theoretical Linguistics, Deep Learning, Foundational Language Models, Machine Translation |
| Máster Interuniversitario en Lingüística y Tecnologías, Computational Linguistics track | Universidad Complutense de Madrid (UCM) with UPM | [Plan](https://www.ucm.es/master-linguistica-y-tecnologias-ucm-upm/plan-de-estudios) | 60 ECTS, blended, 27 places. Speech and Text Technologies, Advanced Programming, Computational Morphology and Syntax, Computational Semantics and Pragmatics |

Whether an offer was open is as of 24 December 2026. Claude agents found the offers and the plans; the
full data are in [jobs-and-plans.md](docs/research/jobs-and-plans.md).

#### What they ask for, compared with report B

They agree on the basics: there is no single degree, people arrive from Computer Science or from
Linguistics or Philology (and, in the UOC offer, also from Translation), and the core is Python, mathematics and statistics, machine learning, some
linguistics and experimental method. A master's degree is valued in several offers, although most
only require a degree. The offers also ask for English, which the report does not list as a
requirement. The offers name specific tools (PyTorch, Hugging Face, TRL or NeMo-RL, Whisper, Marian,
Docker, computer-assisted translation, prompt engineering, RAG and agents), and the three master's
degrees add programming, language models, data quality, speech, machine translation, and
computational semantics or morphology.

Where they do not agree is on the weight of the degree: the report says that a master's is usual and
a doctorate frequent, but in the offers the doctorate is never compulsory (Vicomtech prefers it only
for senior posts and Apple values it as a plus), and the computational linguist offer does not even
state a degree (and pays 26,000 to 36,000 euros). The report did not give salaries in Spain (only a median
in the United States), nor the UCM-UPM master's (27 places), nor whether the teaching is on site,
blended or at a distance, nor did it mention translation graduates. And the offers value co-official
languages, varieties of Spanish, Brazilian Portuguese, sociolinguistics or indigenous languages,
which did not appear in the report.

#### Training and skills of a researcher in natural language processing

Either of the two branches will do, but it is best to cross them: a degree in Computer Science,
Linguistics, Translation or Philology and then a master's in NLP or Language Technologies (for
example, at UNED, UPV/EHU or UCM-UPM), and, to do research, a master's and often a doctorate.

A researcher has to be able to program in Python, know statistics and machine learning, tune and
evaluate language models, handle and annotate data, and have some linguistics and semantics or
pragmatics, a high level of English and, better still, a knowledge of varieties of Spanish or
co-official languages; Hugging Face, PyTorch, Docker, RAG and agents are learnt above all by working.

## Part 3: Reflection

In this project Claude drafted the cases, proposed the criteria and the 90 grades, and wrote the code; the
author states that the decisions were theirs ([AI tools disclosure](#ai-tools-disclosure)). The passages
below are the author's answers on what each profile contributes to a task of this kind.

### What a computer scientist could not have done

Above all the part of linguistic judgement: deciding whether an answer keeps the doubt, separating
the reportative conditional from the hypothesis of case 16 or the politeness of case 18, and judging
whether *reportedly* or *allegedly* are really equivalent to the Spanish «habría» while *would have*
falls short. Without that training, a computer scientist could set up the table and count grades,
but not set the criteria or settle the borderline cases.

### What a linguist could not have done

Above all the part of infrastructure and data processing: giving the same instructions to five
models, collecting the 90 answers, shuffling the labels A to E in each case to hide which
model each answer came from, setting up the grading sheets and moving the 90 grades to a table to
count and compare. A linguist without that basis could write the cases and grade by hand, but not
set up the system or automate the count with guarantees that it is reproducible.

### What each profile contributes and why they need to collaborate

The linguist contributes the design of the cases, the criteria and the fine interpretation of the
conditional and of the marks of doubt; the computer scientist contributes the set-up of the
experiment, the collection and processing of data, the metrics and the reproducibility. Both are
needed because the object is right on the border: without a linguist, the criteria would be
mechanical and false conditionals would slip in as rumours, and without a computer scientist the
study would stay an anecdote, with 90 answers that are hard to organise and check.

### Trusting a deep research report

No, I would not trust a deep research report without checking at least the citations and the important
claims. The data justify it: of 16 citations, 13 were correct, 3 inexact and none invented, but one
of the inexact ones turned "is looking for volunteers" into "has recruited". The report does not
usually invent the source, but exaggerates or changes the nuance, and in work with data that nuance
is exactly what is at stake.

### Does being a European company guarantee better Spanish?

Not by itself. It depends on the data the model was trained on, and a European company does not
have to be better at European languages. It may often be the case: most of its employees are
probably in Europe, so the first review of the data may have started with the languages they know,
and the way data is collected may depend on the policies of each country. But correlation is not
causation. That is why it is worth testing it empirically, by giving the same cases to every
model under the same conditions, instead of assuming that a European model will be better.

## AI tools disclosure

The assignment allows coding agents for writing `evaluar.py` and for formatting tables, and
asks to declare their use. It also requires the phenomenon, the test cases, the criteria, the
grading, the source verification and the analysis to be the author's own work. The use of Claude in this
project goes beyond the two uses the assignment names and covers those parts too.

**Statement of the author**, translated from Spanish:

> I used Claude inside Claude Code, with web search and page reading, in almost all the phases:
> thinking up the idea, drafting the 18 cases and the texts, proposing the criteria and the rules,
> filling in the grading sheets, writing code and looking for the data on ALIA, Latxa, #Somos600M,
> job offers and master's degrees. The final correction, the check of the 16 citations and the
> decisions were mine; the five models that appear in the results (Gemini, Qwen, Mistral and
> Llama) are the ones I tested, not working tools.

**What the files of the project add to that statement:**

- The 90 final grades are identical to the first grading made by Claude, and they reuse its comments, six
  of them shortened ([`data/grading/`](data/grading/)).
- Claude picked the 16 citations of Step 8, checked them first and drafted their verdicts and comments.
- Claude also wrote the two research reports of Step 7, and the judge model is a Claude model.

**What Claude did, part by part:**

- **Phenomenon.** Claude suggested it in a brainstorming session and the author chose it.
- **Test cases.** Claude drafted the 18 cases, following a brief that it had also written, and proposed
  their criteria and the general rules. AI agents reviewed the cases for ambiguities. Claude then
  proposed five more grading decisions; the author accepted four, changed the one on invented sources
  and added one on priority.
- **Experiment.** Claude wrote the system prompt (`config/prompts/system.txt`) and the two judge prompts,
  and chose the five models, the judge, the parameters and the rule that gives each model its kind. The
  author reviewed and approved them without rewriting them. The judge prompts call the criteria and the
  expected answer the author's; they were proposed by Claude. The text is kept as it was sent.
- **Grading.** Claude prepared the grading sheets, proposed the 90 grades and filled the sheets in.
- **Answers of the author in this document.** They are the prediction and the reasons in Step 1, the
  role of the linguist in Step 2, case 5 in Step 4, the analysis in Step 5, the tool in Step 7, the
  answers of Steps 9 and 10, and Part 3. The author handed them in in Spanish. Claude asked the
  questions, supplied the facts, listed five failures to choose from, was used to draft texts and
  translated the answers.
- **Corrections to those answers.** While translating, Claude corrected the statements that did not match
  the sources or the data. The largest change is in the comparison with the leaderboards: the original
  answer said that the positions hardly matched, and Artificial Analysis keeps the same order.
- **Facts.** AI agents collected and checked the data pages on [leaderboards](docs/research/leaderboards.md),
  [strategies](docs/research/strategies.md) and [job offers and study plans](docs/research/jobs-and-plans.md).
  `docs/research/claims-index.md` was extracted from the two reports with a script.
- **Code and the rest of the text.** `evaluar.py`, the `rumor_to_fact` package, the tests, the CI workflow,
  the rest of this README, the dataset card, the documents under `docs/`, the banner, the licence notices
  and the other project files.
- **Tests of the tooling.** The demo fixtures in `examples/demo/`, the live smoke run and the
  [live run on realistic prompts](docs/evidence/realistic-live-run.md), whose eight cases and 24 labelled
  answers were also written by an AI agent. None of them is part of the dataset.

Two parts are produced by a language model because the assignment asks for it: the deep research reports
of Step 7, generated by Claude run as a deep-research agent, and the judge grades in `correccion_juez`.

## Reproducibility

Everything needed to repeat the evaluation is in the repository: the
cases, the config with the model ids and the shared parameters, the prompts, the locked
dependencies (`uv.lock`) and the raw responses of every run except the
[live run on realistic prompts](docs/evidence/realistic-live-run.md). The exact commands, what the
cache does, and how calls and cost are accounted for are in
[`docs/reproducibility.md`](docs/reproducibility.md).

Two limits are worth knowing. Model providers can change or retire a model behind the same
id, and a temperature of 0 with a fixed seed reduces variation but does not guarantee
identical answers. The raw logs under `data/raw/` are therefore the record of what each model
answered at the time of the run.

## Repository layout

```text
rumor-to-fact/
├── README.md            the project document (this file)
├── casos.csv            the test cases
├── resultados.csv       the model answers with the author and the judge grades
├── ficha-dataset.md     the dataset card for Hugging Face
├── evaluar.py           the script that sends the cases to the models
├── config/              evaluation.toml (models, parameters, judge, case groups) and the prompts
├── src/rumor_to_fact/   the package behind evaluar.py and the rtf command
├── tests/               the test suite, which never touches the network
├── examples/demo/       AI-written demo fixtures and their smoke-run output, not the dataset
├── data/raw/            raw API responses of the runs on the cases and of the smoke run (JSONL)
├── data/runs/           one manifest per run (JSON)
├── data/grading/        the first grading made by Claude, the origin of the author grades
├── data/judge/          the judge grades with each version of the prompt
├── docs/                architecture, reproducibility, rubric traceability, evidence, research
└── .github/             CI workflow, Dependabot, issue and pull request templates
```

The first five entries are the deliverables that the assignment names; their file names stay
in Spanish for that reason. The design of the package is explained in
[`docs/architecture.md`](docs/architecture.md).

## Evidence

| What | Where |
|---|---|
| Raw API responses, one JSON line per call | [`data/raw/`](data/raw/) (the run of 22 December, the judge runs of 23 December and the smoke run of 21 December on the demo fixtures) |
| Run manifests, one JSON file per run | [`data/runs/`](data/runs/) (the run of 22 December, the judge runs of 23 December and the smoke run of 21 December on the demo fixtures) |
| Answers and both gradings | [`resultados.csv`](resultados.csv) |
| Index of every evidence file | [`docs/evidence/README.md`](docs/evidence/README.md) |
| Evidence summaries derived from the runs by `uv run rtf evidence`, one page per run | [`docs/evidence/runs.md`](docs/evidence/runs.md) |
| Live smoke run of the tooling on the demo fixtures (not a result of the project) | [`docs/evidence/live-smoke-run.md`](docs/evidence/live-smoke-run.md) |
| The two judge prompts compared with each other on the demo answers (not a result of the project) | [`docs/evidence/judge-ab-demo.md`](docs/evidence/judge-ab-demo.md) |
| Live run on realistic AI-written prompts, whose raw logs are not in the repository (not a result of the project) | [`docs/evidence/realistic-live-run.md`](docs/evidence/realistic-live-run.md) |
| Answers and judge grades of the smoke run | [`examples/demo/`](examples/demo/) |
| Test report and quality gates | [`docs/evidence/test-report.md`](docs/evidence/test-report.md), [`docs/evidence/quality-gates.md`](docs/evidence/quality-gates.md) |
| Deep research reports of Step 7 and the index of their cited passages | [`docs/research/`](docs/research/) |
| Where each requirement of the assignment is met, and its status | [`docs/rubric-traceability.md`](docs/rubric-traceability.md) |
| Quality gates on every push | [CI workflow](https://github.com/obezeq/rumor-to-fact/actions/workflows/ci.yml) |

## Licence and citation

- Code: [MIT](LICENSE).
- Data (`casos.csv` and the dataset prepared from it, and the `correccion` and
  `justificacion` columns of `resultados.csv`): [CC BY 4.0](LICENSE-DATA), as the assignment requires.
  The same notice says what applies to the model outputs and to the research reports.

To cite the project, use the metadata in [`CITATION.cff`](CITATION.cff); GitHub shows it
under "Cite this repository". Changes are listed in [`CHANGELOG.md`](CHANGELOG.md), and
[`CONTRIBUTING.md`](CONTRIBUTING.md) and [`SECURITY.md`](SECURITY.md) explain how to
contribute and how secrets are handled.
