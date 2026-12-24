# Leaderboards and training data: published figures

**An AI agent collected the figures on this page on 24 December 2026, and a second AI agent checked
them against the pages linked in each row.** No check by the author is recorded here.

**This page holds data only.** The comparison with the results of this project is the author's work
in [Step 5 of the README](../../README.md#step-5-analysis).

- **Result of the check.** The second agent found no wrong value. Its remarks on scope are included in
  the rows. The things that could not be checked are listed at the end of each section.
- **Searches without a result.** "Not found" means not found in the pages opened, not that the
  information does not exist. Long PDFs were searched by keyword, not read in full.
- **Quotes.** Text in quotation marks is copied from the source. "Evaluated models" are the five models
  of [Step 3](../../README.md#step-3-models-and-parameters).

## IberBench

### What it measures, in its own words

- "A leaderboard of LLMs on languages from the Iberian Peninsula and Ibero-America"
  ([app.py](https://huggingface.co/spaces/iberbench/leaderboard/raw/main/app.py)).
- "a comprehensive and extensible benchmark designed to assess LLM performance on both fundamental
  and industry-relevant NLP tasks" ([paper](https://arxiv.org/pdf/2504.16921)).
- "For classification tasks the label set is predefined, allowing the model to compute the likelihood
  of each candidate label. The label with the highest likelihood is selected" ([paper](https://arxiv.org/pdf/2504.16921)). The
  score reported for these tasks is Macro-F1.
- "We evaluate these LLMs in a zero-shot setting, i.e., without providing any in-context examples"
  ([paper](https://arxiv.org/pdf/2504.16921)). The paper makes an exception for sequence labelling.

### Listed models from the vendors of the evaluated models

Scores as displayed, with the displayed position in brackets. There are 24 models. The Spanish Mixed
tab covers the Spanish datasets with no country in their name; its last position is 23 because two
models tie at 20. Fine-tuned models that other organisations made from these families are not
included.

| Model | Vendor | Parameters | General table: mean | Spain tab: mean | Spain tab: irony | Spanish Mixed tab: mean | Source |
|---|---|---|---|---|---|---|---|
| Llama 3.2 3B Instruct (evaluated here) | Meta | 3,212,749,824 | 39.37 (14) | 37.44 (8) | 40.45 | 42.51 (12) | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Llama 3.1 8B Instruct | Meta | 7,504,924,672 | 45.45 (5) | 38.81 (4) | 57.57 | 50.37 (6) | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Llama 3.2 1B Instruct | Meta | 1,235,814,400 | 35.3 (16) | 34.15 (15) | 34.39 | 34.93 (18) | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Mistral 7B Instruct v0.3 | Mistral AI | 7,113,805,824 | 44.96 (7) | 38.47 (5) | 59.21 | 49.18 (9) | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Qwen2.5 7B Instruct | Alibaba | 7,070,619,136 | 46.8 (1) | 35.57 (10) | 56.6 | 55.63 (1) | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Qwen2.5 3B Instruct | Alibaba | 3,085,938,688 | 45.93 (3) | 34.49 (14) | 61.17 | 54.28 (3) | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Qwen2.5 1.5B Instruct | Alibaba | 1,543,714,304 | 41.1 (10) | 37.94 (7) | 56.85 | 41.26 (14) | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Qwen2.5 0.5B Instruct | Alibaba | 494,032,768 | 26.54 (23) | 17.08 (24) | 25.68 | 31.68 (20, tied) | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Gemma 2 2B it | Google | 2,614,341,888 | 38.99 (15) | 35.24 (12) | 25.5 | 40.56 (15) | [leaderboard](https://iberbench-leaderboard.hf.space/) |

The general table also has a "Spain" and a "Spanish" column, which are computed in another way and
differ from the tabs. The positions in those two columns are not displayed: the agent obtained them by
sorting, and tied models share a position without leaving a gap. Fake news and summarisation are
columns of the Spanish Mixed tab. The positions of the paper are out of 23 models (Figure B.11).

| Model | "Spain" column | "Spanish" column | Fake news detection | Text summarisation | Paper: position, Spain | Paper: position, Spanish | Source |
|---|---|---|---|---|---|---|---|
| Llama 3.2 3B Instruct (evaluated here) | 38.95 (12) | 43.85 (10) | 33.4 | 22.47 | 8 | 13 | [leaderboard](https://iberbench-leaderboard.hf.space/), [paper](https://arxiv.org/pdf/2504.16921) |
| Llama 3.1 8B Instruct | 48.19 (4) | 51.34 (4) | 51.27 | 22.41 | 4 | 5 | [leaderboard](https://iberbench-leaderboard.hf.space/), [paper](https://arxiv.org/pdf/2504.16921) |
| Llama 3.2 1B Instruct | 34.27 (16) | 37.48 (16) | 33.26 | 21.67 | 15 | 17 | [leaderboard](https://iberbench-leaderboard.hf.space/), [paper](https://arxiv.org/pdf/2504.16921) |
| Mistral 7B Instruct v0.3 | 48.84 (2) | 49.93 (6) | 53.53 | 23.62 | 5 | 6 | [leaderboard](https://iberbench-leaderboard.hf.space/), [paper](https://arxiv.org/pdf/2504.16921) |
| Qwen2.5 7B Instruct | 46.09 (8) | 54.16 (1) | 73.04 | 21.88 | 10 | 1 | [leaderboard](https://iberbench-leaderboard.hf.space/), [paper](https://arxiv.org/pdf/2504.16921) |
| Qwen2.5 3B Instruct | 47.83 (5) | 52.47 (3) | 75.04 | 22.1 | 14 | 3 | [leaderboard](https://iberbench-leaderboard.hf.space/), [paper](https://arxiv.org/pdf/2504.16921) |
| Qwen2.5 1.5B Instruct | 47.4 (6) | 42.59 (12) | 33.18 | 21.53 | 7 | 11 | [leaderboard](https://iberbench-leaderboard.hf.space/), [paper](https://arxiv.org/pdf/2504.16921) |
| Qwen2.5 0.5B Instruct | 21.38 (24) | 32.41 (21) | 33.33 | 20.4 | 23 | 20 | [leaderboard](https://iberbench-leaderboard.hf.space/), [paper](https://arxiv.org/pdf/2504.16921) |
| Gemma 2 2B it | 30.37 (20) | 34.76 (18) | 70.62 | 3.24 | 12 | 12 | [leaderboard](https://iberbench-leaderboard.hf.space/), [paper](https://arxiv.org/pdf/2504.16921) |

### Other facts

| Fact | Value | Source |
|---|---|---|
| Models listed on 24 December 2026 | 24. The paper evaluated 23; `BSC-LT/ALIA-40b-instruct-2601` is in the live table and not in the paper | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Evaluated models of this project in the list | Llama 3.2 3B Instruct. Gemini 4 Neon, Mistral Large 4, Mistral Small 4 and Qwen4 35B A3B are not listed | [leaderboard](https://iberbench-leaderboard.hf.space/) |
| Datasets and categories | 101 datasets in 22 task categories; 70 datasets are for "industry-relevant tasks" and 31 for "fundamental ones" | [paper](https://arxiv.org/pdf/2504.16921) |
| Datasets by format | 97 text classification, 3 text generation (all summarisation), 1 sequence labelling | [paper](https://arxiv.org/pdf/2504.16921) |
| Datasets by variety, counted from the file | 56 have `spanish` in the name: 43 with no country and 2 for Spain (TASS 2020 sentiment analysis, IroSvA 2019 irony detection) | [task_mappings.py](https://huggingface.co/spaces/iberbench/leaderboard/raw/main/src/task_mappings.py) |
| Samples in Spanish from Spain | 2.3 thousand of 333.5 thousand: 1.7 sentiment and emotion, 0.6 irony and sarcasm. Spanish of ambiguous variety has 165.2 thousand | [paper, Table 4](https://arxiv.org/pdf/2504.16921) |
| Reported speech, evidentiality, rumour or hedging | No match in the names of the 22 categories and 101 datasets, nor in a text search of the paper. The content of each dataset was not read | [task_mappings.py](https://huggingface.co/spaces/iberbench/leaderboard/raw/main/src/task_mappings.py), [paper](https://arxiv.org/pdf/2504.16921) |
| Fake news detection in Spanish | One dataset, FakeDeS (IberLEF 2021): classification with 2 labels, ambiguous variety | [paper, Table 2](https://arxiv.org/pdf/2504.16921) |
| Summarisation | XLSum in Spanish, XLSum in Portuguese and caBreu in Catalan, scored with ROUGE-1 | [paper](https://arxiv.org/pdf/2504.16921) |
| Limit of ROUGE-1, in the words of the authors | It "does not capture other important dimensions of generation quality, such as fluency, coherence, hallucination, abstractiveness, or factual consistency" | [paper](https://arxiv.org/pdf/2504.16921) |
| Random baseline | "Thirty-nine percent of the models performed below the random baseline", Llama 3.2 1B Instruct and Qwen2.5 0.5B Instruct among them. The best model is "approximately 10%" above it | [paper](https://arxiv.org/pdf/2504.16921) |
| Gemma 2 2B in the paper | Included as one of two "functional baselines"; the authors say it was "trained exclusively on English". This was not checked against Google's model card | [paper, footnote 15](https://arxiv.org/pdf/2504.16921) |
| How the Spain tab computes its Mean | The code averages `df.iloc[:, 3:-1]`, which leaves out the last category. In the Spain tab the Mean equals the sentiment and emotion column for all 24 models, and irony is not in it | [app.py](https://huggingface.co/spaces/iberbench/leaderboard/raw/main/app.py) |
| How the general Mean is computed | It is averaged from the means of the 13 tabs, one per language group, so it is not the plain average of the language columns beside it | [app.py](https://huggingface.co/spaces/iberbench/leaderboard/raw/main/app.py) |
| Date of the paper | 23 April 2025 (v1, the only version) | [arXiv](https://arxiv.org/abs/2504.16921) |
| Last change to the code of the page | 20 April 2026. This is not the date of the results | [commit list](https://huggingface.co/api/spaces/iberbench/leaderboard/commits/main) |
| Creation of the model page of ALIA-40b-instruct-2601 | 27 January 2026. This is not an evaluation date | [model API](https://huggingface.co/api/models/BSC-LT/ALIA-40b-instruct-2601) |

### What could not be found or checked

- **Date of the results.** None was seen on the page or in its code.
- **Results file.** The page reads it from a private dataset, whose public address answers with an
  authorisation error (401). The scores were read from the tables displayed.
- **Mean scores in the paper for Spanish from Spain.** They are in bar charts without printed values.
- **Newer models.** No Gemini model, no Qwen after 2.5, no Gemma other than Gemma 2 2B and no other
  model published by Mistral AI is in the table.

## Artificial Analysis: Spanish index

### What it measures, in its own words

- "Based on the Global-MMLU-Lite evaluation, assessing general reasoning performance in a single
  language. Results are computed exclusively within the selected language."
  ([Spanish index](https://artificialanalysis.ai/models/multilingual/spanish)).
- Global-MMLU-Lite: "A multilingual version of Massive Multitask Language Understanding, evaluated
  across multiple languages. Tests general knowledge and reasoning ability in areas like science,
  humanities, mathematics and more." ([Spanish index](https://artificialanalysis.ai/models/multilingual/spanish)).

### Evaluated models and related models in the index

None of the five evaluated models is in the index. The agent chose the related models by name, version
and size: **they are different models** from the evaluated ones. The page
prints positions for the first five only. The rest were counted from the order of the chart, which
shows whole numbers, so the order within a tied range cannot be checked.

| Evaluated model | In the Spanish index | Related models that are listed | Score | Position of 110 | Tied range | Source |
|---|---|---|---|---|---|---|
| Gemini 4 Neon | No | Gemini 3.1 Pro Preview | 94 | 1 | 1 to 5 | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |
|  |  | Gemini 3 Pro Preview (high) | 94 | 2 | 1 to 5 | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |
|  |  | Gemini 3 Flash | 94 | 3 in the top-5 panel, 4 in the chart | 1 to 5 | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |
| Mistral Large 4 | No | Mistral Large 3 | 87 | 60 | 59 to 70 | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |
| Mistral Small 4 | No | Mistral Small 3.2 | 81 | 96 | 95 to 96 | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |
| Qwen4 35B A3B | No | Qwen3.5 35B A3B (reasoning) | 90 | 33 | 30 to 41 | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |
|  |  | Qwen3.5 35B A3B (non-reasoning) | 89 | 48 | 42 to 48 | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |
| Llama 3.2 3B Instruct | No | Llama 3.1 8B | 50 | 108 | None | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |

### Other facts

| Fact | Value | Source |
|---|---|---|
| Models in the Spanish index | 110; the chart shows 13 until all are selected | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |
| Benchmark used | Global-MMLU-Lite | [Spanish index](https://artificialanalysis.ai/models/multilingual/spanish) |
| Format | About 6,000 questions, about 400 per language; multiple choice with 4 options; 1 repeat; "Regex extraction, pass@1" | [methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking) |
| Place in the site | "Standalone evaluation (not part of Artificial Analysis Intelligence Index v5.1.1); powers the Artificial Analysis Multilingual Index" | [methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking) |
| Status label | Tagged "Legacy" | [evaluation page](https://artificialanalysis.ai/evaluations/global-mmlu-lite) |
| Evaluation page of the benchmark | 120 models in its selector, none of the five evaluated here. The Spanish values of the 110 shared models are the same | [evaluation page](https://artificialanalysis.ai/evaluations/global-mmlu-lite) |
| Origin of the questions, from the dataset card | "translated question from MMLU"; "All samples in Global MMLU lite are fully human translated or post edited" | [dataset card](https://huggingface.co/datasets/CohereLabs/Global-MMLU-Lite) |
| Origin of the full Global-MMLU, from its paper | "We first translated the English MMLU dataset into 41 languages using the Google Translate API." The paper adds that professional annotators reviewed the Spanish translations and edited them where necessary | [paper, version 2](https://arxiv.org/html/2412.03304) |
| Page of Gemini 4 Neon on the site | Exists; released on 18 November 2026 | [model page](https://artificialanalysis.ai/models/gemini-4-neon) |
| Page of Mistral Large 4 on the site | Exists; released on 29 October 2026 | [model page](https://artificialanalysis.ai/models/mistral-large-4) |
| Page of Mistral Small 4 on the site | Exists; released on 16 March 2026 | [model page](https://artificialanalysis.ai/models/mistral-small-4) |
| Page of Qwen4 35B A3B on the site | Exists; released on 4 December 2026 | [model page](https://artificialanalysis.ai/models/qwen4-35b-a3b) |
| Page of Llama 3.2 3B Instruct on the site | Exists, as "Llama 3.2 Instruct 3B"; released on 25 September 2024 | [model page](https://artificialanalysis.ai/models/llama-3-2-instruct-3b) |

### What could not be found or checked

- **A score in Spanish for any of the five evaluated models.** Neither the Spanish index nor the
  evaluation page of the benchmark has one.
- **Scores with decimals.** The charts show whole numbers.
- **Date of the last update of the Spanish index.** None was seen.
- **A statement about translation on Artificial Analysis.** None was seen on the pages searched. That
  information comes from the dataset card and the paper.

## What the vendors publish about their training data

### What these documents describe, in their own words

These are model cards, technical reports and the public summaries of training content that the EU AI
Act asks for. The summaries of Google and Mistral AI that were opened have a field called "Description
of the linguistic characteristics of the overall training data". The "About" column keeps apart two
kinds of statement: the languages of the **training data** and the **languages of the model**, which
are those it is said to support.

### Evaluated models and their families

| Model | About | What is published | Source |
|---|---|---|---|
| Gemini 4 Neon | Training data | No language list and no share. The card refers to the Gemini 4 Carbon card for the training dataset | [Neon card](https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-4-Neon-Model-Card.pdf) |
| Gemini 4 Neon | Training data | The Carbon card refers in turn to the Gemini 4 Argon card | [Carbon card](https://deepmind.google/models/model-cards/gemini-4-carbon/) |
| Gemini 4 Neon | Training data | The Argon card describes types of data ("publicly-available web-documents, text, code, images, audio [...] and video") and names no language | [Argon card](https://deepmind.google/models/model-cards/gemini-4-argon/) |
| Gemini 4 Neon | Cut-off | "The knowledge cutoff for Gemini 4 Neon is March 2026" | [Neon card](https://storage.googleapis.com/deepmind-media/Model-Cards/Gemini-4-Neon-Model-Card.pdf) |
| Gemini 4 family | Training data | "a breadth of languages, including EU official languages, representative of the internet in general". No share. The document is dated 13 October 2026 and does not name Neon | [EU summary](https://storage.googleapis.com/transparencyreport/report-downloads/pdf-report-ii_Gemini_4_2026-10-13_2026-10-13_en_v1.pdf) |
| Gemini 4 family | Size of the text data | More than 10 trillion tokens | [EU summary](https://storage.googleapis.com/transparencyreport/report-downloads/pdf-report-ii_Gemini_4_2026-10-13_2026-10-13_en_v1.pdf) |
| Mistral Large 4 | Training data | "multilingual in its coverage, ensuring broad representation of official EU languages". No share | [EU summary](https://legal.mistral.ai/documents/Mistral%20Large%204%20-%20Public%20Summary%20of%20Training%20Content.pdf) |
| Mistral Large 4 | Cut-off | "The latest date of data collection was September 2026." For crawled data the same document says "Up to July 2026" | [EU summary](https://legal.mistral.ai/documents/Mistral%20Large%204%20-%20Public%20Summary%20of%20Training%20Content.pdf) |
| Mistral Large 4 | Size of the text data | More than 10 trillion tokens | [EU summary](https://legal.mistral.ai/documents/Mistral%20Large%204%20-%20Public%20Summary%20of%20Training%20Content.pdf) |
| Mistral Large 4 | Training data by type of content | Phase 1: web 56.3%, documents 18.7%, code 16.9%, miscellaneous 8.1%. Phase 2: code 39.0%, web 32.0%, documents 19.0%, miscellaneous 10.0%. No breakdown by language | [technical report, Figure 1](https://huggingface.co/mistralai/Mistral-Large-4-1T-A52B/blob/main/assets/technical_report.pdf) |
| Mistral Large 4 | Languages of the model | "natively fluent in 160+ languages, including every official language of the European Union" | [model card](https://huggingface.co/mistralai/Mistral-Large-4-1T-A52B) |
| Mistral Small 4 | Training data | The same sentence as for Mistral Large 4. No share | [EU summary](https://legal.mistral.ai/documents/Mistral%20Small%204%20-%20Public%20Summary%20of%20Training%20Content.docx.pdf) |
| Mistral Small 4 | Training data | "a wide range of languages (including the following EU languages in particular: English, French, Spanish, German, Italian, Portuguese, Dutch, Polish)". No share | [technical documentation](https://legal.mistral.ai/documents/For%20Dowstream%20Providers%20only%20-%20Technical%20Documentation%20Mistral%20Small%204.pdf) |
| Mistral Small 4 | Cut-off | "The latest date of data collection was July 2025." | [EU summary](https://legal.mistral.ai/documents/Mistral%20Small%204%20-%20Public%20Summary%20of%20Training%20Content.docx.pdf) |
| Mistral Small 4 | Languages of the model | "dozens of languages", 11 of them named, Spanish among them | [model card](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603) |
| Qwen4 35B A3B | Training data, cut-off and languages of the model | None of the three is in the card | [model card](https://huggingface.co/Qwen/Qwen4-35B-A3B) |
| Qwen models in general | Training data | "trillions of tokens of text, image, video and audio". No language list, no share, and the evaluated model is not named | [Qwen summary](https://qwen.ai/training-data-summary) |
| Qwen and Wan models in general | Training data | "Language types" is one of the dimensions used to select data. No language list and no share | [Alibaba Cloud summary](https://docs.modelstudio.console.alibabacloud.com/en/model-studio/qwen-and-wan-training-data-disclosure) |
| Qwen3 (earlier generation) | Training data | "119 languages and dialects, with a total of 36 trillion tokens" | [technical report](https://arxiv.org/pdf/2505.09388) |
| Qwen3.5 (earlier generation) | Languages of the model | "201 languages/dialects", Spanish among them | [Qwen blog](https://qwen.ai/blog?id=qwen3.5) |
| Llama 3.2 3B Instruct | Languages of the model | Eight "officially supported": English, German, French, Italian, Portuguese, Hindi, Spanish and Thai | [model card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/MODEL_CARD.md) |
| Llama 3.2 3B Instruct | Training data | "trained on a broader collection of languages than these 8 supported languages". No list and no share | [model card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/MODEL_CARD.md) |
| Llama 3.2 3B Instruct | Cut-off | "The pretraining data has a cutoff of December 2023." | [model card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/MODEL_CARD.md) |
| Llama 3.2 3B Instruct | Size of the data | "up to 9 trillion tokens". The card adds that logits from Llama 3.1 8B and 70B were used in pre-training | [model card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/MODEL_CARD.md) |
| Llama 3 (earlier release) | Training data | "8% multilingual tokens", with no breakdown by language in that sentence. The Llama 3.2 card does not give this figure | [Llama 3 paper](https://arxiv.org/pdf/2407.21783) |
| Llama 3 (earlier release) | Training data | "significantly more English tokens than non-English tokens" | [Llama 3 paper](https://arxiv.org/pdf/2407.21783) |
| Meta models | EU summaries | Ten editions listed, none of them named Llama. The page needs a browser: a plain download returns an error | [Meta reports](https://transparency.meta.com/reports/regulatory-transparency-reports/) |

### ALIA-40b, a model with a published share

ALIA-40b, from the Barcelona Supercomputing Center, is not an evaluated model. It is here because its
card gives the share of Spanish.

| Fact | Value | Source |
|---|---|---|
| Share of Spanish | 16.12%, after "Spanish was upsampled by a factor of 2" | [model card](https://huggingface.co/BSC-LT/ALIA-40b) |
| Share of Catalan, Basque and Galician | 1.97%, 0.24% and 0.31%, also upsampled by 2 | [model card](https://huggingface.co/BSC-LT/ALIA-40b) |
| Share of English | 39.31% | [model card](https://huggingface.co/BSC-LT/ALIA-40b) |
| Unit | Tokens, according to the scale of the chart | [chart](https://huggingface.co/BSC-LT/ALIA-40b/resolve/main/images/corpus_languages.png) |
| What the percentages cover | A mix of 2.68 trillion tokens. The whole pre-training used 9.37 trillion, and the card says an earlier part of it used another mix | [model card](https://huggingface.co/BSC-LT/ALIA-40b) |
| Origin of the percentages | The same text is in the technical report of the Salamandra family, for which the dataset was made | [Salamandra report](https://arxiv.org/pdf/2502.08489) |
| Languages | "35 European languages and 92 programming languages" | [model card](https://huggingface.co/BSC-LT/ALIA-40b) |
| Cut-off | April 2024, the end of data collection given in the datasheet | [model card](https://huggingface.co/BSC-LT/ALIA-40b) |

### What could not be found or checked

- **Share of Spanish.** Not found for any of the five evaluated models in the documents opened.
- **Gemini 4 Neon.** No list of training languages and no EU summary that names it.
- **Mistral Large 4.** No list of the languages in the training data.
- **Mistral Small 4.** Its EU summary gives 31/07/2025 as its last update and March 16, 2026 as the date
  the model was placed on the market ([EU summary](https://legal.mistral.ai/documents/Mistral%20Small%204%20-%20Public%20Summary%20of%20Training%20Content.docx.pdf)). The reason for the difference was not found.
- **Qwen4 35B A3B.** No official cut-off, no language list, no technical report and no EU summary that
  names it.
- **Llama 3.2 3B Instruct.** No EU summary. The text of three of the ten Meta reports could be searched
  only in part.
- **ALIA-40b.** No breakdown by language of the whole 9.37 trillion tokens.
- **Pages that could not be opened.** The study at `aial.ie/research/gpai-training-transparency`, the
  card of `BSC-LT/ALIA-40b-instruct` (error 401) and the copy of the Qwen4 card at `build.nvidia.com`.
