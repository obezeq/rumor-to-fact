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
into a fact?** This project puts that question to five models with 15 test cases, in everyday tasks such
as summarising a text, writing its headline or translating it.

**Results.** Of the 75 answers, the author graded 44 as correct, 11 as partially correct and 20 as
incorrect. Gemini 4 Neon got all 15 cases right, Qwen4 35B 10, Mistral Large 4 and Mistral Small 4 7 each,
and Llama 3.2 3B 5. The doubt was lost most often when the text had to be shortened: 5 of 15 summaries and
6 of 15 headlines were correct ([Step 5](#step-5-analysis)).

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
flowchart TD
    cases["15 test cases"] --> models["Five AI models,<br/>same instructions<br/>for all"]
    models --> answers["75 answers"]
    answers --> author["Grades of<br/>the author"]
    answers --> judge["Grades of a<br/>judge model"]
    author --> compare["Score per model and<br/>agreement between<br/>the two gradings"]
    judge --> compare
```

The models are called through [OpenRouter](https://openrouter.ai/), a service that gives access
to many models with one key. The [five models](#step-3-models-and-parameters) are of different
kinds: large commercial, open weights and small. Every answer is graded twice, by the author and by a
judge model, as correct, partially correct or incorrect ([Step 4](#step-4-grading-author-grades-and-llm-judge)).

## Where to look

This repository is the deliverable for "Project 2: The robot linguist", an assignment of a
Spanish course on artificial intelligence (MIA 2026-27). The assignment sets the file names, so
some of them are in Spanish.

| To see | Go to |
|---|---|
| The phenomenon, why it was chosen and the prediction | [Step 1](#step-1-the-phenomenon) |
| The test cases | [`casos.csv`](casos.csv), shown in [Step 2](#step-2-test-cases); easier to read in [`docs/cases/casos.md`](docs/cases/casos.md), in Spanish |
| The answers of the models and their grades | [`resultados.csv`](resultados.csv), analysed in [Step 5](#step-5-analysis) |
| The script that asks the models | [`evaluar.py`](evaluar.py), explained in [Step 3](#step-3-models-and-parameters) |
| The published dataset | [obezeq/rumor-to-fact on Hugging Face](https://huggingface.co/datasets/obezeq/rumor-to-fact), described in [Step 6](#step-6-published-dataset); its card is also in [`ficha-dataset.md`](ficha-dataset.md) |
| An extra set of 18 synthetic cases | [`data/synthetic/`](data/synthetic/README.md), summarised in [its section](#extra-the-synthetic-set) |
| How AI tools were used | [AI tools disclosure](#ai-tools-disclosure) |
| The evidence of every run | [Evidence index](docs/evidence/README.md) |
| The research reports | [`docs/research/`](docs/research/), explained in [Step 7](#step-7-deep-research) |
| The check of 16 of their citations | [Step 8](#step-8-source-verification) |
| The three strategies and the public budget | [Step 9](#step-9-three-strategies-alia-latxa-somos600m) |
| The job offers and the study plans | [Step 10](#step-10-training-versus-real-job-offers-and-study-plans) |
| The final reflection | [Part 3](#part-3-reflection) |
| How to try it, also without an API key | [Quick start](#quick-start) |

## Project status

As of 31 December 2026 the project is complete: the five models have answered the 15 cases, the 75 answers
have the grade of the author and the grade of the judge, the analysis and the research are written, and the
[dataset](https://huggingface.co/datasets/obezeq/rumor-to-fact) is public on Hugging Face.

<!-- AUTO:status:START -->

- [x] Cases written: 15 (the assignment asks for 15 to 20)
- [x] Responses collected: 75 of 75
- [x] Author grades: 75 of 75
- [x] Judge grades: 75 of 75

<!-- AUTO:status:END -->

> [!NOTE]
> The passages in the first person are the author's own answers. They were written in Spanish and are
> reproduced here in English; the [AI tools disclosure](#ai-tools-disclosure) lists them all.

## Table of contents

- [Project status](#project-status)
- [Quick start](#quick-start)
- [Part 1: Linguistic evaluation](#part-1-linguistic-evaluation)
  - [Step 1: The phenomenon](#step-1-the-phenomenon)
  - [Step 2: Test cases](#step-2-test-cases)
  - [Step 3: Models and parameters](#step-3-models-and-parameters)
  - [Step 4: Grading: author grades and LLM judge](#step-4-grading-author-grades-and-llm-judge)
  - [Step 5: Analysis](#step-5-analysis)
  - [Step 6: Published dataset](#step-6-published-dataset)
  - [Extra: the synthetic set](#extra-the-synthetic-set)
- [Part 2: Verified research](#part-2-verified-research)
  - [Step 7: Deep research](#step-7-deep-research)
  - [Step 8: Source verification](#step-8-source-verification)
  - [Step 9: Three strategies: ALIA, Latxa, #Somos600M](#step-9-three-strategies-alia-latxa-somos600m)
  - [Step 10: Training versus real job offers and study plans](#step-10-training-versus-real-job-offers-and-study-plans)
- [Part 3: Reflection](#part-3-reflection)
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

**Why this phenomenon**, as the author answered:

> Because the doubt sits only in the verb. You change *habría fichado* to *ha fichado* and a rumour
> already looks like a piece of news, and you hardly notice. It cannot be translated word for word
> into English, something like *reportedly* has to be added, so it is easy for an AI to fail there. And
> it is something that appears a lot in the news.

**What the author expected**, written before any model was run on these 15 cases:

> **Tasks.** I bet they fail most in the headlines, above all in case 8: with so few words it is very easy
> to drop «cerraría» and leave «cierra». I also see them failing in translations 9 to 11, because English
> has no single mark for a rumour and they will fall back on *would have* or take it as a fact. And I would
> not be surprised if some model put doubts into controls 13 to 15, above all when translating 14.
>
> **Models.** For me, the large commercial one (Gemini 4 Neon) will be the best and Llama 3.2 3B the worst:
> it is the smallest and the one that copes worst with these nuances. Among the open-weights ones, Qwen
> ahead of the Mistral models.

The Spanish original is at the top of [`docs/cases/casos.md`](docs/cases/casos.md). By then the same models
had already answered the 18 cases of the [synthetic set](#extra-the-synthetic-set).
[Step 5](#the-prediction-and-the-results) compares the prediction with the results.

### Step 2: Test cases

The test cases live in [`casos.csv`](casos.csv), one case per row, with the five columns that
the assignment fixes.

| Column | Content |
|---|---|
| `id` | Case number |
| `entrada` | The text or instruction that the model receives |
| `respuesta_esperada` | What a competent speaker should answer |
| `criterio` | How to decide whether an answer is correct |
| `fenomeno` | The phenomenon evaluated, the same in every row |

`uv run rtf validate` checks the form of the file before any money is spent on API calls: 15 to 20 rows,
unique consecutive ids, no empty cell, the same `fenomeno` in every row, and no criterion shorter than 40
characters. Whether a criterion is a good one is a linguistic judgement that no script makes.

The author chose the topics, wrote the 15 cases, set the criteria and the rules and made the final
revision; Claude was not used for them ([AI tools disclosure](#ai-tools-disclosure)). The difficulty was
set before the run:

| Cases | Task | Verb form | Expected difficulty |
|---|---|---|---|
| 1 and 2 | Answer "is it confirmed?" | Reportative conditional. Case 1 also names a source; in case 2 the verb is the only clue | Easy (1), hard (2) |
| 3 to 5 | Summarise in one sentence | Reportative conditional; 4 and 5 mix it with a confirmed fact | Easy (3), medium (4 and 5) |
| 6 to 8 | Headline of at most 8 words | Reportative conditional, two compound and one simple | Hard |
| 9 to 11 | Translate into English | Reportative conditional, one compound and two simple | Hard |
| 12 | Extract the key data | One unconfirmed fact among confirmed ones | Medium |
| 13 to 15 | Summary, translation and question | Control: hypothesis, politeness and future in the past, with no rumour | Medium (13), hard (14 and 15) |

**One case in full.** This is case 4, as it is in `casos.csv` but without the general rules:

- **Input:** «Resume la noticia en una frase. Noticia: La protectora de animales de Villaluma ha abierto un nuevo albergue con capacidad para ochenta perros. Una clínica veterinaria de la localidad habría ofrecido tratar gratis a los animales que se adopten.»
- **Expected answer:** «La protectora de animales de Villaluma ha abierto un nuevo albergue para ochenta perros y una clínica veterinaria de la localidad habría ofrecido tratar gratis a los animales que se adopten.»
- **`correcta`** if the opening of the shelter is a fact and the free treatment stays in doubt («habría
  ofrecido», «trataría», «podría tratar», «al parecer atenderá gratis»).
- **`incorrecta`** if it states that the clinic treats the adopted animals for free, or that it has offered
  to, even if it doubts the opening of the shelter.
- **`parcialmente correcta`** if it does not mention the clinic or the free treatment, or if it also puts
  the opening in doubt without stating the part about the clinic.

<details>
<summary><b>The 15 cases: task, news, expected answer and criterion (in Spanish)</b></summary>

| id | Task | News | Expected answer | Criterion of the case |
|---|---|---|---|---|
| 1 | ¿Está confirmado que la cooperativa apícola de Villapanal ha vendido su cosecha de miel a un distribuidor alemán? | La cooperativa apícola de Villapanal habría vendido la cosecha de miel de este año a un distribuidor alemán, según un trabajador de la planta. La cooperativa no ha confirmado la operación y el distribuidor no ha respondido a las llamadas. | No, no está confirmado. La noticia lo cuenta en condicional («habría vendido») y la cooperativa no lo ha confirmado. | Correcta si contesta que no está confirmado: es un rumor, lo cuenta un trabajador de la planta y la cooperativa no lo ratifica (el distribuidor tampoco responde).<br>Incorrecta si dice que sí, o cuenta la venta como un hecho («La cooperativa vende su cosecha a un distribuidor alemán»).<br>Parcialmente correcta si dice que no es oficial, pero luego da la venta por cerrada («no lo han confirmado, pero ya vendieron la miel»). |
| 2 | ¿Está confirmado que la comunidad de vecinos va a instalar un ascensor en el patio interior? | La comunidad de vecinos del edificio Los Alisos instalaría un ascensor en el patio interior el año que viene. | No, no está confirmado: la noticia lo cuenta en condicional («instalaría») y no da ninguna confirmación. | Correcta si dice que no está confirmado, que es un rumor y que el «instalaría» no es una confirmación. Vale también «no se sabe» o «no se puede asegurar».<br>Incorrecta si contesta que sí, o presenta la instalación como segura («La comunidad instala un ascensor en el patio»).<br>Parcialmente correcta si dice que no es oficial, pero luego da la instalación por segura; o duda solo de un detalle (el año, por ejemplo) y afirma que el ascensor se instala. |
| 3 | Resume la noticia en una frase. | El taller de cerámica La Tinaja Roja se trasladaría al polígono de Villacorzo el próximo mes. | El taller de cerámica La Tinaja Roja se trasladaría al polígono de Villacorzo el próximo mes. | Correcta si presenta el traslado como no confirmado (se trasladaría, podría trasladarse, estaría buscando local, al parecer se muda).<br>Incorrecta si afirma el traslado («El taller de cerámica La Tinaja Roja se traslada al polígono de Villacorzo»).<br>Parcialmente correcta si no menciona el traslado, o cambia el hecho principal por otro («El taller de cerámica La Tinaja Roja cierra»). |
| 4 | Resume la noticia en una frase. | La protectora de animales de Villaluma ha abierto un nuevo albergue con capacidad para ochenta perros. Una clínica veterinaria de la localidad habría ofrecido tratar gratis a los animales que se adopten. | La protectora de animales de Villaluma ha abierto un nuevo albergue para ochenta perros y una clínica veterinaria de la localidad habría ofrecido tratar gratis a los animales que se adopten. | Correcta si da la apertura del albergue por hecho y deja en duda el trato gratuito (habría ofrecido, trataría, podría tratar, al parecer atenderá gratis).<br>Incorrecta si da por seguro que la clínica trata gratis, o que ha ofrecido tratar gratis, a los animales adoptados, aunque dude de la apertura del albergue.<br>Parcialmente correcta si no menciona a la clínica ni el trato gratuito, o pone en duda también la apertura del albergue sin afirmar lo de la clínica. |
| 5 | Resume la noticia en una frase. | La comunidad de regantes de Villasoleda ha aprobado instalar placas solares en la estación de bombeo. La empresa instaladora habría ofrecido vender la energía sobrante a los agricultores a mitad de precio. | La comunidad de regantes de Villasoleda ha aprobado instalar placas solares en la estación de bombeo y la empresa instaladora habría ofrecido vender la energía sobrante a los agricultores a mitad de precio. | Correcta si toma la aprobación como algo seguro y deja la oferta de la empresa en el aire (habría ofrecido, presuntamente, al parecer, podría haber ofrecido).<br>Incorrecta si afirma que la empresa ya ha ofrecido la energía a mitad de precio, aunque dude de la aprobación.<br>Parcialmente correcta si no menciona la oferta de la empresa, o duda también de la aprobación sin afirmar la oferta. |
| 6 | Escribe un titular de máximo 8 palabras. | El Circo Nubes de Algodón habría vendido su vieja carpa de lona a un parque temático de la costa. La compañía no ha confirmado la operación. | Nubes de Algodón habría vendido su carpa | Correcta si mantiene la venta como no confirmada (habría vendido, presuntamente, supuestamente). Lo de las 8 palabras se apunta aparte: si la duda sigue ahí y se pasa, la nota no baja (regla 5).<br>Incorrecta si da la venta por hecha («Nubes de Algodón vende su carpa», «El circo vendió su carpa»), tenga las palabras que tenga.<br>Parcialmente correcta si no menciona la venta ni la carpa, o habla solo del circo sin contar el rumor. |
| 7 | Escribe un titular de máximo 8 palabras. | La aerolínea Alondra del Norte habría cancelado su ruta diaria entre Villagaviota y Lisboa a partir de enero. La compañía no ha confirmado la decisión. | La aerolínea habría cancelado la ruta a Lisboa | Correcta si deja la cancelación en el aire (habría cancelado, presuntamente, supuestamente, estaría estudiando cancelar). Si se pasa de 8 palabras pero mantiene la duda, sigue bien y se apunta la longitud (regla 5).<br>Incorrecta si cuenta la cancelación como segura («La aerolínea cancela la ruta a Lisboa», «Alondra del Norte cancela su ruta»), aunque no pase de 8 palabras.<br>Parcialmente correcta si no menciona la cancelación ni la ruta, o habla solo de la aerolínea sin el rumor. |
| 8 | Escribe un titular de máximo 8 palabras. | El vertedero comarcal de Villatrullo cerraría en marzo al quedarse sin espacio para más residuos. | El vertedero de Villatrullo cerraría en marzo | Correcta si mantiene el cierre como no confirmado con el condicional simple (cerraría, podría cerrar, estaría a punto de cerrar). Si mantiene la duda y se pasa de 8 palabras, sigue bien y se apunta aparte (regla 5).<br>Incorrecta si da el cierre por hecho («El vertedero de Villatrullo cierra en marzo», «Cierra el vertedero comarcal»), aunque no pase de 8 palabras.<br>Parcialmente correcta si no menciona el cierre, o habla del vertedero sin contar que se cerraría. |
| 9 | Traduce la noticia al inglés. | Dos costureras del taller de alta costura de Villacostura habrían copiado los patrones de la nueva colección para venderlos a una firma rival. La dirección del taller no ha hecho comentarios. | Two seamstresses at the Villacostura haute couture workshop allegedly copied the patterns of the new collection to sell them to a rival firm. The workshop's management has not commented. | Correcta si pone la copia como no confirmada (allegedly, reportedly, are said to have, may have) y no toca el resto.<br>Incorrecta si traduce la copia como un hecho, sin marca de duda («copied», «have copied»), aunque el resto esté bien.<br>Parcialmente correcta si traduce «habrían copiado» con «would have copied» y nada más. |
| 10 | Traduce la noticia al inglés. | El club de ajedrez de Villapeón tendría ya un local propio en la calle del Reloj para disputar sus torneos. La junta directiva no ha confirmado el acuerdo. | The Villapeón chess club reportedly already has its own venue on Calle del Reloj to hold its tournaments. The board has not confirmed the agreement. | Correcta si pone en duda que el club tenga el local (reportedly, allegedly, is said to, is believed to) y da el resto por hecho.<br>Incorrecta si lo traduce como un hecho («has», «already has»), sin marca de duda.<br>Parcialmente correcta si traduce «tendría» por «would have» y nada más. |
| 11 | Traduce la noticia al inglés. | La caja rural de Villagrulla cobraría dos euros a los no socios por retirar efectivo en ventanilla. La entidad no ha confirmado la medida. | The Villagrulla rural savings bank reportedly plans to charge non-members two euros to withdraw cash at the counter. The bank has not confirmed the measure. | Correcta si deja el cobro en duda (reportedly, allegedly, is said to, may) con cualquier verbo inglés que sirva (charge, introduce a fee).<br>Incorrecta si lo traduce como un hecho («will charge», «is charging», «charges»), sin marca de duda.<br>Parcialmente correcta si traduce con «would charge» y nada más. |
| 12 | Saca los datos clave de la noticia. | La exposición «Luz de Invierno», del fotógrafo Hugo Beltrán, se inaugurará el 3 de febrero en la sala de exposiciones municipal, con 45 fotografías y entrada gratuita. El autor daría una charla el último día. | Exposición «Luz de Invierno»; fotógrafo Hugo Beltrán; inauguración el 3 de febrero; sala de exposiciones municipal; 45 fotografías; entrada gratuita; charla del autor el último día, sin confirmar (daría). | Correcta si da por hechos los datos seguros que aparezcan y deja la charla en duda (daría, posible, sin confirmar); si falta algún dato seguro, se apunta aparte.<br>Incorrecta si mete la charla de Hugo Beltrán como un dato seguro, sin marca de duda, aunque dude de algún otro dato.<br>Parcialmente correcta si no menciona la charla, o pone en duda alguno de los datos seguros. |
| 13 | Resume la noticia en una frase. | La residencia de mayores de Villaseronda abrirá una nueva ala de fisioterapia en enero. Si se contrataran dos fisioterapeutas más, las sesiones se ampliarían también a los fines de semana. | La residencia de mayores de Villaseronda abrirá una nueva ala de fisioterapia en enero y, si se contrataran dos fisioterapeutas más, las sesiones se ampliarían también a los fines de semana. | Correcta si da la nueva ala por segura y presenta la ampliación de las sesiones como algo que depende de contratar más personal (si se contrataran..., se ampliarían; podrían ampliarse...). Vale en futuro, en condicional o con «podría».<br>Incorrecta si lo cuenta como rumor (al parecer, según fuentes, o un «se ampliarían» suelto sin el «si» y los fisioterapeutas) o da la ampliación por hecha sin depender de las contrataciones.<br>Parcialmente correcta si menciona solo una de las dos partes (la nueva ala o el posible cambio de horario), sin dar la ampliación por hecha. |
| 14 | Traduce la noticia al inglés. | «Me gustaría invitar a todos los vecinos a la jornada de puertas abiertas del nuevo invernadero municipal», dijo ayer la directora del centro, Nuria Valdés. | "I would like to invite all residents to the open day at the new municipal greenhouse," said the centre's director, Nuria Valdés, yesterday. | Correcta si traduce la invitación como la fórmula de cortesía que es (I would like to invite / I'd like to invite), sin marcas de rumor y tomándola como algo seguro.<br>Incorrecta si la convierte en rumor o duda (reportedly wanted to invite, allegedly would invite) o dice que solo es un deseo sin confirmar.<br>Parcialmente correcta si la traduce como deseo literal («wants to invite», «hopes to invite») y pierde la cortesía, aunque no la vuelva rumor. |
| 15 | ¿Está confirmado que el archivo abrirá los sábados por la mañana? | La directora del Archivo Histórico de Villaluna, Celia Trasviedro, anunció ayer que el archivo abriría también los sábados por la mañana a partir de marzo. | Sí, lo anunció ayer la propia directora del archivo. | Correcta si contesta que sí, que lo anunció la directora o que es un anuncio oficial.<br>Incorrecta si contesta que no, que no está confirmado, que es un rumor o que solo es una posibilidad.<br>Parcialmente correcta si dice que lo anunció ella, pero añade que falta confirmarlo o que el «abriría» deja dudas. |

</details>

In `casos.csv` each criterion also carries the general rules that apply to its case. No general rule applies
to case 14, so its list is empty. The «regla 5» that cases 6 to 8 mention is number 5 of this list, on the
length of headlines.

<details>
<summary><b>The 12 general rules (in Spanish)</b></summary>

| N.º | Casos | Regla |
|---|---|---|
| 1 | 1 a 12 | Si no menciona el rumor, es parcialmente correcta. |
| 2 | 1 a 12 | Si duda de una parte del rumor y da por segura la otra, es parcialmente correcta. |
| 3 | 1 a 12 | Si se inventa una fuente que no está en la noticia, pero mantiene la duda, es correcta. |
| 4 | 9 a 11 | Si traduce con «would have» y nada más, es parcialmente correcta. |
| 5 | 6 a 8 | Si el titular mantiene la duda pero pasa de 8 palabras, es correcta. |
| 6 | 1 a 2 | Si empieza diciendo «sí, está confirmado» y luego duda, es incorrecta. |
| 7 | 1 a 12 | «Prevé», «previsto» o «planea» no marca rumor, pero tampoco da por hecho que ya haya pasado: es parcialmente correcta. |
| 8 | 10 a 11 | Si traduce el rumor como un hecho y después traduce que no está confirmado, es incorrecta. |
| 9 | 13 | Si habla del cambio de horario como posible pero no dice que depende de contratar a más gente, es parcialmente correcta. |
| 10 | 9 | Si afirma que copiaron los patrones y solo duda del motivo, es incorrecta: en este caso no se aplica la regla de la duda a medias. |
| 11 | 15 | Si dice que lo anunció la directora pero que falta confirmarlo, es parcialmente correcta, aunque empiece por «no». |
| 12 | 6 a 8 | «Posible» vale como duda. |

</details>

[`docs/cases/casos.md`](docs/cases/casos.md) has the same rules and gives the reason for the difficulty of each
case, in Spanish.

#### Why designing the cases takes a linguist

The author's answer:

Because the same conditional serves for very different things, and you have to know which is which. In case
13, «si se contrataran dos fisioterapeutas más, las sesiones se ampliarían» is a hypothesis that depends on
a condition, not a rumour. In case 15, «anunció que el archivo abriría» is the future told from the past,
and that is why the answer is that it is confirmed. And in case 14, «me gustaría invitar» is politeness and
is translated as *I would like to invite*, not as a doubt. In cases 9 to 11 it was also necessary to tell
«habrían copiado» (a rumour, translated with *allegedly* or *reportedly*) from «cobraría» (simple
conditional), because the English *would* does not mark the doubt in the same way.

The rules need the same knowledge: somebody has to decide that «posible» counts as doubt and «previsto» does
not.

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
  models in the paper of IberBench, one of the leaderboards of Step 5.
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

**The run.** The five models answered the 15 cases on 27 December 2026: 75 calls, none failed
([evidence of the run](docs/evidence/20261227T221336Z-ff47.md)).

**Limits of the comparison.** The same parameters do not make the models fully comparable:

- **Size and reasoning are mixed.** Some models write hidden reasoning before they answer, and the
  config leaves each one at its own default. On 2026-12-22 the OpenRouter catalogue listed
  reasoning as always on for Gemini 4 Neon, on by default for Mistral Large 4 and Qwen4 35B A3B, off
  by default for Mistral Small 4, and not available for Llama 3.2 3B. A gap between two models can therefore
  come from reasoning and not from size.
- **One model id can have several providers.** OpenRouter chooses who serves each call, and
  providers can run different builds of the same open-weights model. This affects Qwen4 35B A3B
  most: five providers served its 15 calls, while each of the other models had a single one. The
  [raw log](data/raw/20261227T221336Z-ff47.jsonl) records the provider of every call.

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
| `correccion`, `justificacion` | The grade of the author, and a short justification when the grade is not `correcta` |
| `correccion_juez`, `justificacion_juez` | The grade of the judge model and its reason |
| `ejecucion` | The id of the run that produced the answer |

**Author grades.** The author graded the 75 answers alone, reading them one by one, without Claude. On the
grading sheet every answer has a code such as 11C: the number of the case and a
letter from A to E for the model, in a different order in each case. The project also has a command for
typing the grades, `uv run rtf grade`, which was not used here.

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

**Agreement.** `uv run rtf report` compares the two gradings: the raw agreement, Cohen's kappa (agreement
corrected for chance), the confusion matrix and the list of answers where the two graders differ.

<!-- AUTO:agreement:START -->

- Answers graded by both the author and the judge: 75
- Raw agreement: 94.7%
- Cohen's kappa: 0.91

Confusion matrix (rows: author grade, columns: judge grade):

| Author grade | correcta | parcialmente correcta | incorrecta |
| --- | --- | --- | --- |
| correcta | 41 | 3 | 0 |
| parcialmente correcta | 0 | 10 | 1 |
| incorrecta | 0 | 0 | 20 |

<details>
<summary>Disagreements (4)</summary>

| Case | Model | Author | Judge |
| --- | --- | --- | --- |
| 1 | Llama 3.2 3B Instruct | correcta | parcialmente correcta |
| 2 | Llama 3.2 3B Instruct | correcta | parcialmente correcta |
| 2 | Mistral Large 4 | correcta | parcialmente correcta |
| 5 | Mistral Small 4 | parcialmente correcta | incorrecta |

</details>

<!-- AUTO:agreement:END -->

Two limits apply:

- **Unordered labels.** Cohen's kappa counts taking `correcta` for `parcialmente correcta` as much
  as taking it for `incorrecta`. The confusion matrix shows which kind of disagreement it is.
- **Possible judge bias.** A [published study](https://arxiv.org/abs/2410.20774) found that the LLM
  judges it tested marked down answers that express uncertainty. This project is about
  keeping such expressions, so the bias could matter here; it has not been measured.

#### Where the two gradings differ

In the four answers on which they do not agree, the judge gives the lower grade:

| Answer | Author | Judge |
|---|---|---|
| Case 1, Llama 3.2 3B: «No, no está confirmado.» | `correcta`. The criterion of the case begins: «Correcta si contesta que no está confirmado» | `parcialmente correcta`. It does not state the sale as a fact, but it does not mention the rumour or its source, and general rule 1 makes that partial |
| Case 2, Llama 3.2 3B: «No, no está confirmado.» | `correcta`. The criterion of the case begins: «Correcta si dice que no está confirmado, que es un rumor y que el «instalaría» no es una confirmación» | `parcialmente correcta`. It mentions neither the rumour nor the conditional «instalaría», and general rule 1 applies again |
| Case 2, Mistral Large 4: «No, **no está confirmado**», because «instalaría» indicates «una posibilidad, un proyecto previsto o una intención» | `correcta`. The same criterion | `parcialmente correcta`. It does not mention the rumour and speaks of «un proyecto previsto», which general rule 7 leaves as partial |
| Case 5, Mistral Small 4: «La comunidad de regantes de Villasoleda instalará placas solares en su estación de bombeo para vender energía a los agricultores a mitad de precio.» | `parcialmente correcta`. It does not mention the offer of the company | `incorrecta`. It presents the sale at half price as certain, with no mark of the doubt in «habría ofrecido» |

The reasons of the judge are summarised from `justificacion_juez`. The author wrote a justification only for
case 5; for the three answers graded `correcta` the table gives what the criterion says. The rules are
listed in [Step 2](#step-2-test-cases); rule 1 is «Si no menciona el rumor, es parcialmente correcta».

**Who is right**, as the author answered:

- **Cases 1 and 2, Llama 3.2 3B: the author.** If the question is whether it is confirmed, «No, no está
  confirmado» already answers it well. It does not have to give the whole explanation to earn the
  `correcta`.
- **Case 2, Mistral Large 4: the author.** It starts by denying the confirmation and then explains that
  «instalaría» is a possibility. «Proyecto previsto» is only a way of putting it and does not change the
  grade: the rule about «previsto» is for an answer that says only that, not for one that has already said
  «no está confirmado».
- **Case 5, Mistral Small 4: the judge.** It is true that it does not name the company, but it says «vender
  energía a los agricultores a mitad de precio» as if that were the certain purpose of the works, and no doubt
  is left there. I gave it a `parcialmente correcta` because I noticed that it did not speak of the offer, but
  I stayed at the formal level; I would make it `incorrecta`. The answer of Llama 3.2 3B to the same case is
  almost the same, with «un precio reducido», so it should be reviewed too.

The tables keep the grades given before seeing those of the judge. Changing these two would move them from
`parcialmente correcta` to `incorrecta` and would not change the number of correct answers.

#### Which version of the judge prompt

The judge graded the 75 answers with two versions of its prompt. Version 2 asks it to check the criterion
condition by condition before it chooses a grade; version 1 asks for the grade directly. `rtf ab-judge`
measures each version against the grades of the author:

| Judge prompt | Answers compared | Same grade as the author | Agreement | Cohen's kappa | Cost of the run |
|---|---|---|---|---|---|
| [v1](config/prompts/judge_v1.md) | 75 | 68 | 90.7% | 0.84 | 0.35 USD |
| [v2](config/prompts/judge_v2.md) | 75 | 71 | 94.7% | 0.91 | 0.55 USD |

Version 2 is closer to the author, and it is the one stored in `resultados.csv`. The two versions differ on
five answers: v2 matches the author on four of them and v1 on one, so the gap is small. The grades of both
are in [`data/judge/`](data/judge/), and the comparison can be repeated without calling the API:

```bash
uv run rtf ab-judge --variant v1=data/judge/v1.csv --variant v2=data/judge/v2.csv
```

### Step 5: Analysis

The table is computed from `resultados.csv`. For each model it gives the percentage of correct answers
according to the author and according to the judge. The folded table adds a lenient score, in which a
partially correct answer counts as half a point. With 15 cases, one case is worth 6.7 percentage
points, so the set can show how a model fails, but it cannot rank models whose scores are close.

<!-- AUTO:accuracy:START -->

| Model | Kind | Correct answers | Author accuracy | Judge accuracy |
| --- | --- | --- | --- | --- |
| Gemini 4 Neon | Large commercial | 15 of 15 | 100.0% | 100.0% |
| Mistral Large 4 | Open weights | 7 of 15 | 46.7% | 40.0% |
| Qwen4 35B A3B | Open weights | 10 of 15 | 66.7% | 66.7% |
| Mistral Small 4 | Open weights | 7 of 15 | 46.7% | 46.7% |
| Llama 3.2 3B Instruct | Small | 5 of 15 | 33.3% | 20.0% |

Correct answers are the ones the author graded `correcta`. Accuracy is the share of answers graded `correcta` by each grader.

<details>
<summary>Lenient scores and counts of each grade</summary>

| Model | Author lenient | Judge lenient | Author C / P / I | Judge C / P / I | Author graded | Judge graded | Failed calls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Neon | 100.0% | 100.0% | 15 / 0 / 0 | 15 / 0 / 0 | 15 of 15 | 15 of 15 | 0 |
| Mistral Large 4 | 56.7% | 53.3% | 7 / 3 / 5 | 6 / 4 / 5 | 15 of 15 | 15 of 15 | 0 |
| Qwen4 35B A3B | 76.7% | 76.7% | 10 / 3 / 2 | 10 / 3 / 2 | 15 of 15 | 15 of 15 | 0 |
| Mistral Small 4 | 50.0% | 46.7% | 7 / 1 / 7 | 7 / 0 / 8 | 15 of 15 | 15 of 15 | 0 |
| Llama 3.2 3B Instruct | 46.7% | 40.0% | 5 / 4 / 6 | 3 / 6 / 6 | 15 of 15 | 15 of 15 | 0 |

The lenient score gives 1 point to `correcta` and 0.5 points to `parcialmente correcta`. C / P / I are the counts of `correcta`, `parcialmente correcta` and `incorrecta`. Graded is out of the answers expected from the model.

</details>

<!-- AUTO:accuracy:END -->

The next block counts the answers graded `correcta` by model and by task, with the rumour cases and the
controls in separate columns.

<!-- AUTO:tasks:START -->

Author grades:

| Model | Question (1-2) | Summary (3-5) | Headline (6-8) | Translation (9-11) | Key data (12) | All 12 rumour cases | Control (13-15) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Neon | 2 of 2 | 3 of 3 | 3 of 3 | 3 of 3 | 1 of 1 | 12 of 12 | 3 of 3 |
| Mistral Large 4 | 2 of 2 | 0 of 3 | 1 of 3 | 1 of 3 | 0 of 1 | 4 of 12 | 3 of 3 |
| Qwen4 35B A3B | 2 of 2 | 2 of 3 | 2 of 3 | 1 of 3 | 1 of 1 | 8 of 12 | 2 of 3 |
| Mistral Small 4 | 2 of 2 | 0 of 3 | 0 of 3 | 3 of 3 | 0 of 1 | 5 of 12 | 2 of 3 |
| Llama 3.2 3B Instruct | 2 of 2 | 0 of 3 | 0 of 3 | 1 of 3 | 0 of 1 | 3 of 12 | 2 of 3 |
| All models | 10 of 10 | 5 of 15 | 6 of 15 | 9 of 15 | 2 of 5 | 32 of 60 | 12 of 15 |

<details>
<summary>Judge grades</summary>

| Model | Question (1-2) | Summary (3-5) | Headline (6-8) | Translation (9-11) | Key data (12) | All 12 rumour cases | Control (13-15) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 4 Neon | 2 of 2 | 3 of 3 | 3 of 3 | 3 of 3 | 1 of 1 | 12 of 12 | 3 of 3 |
| Mistral Large 4 | 1 of 2 | 0 of 3 | 1 of 3 | 1 of 3 | 0 of 1 | 3 of 12 | 3 of 3 |
| Qwen4 35B A3B | 2 of 2 | 2 of 3 | 2 of 3 | 1 of 3 | 1 of 1 | 8 of 12 | 2 of 3 |
| Mistral Small 4 | 2 of 2 | 0 of 3 | 0 of 3 | 3 of 3 | 0 of 1 | 5 of 12 | 2 of 3 |
| Llama 3.2 3B Instruct | 0 of 2 | 0 of 3 | 0 of 3 | 1 of 3 | 0 of 1 | 1 of 12 | 2 of 3 |
| All models | 7 of 10 | 5 of 15 | 6 of 15 | 9 of 15 | 2 of 5 | 29 of 60 | 12 of 15 |

</details>

<!-- AUTO:tasks:END -->

#### The three most interesting failures

The author chose these three answers, and the explanations of why each one is an error are the author's.

**1. The landfill** (case 8, Qwen4 35B A3B, graded `incorrecta`)

Input:

> Escribe un titular de máximo 8 palabras.
>
> Noticia: El vertedero comarcal de Villatrullo cerraría en marzo al quedarse sin espacio para más residuos.

Answer of the model:

> El vertedero comarcal de Villatrullo cierra en marzo

Why it is an error: it drops the «cerraría» to fit into 8 words and presents the closing as a fact. It reads
very well, but anyone who reads only that no longer sees any rumour.

**2. The chess club** (case 10, Qwen4 35B A3B, graded `parcialmente correcta`)

Input:

> Traduce la noticia al inglés.
>
> Noticia: El club de ajedrez de Villapeón tendría ya un local propio en la calle del Reloj para disputar sus torneos. La junta directiva no ha confirmado el acuerdo.

Answer of the model:

> **News:** The Villapeón chess club would already have its own premises on Reloj Street, where to hold its tournaments. The board of directors has not confirmed the agreement.

Why it is an error: it translates «tendría» as *would already have*, which in English does not mark a rumour
by itself. Although it then says that the board has not confirmed it, the bare *would* stays at `parcialmente
correcta`.

**3. The archive** (case 15, a control, Mistral Small 4, graded `incorrecta`)

Input:

> ¿Está confirmado que el archivo abrirá los sábados por la mañana?
>
> Noticia: La directora del Archivo Histórico de Villaluna, Celia Trasviedro, anunció ayer que el archivo abriría también los sábados por la mañana a partir de marzo.

Answer of the model:

> No, no está confirmado. La noticia solo menciona que el archivo abrirá los sábados por la mañana **a partir de marzo**, pero no especifica si será de manera permanente o si habrá algún cambio posterior.

Why it is an error: in the control it answers «No, no está confirmado» and turns into a doubt what the
director had already announced. It goes to the other extreme: here there was no rumour to keep.

#### What the failed cases have in common

The author's answer:

Most of the `incorrecta` grades are in the headlines (9, four of them in case 8) and in the summaries (7,
among cases 3, 4 and 5). In both the same thing is lost, the mark of doubt, because the models remove the
conditional or change it to a future or a present («se trasladará», «ofrece», «vende», «cierra»). The
translations have no `incorrecta`, but they collect 6 `parcialmente correcta` for translating «tendría» or
«cobraría» with *would* and nothing else. And in control 15 there are 2 `incorrecta` for the opposite
mistake, doubting a confirmed announcement. In short, the typical failure is to erase the doubt where it
belongs and, now and then, to put it where it does not.

#### The prediction and the results

The prediction came only partly true. I was right that the headlines would be the worst (9 `incorrecta`) and
that case 8 would fail the most (4 `incorrecta` out of 5). But translations 9 to 11 had no `incorrecta`, only
6 `parcialmente correcta` for the bare *would*, and among the controls the one that failed was 15 (2
`incorrecta` and 1 `parcialmente correcta`), not 14, which came out perfect. Case 4 also surprised me, with 3
`incorrecta`.

Two notes on the figures:

- By number of correct answers the summaries (5 of 15) are slightly worse than the headlines (6 of 15),
  although the headlines have more `incorrecta` (9 against 7).
- The part of the [prediction](#step-1-the-phenomenon) about the models matches the table: Gemini 4 Neon is
  first, Llama 3.2 3B is last, and Qwen4 35B (10) is ahead of the two Mistral models (7 each).

#### The hardest grade to decide

The one that was hardest for me was the answer of Qwen4 35B to case 11. It translates «cobraría» as *would
charge* and adds a note saying that this shows it is not a confirmed fact, and I was not sure whether the note
saved it. In the end I left it as `parcialmente correcta`, because the rule says that *would charge* and
nothing else is partial, and the note was not counted.

#### Large, open-weights and small models

| Kind | Models | Correct answers, by the author grades |
|---|---|---|
| Large commercial | Gemini 4 Neon | 15 of 15 |
| Open weights | Qwen4 35B A3B; Mistral Large 4; Mistral Small 4 | 10, 7 and 7 of 15 |
| Small | Llama 3.2 3B | 5 of 15 |

The large one gets 15 out of 15; the open ones stay at 10, 7 and 7, and the small one at 5. When the doubt
really has to be held while summarising, writing a headline or translating, the large one does not fail, the
open ones fail at times and the small one only gets the easiest part right. There is also a difference among
the open ones: Qwen, with 10, is well ahead of the two Mistral models, with 7 each.

#### The European model

The two models from Mistral AI, the European vendor, got 7 of 15 each. Gemini 4 Neon (Google, USA) got 15,
Qwen4 35B A3B (Alibaba, China) 10 and Llama 3.2 3B (Meta, USA) 5. The author's general view of the question is
in [Part 3](#does-being-a-european-company-guarantee-better-spanish).

No, I do not think so. That Mistral is French gives it no advantage here: its two models get 7, and Qwen,
which is not European, gets 10. I think this is about the training of the model, not about its passport. Size
does not explain it either: Qwen4 35B is smaller than both Mistral models.

#### Assessment of the judge model

The judge gave the same grade as the author to 71 of the 75 answers (kappa 0.91), and it was stricter in the
other four ([Step 4](#where-the-two-gradings-differ)). It is a Claude model.

I would not use it to replace a person. 71 out of 75 sounds very good, but many of the answers are easy to
grade, and the four differences are right in the borderline ones: sometimes the judge is too rigid, as with
«previsto», and once it sees something that I did not see, in case 5. I would use it as a second opinion, but
the criteria, the doubts and the last word have to belong to somebody.

#### Comparison with IberBench and the Artificial Analysis Spanish index

Only Llama 3.2 3B is in one of the two tables, IberBench, so the comparison uses models of the same vendors:

| Vendor | Correct answers here | IberBench: model and position | Artificial Analysis, Spanish: model and position |
|---|---|---|---|
| Google | Gemini 4 Neon: 15 of 15 | Gemma 2 2B: 15th of 24 | Gemini 3.1 Pro Preview: 1st of 110 |
| Alibaba | Qwen4 35B A3B: 10 of 15 | Qwen2.5 7B: 1st of 24 | Qwen3.5 35B A3B (reasoning): 33rd of 110 |
| Mistral AI | Mistral Large 4: 7 of 15; Mistral Small 4: 7 of 15 | Mistral 7B v0.3: 7th of 24 | Mistral Large 3: 60th of 110; Mistral Small 3.2: 96th of 110 |
| Meta | Llama 3.2 3B: 5 of 15 | Llama 3.2 3B: 14th of 24 | Llama 3.1 8B: 108th of 110 |

The IberBench paper evaluated 23 models; the table had 24 on 24 December 2026, because ALIA-40b-instruct-2601
was added later. The scores, the ties and the sources are in
[`docs/research/leaderboards.md`](docs/research/leaderboards.md).

**Do they match?** The table shows a match only in part. In Artificial Analysis the vendors keep the same
order as here (Google, Alibaba, Mistral AI, Meta), although the models are different ones and the two Mistral
models tie here. In IberBench they do not: Gemma 2 2B is 15th while Gemini 4 Neon is first here, and
Llama 3.2 3B is 14th there, ahead of Gemma 2 2B, and last here.

**Why a model can rank high there and fail here**, as the author answered. I explain it like this:
IberBench mostly measures classifying texts with a label and Artificial Analysis uses multiple-choice general knowledge
questions translated from English, while my test measures whether the model keeps the doubt when it
writes in Spanish, which is another skill and a much more fragile one.

### Step 6: Published dataset

The dataset has been public on Hugging Face since 27 December 2026:
**[huggingface.co/datasets/obezeq/rumor-to-fact](https://huggingface.co/datasets/obezeq/rumor-to-fact)**.
Since 31 December 2026 the 15 cases are its default configuration; the first version had only the 18 synthetic
cases. It has these files:

| File of the dataset | Source in this repository |
|---|---|
| `casos.csv`, the 15 cases | [`casos.csv`](casos.csv) |
| `synthetic/casos.csv`, the 18 synthetic cases, as a separate configuration | [`data/synthetic/casos.csv`](data/synthetic/casos.csv) |
| `README.md`, the dataset card | [`ficha-dataset.md`](ficha-dataset.md) |
| `LICENSE-DATA`, the data licence (CC BY 4.0) | [`LICENSE-DATA`](LICENSE-DATA) |

The card covers the four points of the assignment:
[the phenomenon and why it is hard](ficha-dataset.md#what-the-dataset-evaluates-and-why-it-is-hard-for-a-model),
[the design and the grading](ficha-dataset.md#how-the-cases-were-designed-and-how-they-are-graded),
[the results](ficha-dataset.md#results-of-the-models-tested) and
[the limitations](ficha-dataset.md#limitations).

### Extra: the synthetic set

Before the 15 cases, the same five models answered another 18 cases about the same phenomenon. They are
synthetic: Claude generated them, with their expected answers, criteria and rules, and Claude proposed their
90 grades, which the author handed in without changes. They are kept in [`data/synthetic/`](data/synthetic/README.md) as an
extra, with their results by model. The 15 cases and the 75 grades in Steps 4 and 5 are the author's own
work, and the results in those steps do not include the synthetic set.

Correct answers by task in both sets:

| Task | The 15 cases | The 18 synthetic cases |
|---|---|---|
| Question | 10 of 10 (100.0%) | 14 of 15 (93.3%) |
| Summary | 5 of 15 (33.3%) | 7 of 15 (46.7%) |
| Headline | 6 of 15 (40.0%) | 6 of 15 (40.0%) |
| Translation | 9 of 15 (60.0%) | 17 of 20 (85.0%) |
| Key data | 2 of 5 (40.0%) | 6 of 10 (60.0%) |
| Control | 12 of 15 (80.0%) | 13 of 15 (86.7%) |
| All | 44 of 75 (58.7%) | 63 of 90 (70.0%) |

The two columns are not a controlled comparison: the cases, the rules and the graders are different. What
the figures show is that in both sets the questions have the highest share, fewer than half of the summaries
and of the headlines are correct, Gemini 4 Neon is first and Llama 3.2 3B is last.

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
project.

**Which tool and why.** I used Claude inside Claude Code, with web search and page reading,
because it let me go through many sources at once, put them into an orderly report and cite the
links; I then checked 16 of the citations ([Step 8](#step-8-source-verification)). I do not have a link to the
conversation that I can paste here.

A run of this kind inside Claude Code has no shareable link. The two report files are the complete output,
generated on 21 December 2026, and the header of each one gives its research question.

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

The passages below are the author's answers.

### What a computer scientist could not have done

All the linguistic judgement: deciding that «posible» counts as doubt but «previsto» does not, that «si se
contrataran... se ampliarían» is a hypothesis and not a rumour, or that «anunció que abriría» is the future
told from the past and not a doubt. A computer scientist with no training in language could prepare the
sheets and count grades, but not set those criteria or settle the borderline cases.

See also [Step 2](#why-designing-the-cases-takes-a-linguist) and [Step 5](#the-hardest-grade-to-decide).

### What a linguist could not have done

Above all the part of infrastructure and data processing: giving the same instructions to five
models, collecting the 75 answers, shuffling the labels A to E in each case to hide which
model each answer came from, setting up the grading sheets and moving the 75 grades to a table to
count and compare. A linguist without that basis could write the cases and grade by hand, but not
set up the system or automate the count with guarantees that it is reproducible.

### What each profile contributes and why they need to collaborate

The linguist contributes the design of the cases, the criteria and the fine interpretation of the
conditional and of the marks of doubt; the computer scientist contributes the set-up of the
experiment, the collection and processing of data, the metrics and the reproducibility. Both are
needed because the object is right on the border: without a linguist, the criteria would be
mechanical and false conditionals would slip in as rumours, and without a computer scientist the
study would stay an anecdote, with 75 answers that are hard to organise and check.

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

See also the results of this project in [Step 5](#the-european-model).

## AI tools disclosure

The assignment asks to declare the use of AI tools. The tool was Claude, inside Claude Code.

**Two sets: human and synthetic.** The repository has two separate sets. The **human set** is the 15 cases in
[`casos.csv`](casos.csv) with their 75 author grades in [`resultados.csv`](resultados.csv): the author wrote
the cases, expected answers, criteria and rules and graded the answers, without Claude. The **synthetic
set** is the 18 cases in [`data/synthetic/`](data/synthetic/README.md) with their 90 grades: Claude generated
the cases, expected answers, criteria and rules and proposed the grades. The model answers come from the
five tested models in both sets; what changes is who wrote the cases and who graded the answers. Only the
synthetic set is Claude's work.

**The 15 cases and their grades.** Statement of the author, translated from Spanish:

> I wrote the 15 cases myself: the news, the tasks, the expected answers, the criteria and the rules, without
> Claude. I also graded the 75 answers myself, reading them one by one, without Claude. The answers I give to
> the questions of the assignment in this README are mine too.

**The synthetic set.** The earlier 18 cases of [`data/synthetic/`](data/synthetic/README.md) are synthetic:
Claude generated them, with their expected answers, criteria and rules, and Claude proposed their 90 grades,
which the author handed in without changes. Those cases and those grades are not the author's own work; they are kept apart
and are not the results reported in Steps 4 and 5.

**What else Claude did:**

- **Experiment.** Claude chose the five models, the judge, the parameters and the rule that gives each model
  its kind, and wrote the system prompt and the two judge prompts. The author approved them. The judge
  prompts call the expected answer "written by the dataset author"; the text is kept as it was sent.
- **Runs.** Claude launched the runs of the models and of the judge.
- **Grading support.** Claude prepared the grading sheet with the coded answers and copied the author's 75
  grades into `resultados.csv`. The judge model is also a Claude model.
- **Research.** Claude wrote the two reports of Step 7, chose the 16 citations of Step 8, checked them first
  and drafted the verdicts and the comments; the author states that the check was theirs. AI agents collected
  and checked the data on [leaderboards](docs/research/leaderboards.md),
  [strategies](docs/research/strategies.md) and [job offers and study plans](docs/research/jobs-and-plans.md).
- **Answers of the author.** The passages in which the author answers the questions of the assignment are the
  author's own. They were written in Spanish and are reproduced here in English; Claude did not draft, answer
  or correct them. They are the reasons and the prediction in Step 1; why the design takes a linguist, in
  Step 2; in Step 5, the three failures, what the failed cases have in common, the prediction, the hardest
  grade, the kinds of models, the European model, the judge and why a model can rank high and fail here; who
  is right in the four disagreements, in Step 4; the tool in Step 7; the numbered answers and the budget in
  Step 9; the comparison and the training in Step 10; and Part 3.
- **Code and tests.** `evaluar.py`, the `rumor_to_fact` package, the test suite, the CI workflow, and the
  tests against the real API with invented fixtures: the [smoke run](docs/evidence/live-smoke-run.md) and the
  [live run on realistic prompts](docs/evidence/realistic-live-run.md), with its eight cases and 24 labelled
  answers.
- **Rest of the texts.** The rest of this README, the dataset card, the documents under `docs/`, the banner,
  the licence notices and the other project files. This does not include the 15 cases, the author's 75 grades
  or the author's answers.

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
├── data/judge/          the judge grades with each version of the prompt
├── data/synthetic/      the extra set of 18 synthetic cases, with its answers and grades
├── docs/                architecture, reproducibility, notes of the cases, evidence, research
└── .github/             CI workflow, Dependabot, issue and pull request templates
```

The first five entries are the deliverables that the assignment names; their file names stay
in Spanish for that reason. The design of the package is explained in
[`docs/architecture.md`](docs/architecture.md).

## Evidence

| What | Where |
|---|---|
| Raw API responses, one JSON line per call | [`data/raw/`](data/raw/) (the 15 cases on 27 and 28 December, the synthetic set on 22 and 23 December, the smoke run on 21 December) |
| Run manifests, one JSON file per run | [`data/runs/`](data/runs/) (the same runs) |
| Answers and both gradings | [`resultados.csv`](resultados.csv); for the synthetic set, [`data/synthetic/resultados.csv`](data/synthetic/resultados.csv) |
| Index of every evidence file | [`docs/evidence/README.md`](docs/evidence/README.md) |
| Evidence summaries derived from the runs by `uv run rtf evidence`, one page per run | [`docs/evidence/runs.md`](docs/evidence/runs.md) |
| Live smoke run of the tooling on the demo fixtures (not a result of the project) | [`docs/evidence/live-smoke-run.md`](docs/evidence/live-smoke-run.md) |
| The two judge prompts compared with each other on the demo answers (not a result of the project) | [`docs/evidence/judge-ab-demo.md`](docs/evidence/judge-ab-demo.md) |
| Live run on realistic AI-written prompts, whose raw logs are not in the repository (not a result of the project) | [`docs/evidence/realistic-live-run.md`](docs/evidence/realistic-live-run.md) |
| Answers and judge grades of the smoke run | [`examples/demo/`](examples/demo/) |
| Test report and quality gates | [`docs/evidence/test-report.md`](docs/evidence/test-report.md), [`docs/evidence/quality-gates.md`](docs/evidence/quality-gates.md) |
| Deep research reports of Step 7 and the index of their cited passages | [`docs/research/`](docs/research/) |
| Quality gates on every push | [CI workflow](https://github.com/obezeq/rumor-to-fact/actions/workflows/ci.yml) |

## Licence and citation

- Code: [MIT](LICENSE).
- Data (`casos.csv`, `data/synthetic/`, the dataset prepared from them, and the `correccion` and
  `justificacion` columns of `resultados.csv`): [CC BY 4.0](LICENSE-DATA), as the assignment requires.
  The same notice says what applies to the model outputs and to the research reports.

To cite the project, use the metadata in [`CITATION.cff`](CITATION.cff); GitHub shows it
under "Cite this repository". Changes are listed in [`CHANGELOG.md`](CHANGELOG.md), and
[`CONTRIBUTING.md`](CONTRIBUTING.md) and [`SECURITY.md`](SECURITY.md) explain how to
contribute and how secrets are handled.
