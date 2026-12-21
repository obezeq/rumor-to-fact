# Report A: Collaboration projects between linguists and computer scientists in NLP

> **Research question:** What collaboration projects between linguists and computer scientists exist today in natural language processing? Include concrete examples, both international and Spanish.
> (Assignment wording, Step 7a: "¿Qué proyectos de colaboración entre lingüistas e informáticos en el campo del procesamiento del lenguaje natural existen actualmente? Incluye ejemplos concretos, tanto internacionales como españoles.")
>
> **Tool:** Claude, run as a deep-research agent inside Claude Code.
>
> **Date:** 21 December 2026.
>
> **Verification status:** The citations in this report have NOT been verified by the author yet.

## 1. Short answer

Collaboration between linguists and computer scientists in NLP currently takes four forms: shared annotation frameworks, participatory projects for low-resource languages, scientific societies and infrastructures, and publicly funded national programmes. One caveat: most official pages describe institutions and outputs, not job titles. Where the division of labour is an inference and not a statement in the source, the report says so.

## 2. International projects

### 2.1 The institutional frame

The Association for Computational Linguistics (ACL) describes itself as the international scientific and professional society for people working on computational problems involving human language. It was founded in 1962 as the Association for Machine Translation and Computational Linguistics and took its current name in 1968 [1]. Two of its special interest groups are explicitly linguistic: SIGMORPHON, for computational morphology and phonology, which organises a yearly workshop and shared tasks [2]; and SIGTYP, whose stated purpose is to promote the study of linguistic typology in the ACL community [3].

### 2.2 Shared annotation frameworks

**Universal Dependencies (UD).** UD is a framework for consistent grammatical annotation across languages. Its home page describes it as "an open community effort with over 600 contributors producing over 200 treebanks in over 150 languages", and lists release 2.19 with the date 15 November 2026 [4]. The reference article by de Marneffe, Manning, Nivre and Zeman (June 2021) presents "the linguistic theory of the UD framework" and reports treebanks for more than 100 languages at that time [5]. A Spanish example is the UD Spanish AnCora treebank: 17,662 sentences and 547,558 tokens, originally annotated in the AnCora project at the University of Barcelona, with lemmas, part-of-speech tags and features annotated manually and then converted automatically to UD [6].

**UniMorph.** The Universal Morphology project is "a collaborative effort to improve how NLP handles complex morphology"; its site lists 169 annotated languages and the SIGMORPHON shared tasks from 2016 to 2022 [7]. The UniMorph 4.0 paper (LREC, June 2022) states: "Collaborative efforts by numerous linguists have added 66 new languages, including 24 endangered languages." [8]

**Uniform Meaning Representation (UMR).** UMR is a collaborative research programme between the University of Colorado Boulder, Brandeis University and the University of New Mexico. Its goal is a meaning representation for annotating the semantic content of a text in any language, particularly morphologically complex, low-resource languages [9].

**DELPH-IN.** The DELPH-IN Consortium is "a collaboration among computational linguists from research sites world-wide", running since 2005. Its declared goal is to combine linguistic and statistical processing methods, with Head-Driven Phrase Structure Grammar and Minimal Recursion Semantics as shared formalisms [10].

### 2.3 Participatory projects for low-resource languages

**Masakhane** defines itself as "a grassroots NLP community for Africa, by Africans", with more than 1,000 participants from 30 African countries "with diverse educations and occupations" [11]. Its 2020 paper proposes participatory research to involve all the agents needed in machine translation development, reports benchmarks for over 30 languages with human evaluation for a third of them, and stresses that participants without formal training made a scientific contribution [12].

**AmericasNLP** runs shared tasks on Indigenous languages of the Americas. The 2025 edition (Albuquerque, May 2025) had three tasks: machine translation, morphological adaptation for generating educational examples, and translation metrics. It covered 14 Indigenous languages, with 11 teams and 26 submitted systems [13].

**No Language Left Behind (NLLB).** The NLLB paper (July 2022) describes a translation model for 200 languages. The team began with exploratory interviews with native speakers and evaluated over 40,000 translation directions with a human-translated benchmark, FLORES-200 [14].

### 2.4 Linguistic questions that shape model design

The **BabyLM Challenge** asks participants to train language models on a "developmentally plausible corpus" of 100 million or 10 million words. It ran as a shared task from 2023 to 2025 and returns for its fourth year at EMNLP 2026. It addresses researchers interested in pretraining or in cognitive modelling, with data limits inspired by human development [15].

### 2.5 European infrastructure

**CLARIN**, founded in 2012 as a European Research Infrastructure Consortium, gives access to language data and tools through centres that include universities, research centres, libraries and public archives [16]. Spain appears in its list of national consortia as CLARIAH-ES, with the Basque Center for Language Technology (HiTZ) named next to it [17].

## 3. Spanish projects

### 3.1 The funding frame

The PERTE "Nueva economía de la lengua" was approved by the Council of Ministers on 1 March 2022, with 1,100 million euros of public investment, of which more than 330 million are assigned to artificial intelligence [18].

### 3.2 ALIA

ALIA is presented as a public AI infrastructure for Spanish and the co-official languages, coordinated by the Barcelona Supercomputing Center (BSC-CNS) and 100% publicly funded. It traces its origin to the 2019 Plan de Tecnologías del Lenguaje, and the site says that AINA and ILENIA laid its foundations [19]. The ALIA-40b model card describes a model of about 40.4 billion parameters, pre-trained from scratch on 9.37 trillion tokens in 35 European languages and code [20]. The linguistic work is most visible in evaluation: the card states that only tasks that are human generated, human translated or with a strong human in the loop are used, for example "machine translation followed by professional revision" [20].

### 3.3 The ILENIA network

ILENIA coordinates four centres: BSC-CNS (project AINA), CENID (project VIVES), HiTZ (project NEL-GAITU) and the Universidade de Santiago de Compostela (project NÓS) [21]. It was planned for 36 months under BSC coordination [22], and its site announces that it has ended with more than 150 published resources and 14 prototypes [21].

- **AINA.** Its Hugging Face organisation showed 51 team members, 71 models and 71 datasets on the access date [23]. The ALIA-40b card acknowledges funding from the Government of Catalonia through the Aina project [20].
- **NÓS.** The team page states that the project is carried out by staff "from Instituto da Lingua Galega (ILG) and Centro Singular de Investigación en Tecnoloxías Intelixentes (CiTIUS)" [24]. By their names, one is a language institute and the other a technology centre (an inference from the names, not a sentence on the page). Its resources are offered free of charge, and both institutes have recruited volunteers for a perception study of synthesised Galician speech [25].
- **HiTZ and Latxa.** Latxa is a family of Basque language models of 7 to 70 billion parameters, built by continuing the pre-training of Llama 2 on a Basque corpus of 4.3 million documents and 4.2 billion tokens [26]. The model card credits the HiTZ Research Center and the IXA research group of the University of the Basque Country, with partial support from the Basque Government (IKER-GAITU project) [27]. Its evaluation suite uses language-specific material: 5,169 questions from official language proficiency exams, 352 reading comprehension questions, 1,715 trivia questions and 16,774 questions from public examinations [26].

### 3.4 LEIA (Real Academia Española)

LEIA (Lengua Española e Inteligencia Artificial) was presented in November 2019 at the XVI Congress of ASALE. It started with Telefónica; Google, Amazon, Microsoft, Twitter and Facebook signed a declaration of intent to use the RAE's materials (dictionaries, grammar, orthography) in their products, and the RAE announced a certificate of good use of Spanish [28]. In April 2022 the Spanish Government and the RAE signed an agreement to boost the project, described as conceived and led by the RAE with the main aim "que las máquinas hablen un correcto español" [29]. A later ministry note carries in its title a grant of 5 million euros to the RAE for LEIA [30].

### 3.5 SomosNLP and #Somos600M

SomosNLP is an international community of Spanish speakers interested in NLP; its home page gives a figure of 2,000 members and says #Somos600M was launched in 2024 [31]. It aims at an open instruction corpus covering the varieties of Spanish and the co-official languages, and an open leaderboard for generative models. The teams of the 2024 hackathon created 18 instruction corpora, and the page credits donations from five research groups for the first version of the leaderboard [32].

### 3.6 SEPLN, IberLEF and IberBench

The Sociedad Española para el Procesamiento del Lenguaje Natural (SEPLN) is a non-profit association created in 1983 that holds an annual congress as a meeting point for research groups [33]. IberLEF, organised since 2019 as part of that congress, is a shared evaluation campaign for Spanish, Portuguese, Catalan, Basque and Galician in which the research community proposes the tasks [34]. IberBench (April 2025) integrates 101 datasets from evaluation campaigns and recent benchmarks in 22 task categories, evaluates 23 language models of 100 million to 14 billion parameters, and accepts community submissions moderated by a committee of experts [35].

## 4. Patterns across the examples

| Pattern | Language side | Computing side | Examples |
|---|---|---|---|
| Annotation frameworks | Theory, guidelines, manual annotation | Formats, converters, releases | UD [4][6], UniMorph [8], UMR [9] |
| Participatory data creation | Speakers and translators create and judge data | Models and benchmarks | Masakhane [12], AmericasNLP [13], NLLB [14] |
| Evaluation design | Exams, human translation and revision | Benchmark suites and leaderboards | Latxa [26], ALIA-40b [20], IberBench [35] |
| Institutional pairing | A language institute or academy | A technology centre or companies | NÓS [24], LEIA [28] |

## 5. Limitations

- **Pages that could not be opened**, and are therefore not cited: the HiTZ site (HTTP 403 on hitz.eus, expired certificate on hitz.ehu.es), the RAE's own LEIA pages (HTTP 403), the bsc.es pages on AINA and on its language technologies unit ("Access Denied" page), projecteaina.cat and clariah.es (certificate errors), the AmericasNLP site at UNAM (host unreachable) and the Nature version of the NLLB article (redirect to a login page; the arXiv record is cited instead).
- **Partial reads.** For the ministry note on the LEIA grant only the title was readable. arXiv and ACL Anthology items were read as abstract pages, not full papers.
- **Claims left out.** Search snippets gave a budget for AINA and described HiTZ staff as a mix of computer scientists, linguists and engineers. Neither was confirmed on an opened page, so neither appears above.
- **Roles are often implicit.** Few sources state who is a linguist and who is a computer scientist. The table in section 4 is a synthesis by this tool, not a set of statements from the sources.
- **Unreconciled figure.** The ALIA-40b card gives 9.37 trillion tokens in its model description; a different token count appears in its training-data section, and the two were not reconciled here.
- **Dated figures and coverage.** Counts are those displayed on 21 December 2026. The selection is not exhaustive; VIVES is mentioned only through the ILENIA site.

## References

All pages were accessed on 21 December 2026.

1. What is the ACL and what is Computational Linguistics? Association for Computational Linguistics (ACL Member Portal). https://www.aclweb.org/portal/what-is-cl (accessed 21 December 2026).
2. SIGMORPHON - Special Interest Group on Computational Morphology and Phonology. ACL SIGMORPHON. https://sigmorphon.github.io/ (accessed 21 December 2026).
3. SIGTYP - ACL Special Interest Group on Typology. ACL SIGTYP. https://sigtyp.github.io/ (accessed 21 December 2026).
4. Universal Dependencies (project home page). Universal Dependencies contributors. https://universaldependencies.org/ (accessed 21 December 2026).
5. de Marneffe, Manning, Nivre and Zeman, "Universal Dependencies", Computational Linguistics 47(2), June 2021, pp. 255–308. MIT Press, via the ACL Anthology. https://aclanthology.org/2021.cl-2.11/ (accessed 21 December 2026).
6. UD Spanish AnCora (treebank documentation page). Universal Dependencies contributors. https://universaldependencies.org/treebanks/es_ancora/index.html (accessed 21 December 2026).
7. UniMorph: Schema and datasets for universal morphological annotation. UniMorph project. https://unimorph.github.io/ (accessed 21 December 2026).
8. "UniMorph 4.0: Universal Morphology", Proceedings of LREC 2022, pp. 840–855. ACL Anthology. https://aclanthology.org/2022.lrec-1.89/ (accessed 21 December 2026).
9. Uniform Meaning Representation (project page). UMR project (University of Colorado Boulder, Brandeis University, University of New Mexico). https://umr4nlp.github.io/web/ (accessed 21 December 2026).
10. DELPH-IN Overview. DELPH-IN Consortium. https://delph-in.github.io/docs/home/Home/ (accessed 21 December 2026).
11. Masakhane: A grassroots NLP community for Africa, by Africans. Masakhane. https://www.masakhane.io/ (accessed 21 December 2026).
12. Nekoto et al., "Participatory Research for Low-resourced Machine Translation: A Case Study in African Languages" (arXiv:2010.02353). arXiv. https://arxiv.org/abs/2010.02353 (accessed 21 December 2026).
13. "Findings of the AmericasNLP 2025 Shared Tasks on Machine Translation, Creation of Educational Material, and Translation Metrics for Indigenous Languages of the Americas". ACL Anthology. https://aclanthology.org/2025.americasnlp-1.16 (accessed 21 December 2026).
14. NLLB Team et al., "No Language Left Behind: Scaling Human-Centered Machine Translation" (arXiv:2207.04672). arXiv. https://arxiv.org/abs/2207.04672 (accessed 21 December 2026).
15. BabyLM 4 at EMNLP 2026 (BabyLM Challenge home page). BabyLM Challenge organisers. https://babylm.github.io/ (accessed 21 December 2026).
16. CLARIN in a Nutshell. CLARIN ERIC. https://www.clarin.eu/content/clarin-nutshell (accessed 21 December 2026).
17. National Consortia. CLARIN ERIC. https://www.clarin.eu/content/participating-consortia (accessed 21 December 2026).
18. PERTE Nueva economía de la lengua. Gobierno de España, Plan de Recuperación, Transformación y Resiliencia. https://planderecuperacion.gob.es/como-acceder-a-los-fondos/pertes/perte-nueva-economia-de-la-lengua (accessed 21 December 2026).
19. ALIA (official project site, Spanish version). Gobierno de España. https://alia.gob.es/ (accessed 21 December 2026).
20. BSC-LT/ALIA-40b (model card). Barcelona Supercomputing Center, on Hugging Face. https://huggingface.co/BSC-LT/ALIA-40b (accessed 21 December 2026).
21. Proyecto ILENIA (home page). Proyecto ILENIA. https://proyectoilenia.es/ (accessed 21 December 2026).
22. Sobre ILENIA. Proyecto ILENIA. https://proyectoilenia.es/sobre-ilenia/ (accessed 21 December 2026).
23. projecte-aina (organisation page). Projecte Aina, on Hugging Face. https://huggingface.co/projecte-aina (accessed 21 December 2026).
24. Proxecto Nós: Team. Universidade de Santiago de Compostela. https://nos.gal/en/proxecto-nos/team (accessed 21 December 2026).
25. Proxecto Nós (English project page). Universidade de Santiago de Compostela. https://nos.gal/en/proxecto-nos (accessed 21 December 2026).
26. Etxaniz et al., "Latxa: An Open Language Model and Evaluation Suite for Basque" (arXiv:2403.20266). arXiv. https://arxiv.org/abs/2403.20266 (accessed 21 December 2026).
27. HiTZ/latxa-7b-v1.2 (model card). HiTZ, on Hugging Face. https://huggingface.co/HiTZ/latxa-7b-v1.2 (accessed 21 December 2026).
28. "La RAE presenta el proyecto Lengua Española e Inteligencia Artificial (LEIA) en el XVI Congreso de la ASALE" (press release, 8 November 2019). Telefónica. https://www.telefonica.com/es/sala-comunicacion/prensa/la-rae-presenta-el-proyecto-lengua-espanola-e-inteligencia-artificial-leia-en-el-xvi-congreso-de-la-asale/ (accessed 21 December 2026).
29. "El Gobierno y la Real Academia Española unen fuerzas para impulsar el proyecto LEIA y potenciar el español en el desarrollo de la inteligencia artificial" (press note, 7 April 2022). La Moncloa, Gobierno de España. https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/asuntos-economicos/paginas/2022/070422-rae_espanol.aspx (accessed 21 December 2026).
30. "El Gobierno concede una subvención de 5 millones de euros a la RAE para ejecutar el proyecto 'Lengua Española e Inteligencia Artificial' (LEIA)" (press note; only the title could be read, see Limitations). Ministerio para la Transformación Digital y de la Función Pública. https://digital.gob.es/comunicacion/notas-prensa/secretaria-digitalizacion-e-inteligencia-artificial/2022/07/subvencion-rae (accessed 21 December 2026).
31. SomosNLP - Democratizando el NLP en español (home page). SomosNLP. https://somosnlp.org/ (accessed 21 December 2026).
32. Proyecto #Somos600M. SomosNLP. https://somosnlp.org/somos600m (accessed 21 December 2026).
33. La Sociedad. Sociedad Española para el Procesamiento del Lenguaje Natural (SEPLN). http://www.sepln.org/sepln/la-sociedad (accessed 21 December 2026).
34. IberLEF 2025. IberLEF organisers (Google Sites). https://sites.google.com/view/iberlef-2025 (accessed 21 December 2026).
35. González et al., "IberBench: LLM Evaluation on Iberian Languages" (arXiv:2504.16921). arXiv. https://arxiv.org/abs/2504.16921 (accessed 21 December 2026).
