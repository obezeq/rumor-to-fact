# Three strategies: ALIA, Latxa and #Somos600M

**AI agents collected the facts on this page on 24 December 2026, and a second AI agent checked them
against the linked sources.** This page holds data only. The assessment is in
[Step 9 of the README](../../README.md#step-9-three-strategies-alia-latxa-somos600m).

- **Numbers.** Written on the English scale: 1 trillion is a million million, which Spanish calls *un
  billón*, and 1 billion is a thousand million (*mil millones*).
- **Calculated figures.** A figure marked "calculated for this page" does not appear in the source as such.
  The agents worked it out from the numbers in the source.
- **IberBench.** Its scores were read on 24 December 2026. The mean of a language in its own tab and the
  column of that language in the general table are different figures.
- **Headlines and quotes.** Press headlines are kept in Spanish. The press is used only for the coverage of
  ALIA and for some of its costs.

| Strategy | Example | Section |
|---|---|---|
| Train a model from scratch | ALIA | [ALIA](#alia-a-model-trained-from-scratch) |
| Adapt an open model with data from one language | Latxa | [Latxa](#latxa-an-open-model-adapted-to-basque) |
| Create open data and evaluations as a community | #Somos600M | [#Somos600M](#somos600m-data-and-evaluations-made-by-a-community) |

## ALIA: a model trained from scratch

ALIA is developed by the Barcelona Supercomputing Center (BSC). ALIA-40b is the base model;
the instructed model has dated versions, such as 2512, 2601 and 2606.

### Who does what

| Fact | Source |
|---|---|
| **Language work.** The BSC sought 20 annotators, evaluators and translators of Spanish, Catalan, Galician and Basque (deadline 28 February 2025) to evaluate model answers, label content, review synthetic instructions and look for failures. At least two of the languages were required. The offer does not use the word "linguist" | [job offer](https://somma.es/job/multilingual-annotators-spanish-catalan-galician-or-basque-re2/) |
| **Language work.** An annotation team wrote the adversarial prompts of the safety test and validated the instructions of the judge model. The test was run in Spanish, Catalan, English, Basque and Galician | [ALIA-40b-instruct-2606 card](https://huggingface.co/BSC-LT/ALIA-40b-instruct-2606) |
| **Language work.** The base model is evaluated only with tests made or translated by people, or automatic ones with human revision. The number of tests therefore differs between languages | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |
| **Technical work.** Texts are extracted, filtered and sampled by automated processes, with code written by the BSC data team or taken from open-source software. For web texts, the CURATE tool gives a quality score and those below 0.8 are discarded | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |

### Data

| Fact | Source |
|---|---|
| The base model was trained from scratch on 9.37 trillion tokens, from 35 European languages and code. Instructed version 2606 starts from a base extended to 9.83 trillion | [ALIA-40b-instruct-2606 card](https://huggingface.co/BSC-LT/ALIA-40b-instruct-2606) |
| Share by language: English 39.31%, Spanish 16.12%, Catalan 1.97%, Galician 0.31%, Basque 0.24%. The four languages of Spain add up to 18.64% (calculated for this page). The shares describe the mix of 2.68 trillion tokens, not the whole 9.37 trillion | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |
| Those shares are after an adjustment: Spanish, Catalan, Galician and Basque were counted twice, and code by half. 53.05% of the tokens come from Colossal OSCAR, a collection of web texts | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |
| How the total is reached (calculated for this page): 1.6 passes over 2.4 trillion tokens, plus 2 passes over 2.68 trillion, plus 0.16 trillion at the end and 0.006 trillion to extend the context. That is about 9.37 trillion tokens read, repetitions included | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |
| Version 2606 was instructed with 713,619 conversations: English 327,994 (46%), Spanish 135,512 (19%), Catalan 87,011 (12%), Basque 59,359 (8%), Galician 56,724 (8%) and Portuguese 47,019 (7%). Percentages calculated for this page | [ALIA-40b-instruct-2606 card](https://huggingface.co/BSC-LT/ALIA-40b-instruct-2606) |
| Many of those conversations are synthetic, generated with DeepSeek-V3-0324, a model from another organisation. There are also datasets made or annotated by people | [ALIA-40b-instruct-2606 card](https://huggingface.co/BSC-LT/ALIA-40b-instruct-2606) |

### Evaluation

| Fact | Source |
|---|---|
| **By its authors.** The base model is tested with SpanishBench, CatalanBench, BasqueBench and GalicianBench. Accuracy in inference (XNLI): Spanish 50.4, Catalan 50.7, Basque 45.9, English 57.0. In XStoryCloze: Spanish 79.5, Catalan 80.0, Basque 72.2, English 83.2 | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |
| **By its authors.** Version 2606 is tested with automatic tests, a judge model (gpt-oss-120b) and people. Following instructions (AdvancedIF): 69.22 from the judge and 86.0 from people, who saw only 20 instances. JSON format: 62.29 in the automatic test and 18.03 from the judge | [ALIA-40b-instruct-2606 card](https://huggingface.co/BSC-LT/ALIA-40b-instruct-2606) |
| **Independent.** In the general table of IberBench, ALIA-40b-instruct-2601 is 11th of 24, with a mean of 41.04. Catalan 55.21, Basque 48.34, Spanish 47.12, Galician 45.76, English 18.23. It is not version 2606. Read on 24 December 2026 | [IberBench](https://iberbench-leaderboard.hf.space/) |
| **Independent.** Its position in IberBench depends on the tab: 4th of 24 in "Spanish Mixed" (mean 51.31) and 20th of 24 in "Spain" (24.94). The "Spain" tab has only two tests, sentiment (24.94) and irony (38.04), and the mean shown is the same as the sentiment score | [IberBench](https://iberbench-leaderboard.hf.space/) |

### Licence and cost

| Fact | Source |
|---|---|
| The models have the Apache 2.0 licence, which allows commercial use, and the training scripts are public. The pre-training corpus is not released. The data used to instruct version 2606 are on Hugging Face | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |
| Trained on the public supercomputer MareNostrum 5, in Barcelona, with 256 or 512 nodes (1,024 or 2,048 GPUs). The Salamandra technical report estimated about 215 days of training, before it had finished | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b), [Salamandra report](https://arxiv.org/html/2502.08489v2) |
| The official site says that the funding is 100% public. A study by the open source observatory of the European Commission (29 June 2026) gives about 10 million euros for the development phase | [OSOR case study](https://interoperable-europe.ec.europa.eu/collection/open-source-observatory-osor/document/case-study-alia), [alia.gob.es](https://alia.gob.es) |
| The card names as funders the Spanish Ministry for Digital Transformation, with European NextGenerationEU funds, and the Government of Catalonia through the Aina project. It gives no amount in euros | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |
| According to Government answers to the Congress, 7.5 million euros went to the corpus: BSC 3, University of the Basque Country 2, Santiago 2 and Alicante 0.5. The BSC also received 4 million in 2023 and 8.4 million in 2024 | [Galiciapress, 23 March 2025](https://www.galiciapress.es/articulo/ultima-hora/2025-03-23/5227024-gobierno-destina-75-millones-ia-impulsada-sanchez-vaya-entrenando-catalan-gallego-euskera) |
| A different figure: a Ministry document quoted in the press puts ALIA at 2.2 million euros, against the 10.2 million announced. Headline: "El Gobierno ha invertido dos millones en una IA pública y plurilingüe que nació obsoleta" | [The Objective, 16 March 2025](https://theobjective.com/espana/politica/2025-03-16/gobierno-invertido-ia-obsoleta/) |

### Limits

| Fact | Source |
|---|---|
| The base model is neither instructed nor aligned, and may give inappropriate, misleading, biased or unsafe answers. The card recommends more training before using it in a real product | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |
| In the Spanish version of BBQ, a test of social bias, the base model "performs very poorly in ambiguous settings". The card also says that web data over-represent standard varieties, which harms minority languages | [ALIA-40b card](https://huggingface.co/BSC-LT/ALIA-40b) |
| The card of version 2606 does not guarantee good results in reasoning or mathematics, and asks not to use it in critical applications without extensive testing. In its safety tests, 4.5% of the attacks succeeded on average | [ALIA-40b-instruct-2606 card](https://huggingface.co/BSC-LT/ALIA-40b-instruct-2606) |

### Press coverage

| Fact | Source |
|---|---|
| "El ChatGPT más ambicioso de Europa entrenará en Barcelona y pensará en catalán". It calls ALIA the best public model available in Catalan and says that the co-official languages of the State are 20% of the data. It also reports that Catalan is only 1.97%. In the current model card, Catalan, Galician and Basque add up to 2.52%, and to 18.64% with Spanish (calculated for this page) | [Ara, 20 January 2025](https://es.ara.cat/sociedad/chatgpt-ambicioso-europa-entrenara-barcelona-pensara-catalan_1_5260823.html) |
| "El Gobierno ha gastado 10,2 millones de euros en Alia, la IA pública española. Es peor que modelos libres de 2023". It says that ALIA performs worse than LLaMA 2 34b and that about 40% of the tokens are in English | [Genbeta, 21 January 2025](https://www.genbeta.com/inteligencia-artificial/gobierno-ha-gastado-10-2-millones-euros-alia-ia-publica-espanola-peor-que-modelos-libres-2023) |
| "El Gobierno refuerza ALIA y pone a disposición del ecosistema español de IA el modelo '40B Instruido'". It repeats the Ministry statement: data adapted to Spain, with human translators and synthetic texts. It adds that the model is not like ChatGPT | [Forbes España, 17 December 2025](https://forbes.es/economia/847630/el-gobierno-refuerza-alia-y-pone-a-disposicion-del-ecosistema-espanol-de-ia-el-modelo-40b-instruido/) |
| "El arranque de ALIA, el modelo de IA español, ha sido errático y decepcionante. Ahora sabemos por qué". A BSC manager explains that the model was released too early, without instruction or alignment, and that this "was not a technical decision" (translated) | [Xataka, 28 December 2025](https://www.xataka.com/robotica-e-ia/arranque-alia-modelo-ia-espanol-ha-sido-erratico-decepcionante-ahora-sabemos-que) |
| "El fracaso de ALIA, el buque insignia de Óscar López: 10,2 millones de inversión para conseguir 174 descargas al mes". The figure covers only version 2512 on Hugging Face, during one month | [El Español, 26 January 2026](https://www.elespanol.com/invertia/disruptores/politica-digital/espana/20260126/fracaso-alia-buque-insignia-oscar-lopez-millones-inversion-conseguir-descargas-mes/1003744100921_0.html) |

What the model card said at the time, to set against the press:

| Fact | Source |
|---|---|
| On launch day, 20 January 2025, the card warned that it was an intermediate checkpoint and that training was still going on. It gave 6.9 trillion tokens. The figure of 9.37 trillion appears from 31 March 2025, according to the file history | [card on launch day](https://huggingface.co/BSC-LT/ALIA-40b/blob/d7fb2432885781f3375153ee86330e91b785ef09/README.md) |
| Two figures do not match: the BSC manager told Xataka that the model was released with only 2.3 trillion tokens, while the card of that day said 6.9 trillion. No explanation was found | [Xataka, 28 December 2025](https://www.xataka.com/robotica-e-ia/arranque-alia-modelo-ia-espanol-ha-sido-erratico-decepcionante-ahora-sabemos-que) |

## Latxa: an open model adapted to Basque

Latxa is developed by HiTZ, a centre of the University of the Basque Country (UPV/EHU). The first
models adapt Llama 2, later ones Llama 3.1, and Latxa 3 adapts Qwen3.5.

### Who does what

| Fact | Source |
|---|---|
| **Profiles.** The Ixa group, co-author of Latxa and part of HiTZ, describes itself as multidisciplinary, with computer scientists, linguists and other disciplines. The document does not say which task of Latxa each profile did | [Ixa document (2024)](https://www.ixa.eus/sites/default/files/dokumentuak/14014/2024_SEPLN___CEDI___iker_gaitu-4.pdf) |
| **Language work.** HiTZ hired a professional translation service to correct the machine translation of XNLIeu, an evaluation dataset in Basque. Another 621 sentences were created with the help of native speakers. It is separate from the four Latxa datasets | [XNLIeu paper](https://aclanthology.org/2024.naacl-long.234.pdf) |
| **Language work.** Other HiTZ evaluation datasets are professional translations into Basque commissioned within the ILENIA project, such as XCOPA-eu, MGSM-eu, ARC-eu, PIQA-eu and WNLI-eu | [XCOPA-eu card](https://huggingface.co/datasets/HiTZ/XCOPA-eu) |
| **Technical work.** Collecting texts, removing duplicates, filtering with rules adapted to Basque, continuing the training of Llama 2 with the GPT-NeoX library and evaluating the models. The paper does not assign these tasks to specific profiles | [Latxa paper (2024)](https://arxiv.org/pdf/2403.20266) |

### Data

| Fact | Source |
|---|---|
| The corpus of the first Latxa has 4.3 million documents, 1.22 billion words and 4.17 billion tokens. The largest sources are CulturaX (1.84 billion tokens) and EusCrawl v1.1 (1.21 billion), made from news sites | [Latxa paper (2024)](https://arxiv.org/pdf/2403.20266) |
| 500,000 documents in English (0.9 billion tokens) were added so that the model did not forget what it had learnt. Basque is therefore 4.17 of 5.07 billion, about 82% of the added data (calculated for this page) | [Latxa paper (2024)](https://arxiv.org/pdf/2403.20266) |
| The base model, Llama 2, was trained on 2 trillion tokens, and 89.70% of its data is English. Basque is not in its table of languages with at least 0.005%. The Basque corpus equals 0.2% of those 2 trillion (calculated for this page) | [Llama 2 paper](https://arxiv.org/pdf/2307.09288) |
| Basque is the 52nd language in Common Crawl, with 0.035% of the content. English has 46% and Spanish 4.6% | [Latxa paper (2024)](https://arxiv.org/pdf/2403.20266) |
| The current corpus, Latxa Corpus v2, brings together press, official gazettes, records of the Basque Parliament and academic journals. Its table adds up to 5,654,329 training documents (calculated for this page). Some data were removed in February 2026 because of permissions | [Latxa Corpus v2 card](https://huggingface.co/datasets/HiTZ/latxa-corpus-v2) |

### Evaluation

| Fact | Source |
|---|---|
| **By its authors.** HiTZ created four multiple-choice tests from material written in Basque, not translated: 5,169 questions from official C1 exams (EGA), 352 of reading, 1,715 of trivia and 16,774 from public service exams | [Latxa paper (2024)](https://arxiv.org/pdf/2403.20266) |
| **By its authors.** Latxa 70B has a mean of 61.08, against 35.89 for Llama 2 70B and 42.13 for Yi 34B. It beats GPT-4 Turbo in the Basque language exam (60.65 against 56.70) but not in reading (50.57 against 75.85) | [Latxa paper (2024)](https://arxiv.org/pdf/2403.20266) |
| **By its authors, with votes of Basque speakers.** 12,890 preferences in 14 days for the Llama 3.1 versions. Global order: GPT-4o (1188), Claude 3.5 Sonnet (1153) and Latxa 70B (1141). Llama 3.1 8B was last (722). The paper counts 1,680 participants and the data card 1,285 | [Latxa instruct paper (2025)](https://arxiv.org/pdf/2506.07597) |
| **By its authors.** Latxa 3 (November 2026) starts from Qwen3.5-122B. Against that base model it goes from 71.6 to 84.0 in Basque proficiency and from 49.0 to 70.2 in Basque culture. General knowledge hardly changes | [Latxa 3 card](https://huggingface.co/HiTZ/Latxa-3-122B-A10B) |
| **Independent.** IberBench evaluated Latxa-Llama-3.1-8B-Instruct. It improves on its base model, Llama 3.1 8B, in Basque, but the paper says that it is worse in every other language. Only three models beat chance in Basque, and Latxa is one of them | [IberBench paper](https://arxiv.org/pdf/2504.16921) |
| **Independent.** Basque tab of the IberBench site, 24 December 2026: ALIA-40b-instruct-2601 is first (45), Latxa 8B second (38.07), Salamandra 7B third (37.83) and Llama 3.1 8B fourth (31.6). In the general table Latxa is 9th of 24 | [IberBench](https://iberbench-leaderboard.hf.space/) |
| **Independent.** Columns of the general table, Latxa 8B against Llama 3.1 8B: Basque 41.3 and 33.84, Spanish 43.34 and 51.34, Catalan 44.67 and 54.2, Galician 39.89 and 39.02. In Galician the site does not show the loss that the paper describes | [IberBench](https://iberbench-leaderboard.hf.space/) |
| **From La Leaderboard, of the #Somos600M project.** It evaluated latxa-7b-v1.2. In Basque it was first in reasoning and third in classification. Another paragraph of the same paper says second in reasoning, so the text contradicts itself | [La Leaderboard paper](https://arxiv.org/pdf/2507.00999) |

### Licence and cost

| Fact | Source |
|---|---|
| The Latxa models based on Llama 2 and Llama 3.1 inherit the Meta licence, which allows commercial and research use. In the Llama 3.1 8B version, the licence file adds a clause by HiTZ about the Latxa models | [Latxa Llama 3.1 8B card](https://huggingface.co/HiTZ/Latxa-Llama-3.1-8B-Instruct) |
| Conditions of that licence: whoever distributes the model must show "Built with Llama and Latxa" and follow the use policy of Meta. A company that already had more than 700 million monthly users when Llama 3.1 was released (23 July 2024) must ask Meta for a licence | [licence file](https://huggingface.co/HiTZ/Latxa-Llama-3.1-8B-Instruct/blob/main/LICENSE) |
| Latxa 3 no longer uses Llama. It starts from Qwen3.5-122B-A10B, from Alibaba, and has the Apache 2.0 licence | [Latxa 3 card](https://huggingface.co/HiTZ/Latxa-3-122B-A10B) |
| Training the first three Latxa models (7B, 13B and 70B) took 33,636.5 GPU hours and 4,408.7 kg of CO2 on the Leonardo supercomputer, in Italy. The 70B alone took 30,266 hours. No cost in euros is published | [Latxa paper (2024)](https://arxiv.org/pdf/2403.20266) |
| Latxa 3 was trained on MareNostrum 5, in Barcelona: 34,832.63 GPU hours, 24,382.84 kWh and 3,779.34 kg of CO2. The hours are given by HiTZ and the energy is an estimate. Running the full model needs at least 4 GPUs of 80 GB | [Latxa 3 card](https://huggingface.co/HiTZ/Latxa-3-122B-A10B) |
| Latxa 3 had partial support from the Basque Government (IKER-GAITU) and computing time from the European programme EuroHPC. EJIE, the IT company of the Basque Government, led that computing project together with HiTZ | [Latxa 3 card](https://huggingface.co/HiTZ/Latxa-3-122B-A10B) |

### Limits

| Fact | Source |
|---|---|
| Latxa 3 is meant for Basque, and its performance in other languages is not guaranteed. It may also carry the biases, risks and limitations of its base model, Qwen3.5 | [Latxa 3 card](https://huggingface.co/HiTZ/Latxa-3-122B-A10B) |
| The information on Latxa 3 is incomplete: the paper is in preparation, and the training and evaluation details will be released with it. The model works only in reasoning mode | [Latxa 3 card](https://huggingface.co/HiTZ/Latxa-3-122B-A10B) |

## #Somos600M: data and evaluations made by a community

#Somos600M is a project of the SomosNLP community. Its two results are a set of instruction
corpora, made in a hackathon, and La Leaderboard, an open ranking of models.

### Aim and continuity

| Fact | Source |
|---|---|
| Started in 2024 with two aims: an open instruction corpus and an open leaderboard for models in Spanish and the co-official languages. Its site says that anyone can take part | [project site](https://somosnlp.org/somos600m) |
| The project goes on. The 2026 hackathon, the fifth, is about the culture of Latin America and the Iberian Peninsula. It has two tracks: choosing the best answers, without programming, and creating data and tuning models, for technical profiles | [hackathon site](https://somosnlp.org/hackathon) |

### Who does what

| Fact | Source |
|---|---|
| **Profiles.** The 2024 hackathon looked for technical and linguistic profiles and encouraged mixed teams. No knowledge of natural language processing was needed. The paper does not say how many linguists took part, nor does it divide the tasks by profession | [#Somos600M paper (2024)](https://arxiv.org/pdf/2407.17479) |
| **Profiles.** 651 people from 29 countries registered, and 222 of them only wanted to watch the talks. Most described themselves as developers, engineers or data scientists. More than 40% rated their level of natural language processing as basic | [#Somos600M paper (2024)](https://arxiv.org/pdf/2407.17479) |
| **Language work.** Two evaluation corpora of La Leaderboard, AQuAS and RagQuAS, were created by computational linguists of the Instituto de Ingeniería del Conocimiento (IIC), with their own annotation method | [IIC](https://www.iic.uam.es/procesamiento-del-lenguaje-natural/primera-leaderboard-publica-llms-espanol/) |
| **Language work.** LingComp_QA, by a team from the University of Cádiz: its three members took information by hand from blogs, Wikipedia and class notes, wrote the questions, removed duplicates and corrected expressions. It is meant to teach language processing to linguists and beginners | [LingComp_QA card](https://huggingface.co/datasets/somosnlp/LingComp_QA) |
| **Language work.** COSER Resúmenes uses 230 interviews of rural Spanish from Spain, and the team chose to keep the dialectal forms. The summaries were generated by a model (Llama 2, 13B) | [COSER Resúmenes card](https://huggingface.co/datasets/somosnlp/coser_resumenes) |
| **Technical work.** Teams of one to five people generated an instruction corpus, tuned an existing model of up to 7B parameters with it and built a demo. No model was trained from scratch | [hackathon rules](https://somosnlp.org/hackathon-2024/bases) |

### Data

| Fact | Source |
|---|---|
| The 2024 hackathon presented 18 projects, with 2,333,052 examples and 324 MB in total. Table 4 of the paper lists 17 corpora, not 18 | [#Somos600M paper (2024)](https://arxiv.org/pdf/2407.17479) |
| One corpus, the medical SMC, has 2,136,490 examples, about 91.6% of the total (calculated for this page from Table 4). Its card says that it groups datasets that already existed | [#Somos600M paper (2024)](https://arxiv.org/pdf/2407.17479), [SMC card](https://huggingface.co/datasets/somosnlp/SMC) |
| Table 4 gives countries, not languages: Spain, Mexico, Venezuela, Peru, Colombia, Argentina, Chile, Paraguay and Costa Rica. It marks no instruction corpus in Catalan, Basque or Galician. The corpus on Guarani culture is in Spanish, according to its card | [#Somos600M paper (2024)](https://arxiv.org/pdf/2407.17479), [Guarani corpus card](https://huggingface.co/datasets/somosnlp/dataset-cultura-guarani_corpus-it) |
| The 66 evaluation datasets of La Leaderboard: 22 in Spanish, 18 in Catalan, 17 in Basque and 9 in Galician. Spanish includes the varieties of Spain, Mexico, Argentina, Chile and Uruguay | [La Leaderboard paper (ACL 2025)](https://aclanthology.org/2025.acl-long.1561.pdf) |

### Evaluation

| Fact | Source |
|---|---|
| La Leaderboard has been public since 23 September 2024. The version in the paper has 66 datasets and the results of 50 models. Most of the data were donated by 13 research groups | [La Leaderboard paper (ACL 2025)](https://aclanthology.org/2025.acl-long.1561.pdf) |
| Origin of the datasets: 55% created in the language itself, 38% translated by hand from English and 7% machine-translated and revised by hand. At least one native speaker annotated or revised each of them | [La Leaderboard paper (ACL 2025)](https://aclanthology.org/2025.acl-long.1561.pdf) |
| In 2024 volunteers, who needed no knowledge of AI, were asked to revise Spanish translations made with ChatGPT by the University of Oregon. They covered three English tests: MMLU, ARC-C and HellaSwag. The work was done paragraph by paragraph in Argilla | [SomosNLP blog](https://somosnlp.org/blog/validacion-benchmarks-argilla) |
| 59% of the tasks are multiple-choice questions. There are also summaries, long answers and counter-narratives. The authors acknowledge problems with multiple choice, such as sensitivity to the order of the answers | [La Leaderboard paper (ACL 2025)](https://aclanthology.org/2025.acl-long.1561.pdf) |
| **Independent view.** IberBench, by another team, includes almost all the data of La Leaderboard. It also criticises it as static and based mostly on human translations from English. The La Leaderboard paper gives another figure: 55% created in the language itself | [IberBench paper](https://arxiv.org/pdf/2504.16921) |

### Licence and cost

| Fact | Source |
|---|---|
| La Leaderboard has the Apache 2.0 licence, with the stated aim that other communities can create their own | [La Leaderboard paper (ACL 2025)](https://aclanthology.org/2025.acl-long.1561.pdf) |
| The corpora do not share one licence. Of the 35 datasets of the somosnlp organisation on 24 December 2026, 11 have Apache 2.0, 7 have other licences and 17 have no licence label (counted for this page). The inclusive language one forbids commercial use | [Hugging Face API](https://huggingface.co/api/datasets?author=somosnlp&limit=500&full=true), [es-inclusive-language card](https://huggingface.co/datasets/somosnlp/es-inclusive-language) |
| SomosNLP describes itself as a non-profit community that looks for donations and prizes. In the 2024 hackathon Hugging Face sponsored computing and storage, and LenguajeNaturalAI, Cálamo & Cran and SaturdaysAI gave prizes | [#Somos600M paper (2024)](https://arxiv.org/pdf/2407.17479), [project site](https://somosnlp.org/somos600m) |
| The coordination of La Leaderboard was voluntary for six months, and then supported by the Universidad Politécnica de Madrid. There is also public money: a ministry and NextGenerationEU funds pay for the work of the BSC and the data donated by ILENIA | [La Leaderboard paper (ACL 2025)](https://aclanthology.org/2025.acl-long.1561.pdf) |
| Evaluating 50 models on 66 tasks took 660.87 hours of computing and 582.84 kWh, or 92.09 kg of CO2, on two H100 GPUs of MareNostrum 5. The paper gives no cost in euros | [La Leaderboard paper (ACL 2025)](https://aclanthology.org/2025.acl-long.1561.pdf) |

### Limits

| Fact | Source |
|---|---|
| The revision of translations was incomplete in the 2024 paper: 61 people covered 60% of ARC-C, 15% of HellaSwag and 15% of MMLU. About 10% of the participants did most of the work | [#Somos600M paper (2024)](https://arxiv.org/pdf/2407.17479) |
| The authors estimate that less than 25% of the Spanish datasets come from Latin America. The results do not yet include indigenous languages | [La Leaderboard paper (ACL 2025)](https://aclanthology.org/2025.acl-long.1561.pdf) |
| The paper has no proprietary or very large models, and the authors had not analysed in depth whether the models had already seen the tests in training (contamination) | [La Leaderboard paper (ACL 2025)](https://aclanthology.org/2025.acl-long.1561.pdf) |
| On 24 December 2026 the page of La Leaderboard did not work: it returned error 503, and Hugging Face marked it with a runtime error. The results could still be downloaded. The last upload is from 20 February 2026, for ALIA-40b-instruct-2601 | [Hugging Face API](https://huggingface.co/api/spaces/la-leaderboard/la-leaderboard), [results history](https://huggingface.co/api/datasets/la-leaderboard/results/commits/main) |
