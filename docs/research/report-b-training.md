# Report B: Academic training and technical skills of an NLP researcher

> **Research question:** What academic training and what technical skills does a researcher in natural language processing need?
> **Tool:** Claude, run as a deep-research agent inside Claude Code.
> **Date:** 21 December 2026.
> **Verification status:** the citations in this report have NOT been verified by the author yet.

## 1. Short answer

The sources consulted do not describe one compulsory degree. They describe a researcher who normally holds a master's degree and often a doctorate, and who arrives from one of two starting points: computer science (or mathematics and engineering) or linguistics. Whatever the starting point, the programmes ask for the same core: programming in Python, calculus, linear algebra, probability and statistics, machine learning with neural networks, enough linguistics to describe and annotate language, and the methods of experimental research [1][3][8][11].

## 2. Academic training

### 2.1 The level of study

The occupational profile of the United States Bureau of Labor Statistics that comes closest to this job is "computer and information research scientists", a category wider than NLP. It lists a master's degree as the typical entry-level education, a median pay of $140,300 per year in 2025, 38,600 jobs, and projected growth of 22% between 2025 and 2035 [15].

For the doctorate, the 2026 AI Index reports that the number of new AI PhDs in the United States and Canada rose 22% from 2022 to 2024 while "the share going to industry has stayed flat". The description of its chart gives 62.75% of new AI PhDs employed in industry in 2024 and 31.59% in academia [16]. A doctorate is therefore a route into company laboratories as well as into universities.

### 2.2 Master's programmes: two doors into the same room

- **University of Washington, MS in Computational Linguistics.** The minimum requirements are a bachelor's degree, a grade point average of 3.0 and "a college-level introductory course in linguistics or the equivalent". Before the core courses LING 570 and 571, admitted students must also show the ability to program, knowledge of data structures and algorithms, Python, and an introductory course in probability and statistics [3]. The preparation page gives separate advice by background: computer science students are told to take linguistics courses, "especially morphology, typology or semantics", and linguistics students are told to take an introductory programming sequence [4].
- **UPV/EHU, Master in Language Analysis and Processing (HAP/LAP).** The page of the current plan states a need for people "from computer science and engineering, and from philology and linguistics" [7]. The new study plan, listed as pending approval and planned for 2026/2027, has 90 ECTS credits, lasts 1.5 years, is taught in English, offers 25 places and is supported by HiTZ, the Basque Center for Language Technology [5]. Its syllabus has 12 compulsory credits (Data Quality, NLP Applications I, Research Methods for NLP), 48 optional credits and a 30-credit dissertation. The optional list places Theoretical Linguistics beside Deep Learning, Foundational Language Models, Programming Techniques for NLP and Statistics and Mathematics for NLP [6].
- **UNED, Máster Universitario en Tecnologías del Lenguaje.** This 60-ECTS master's is taught by the school of computer engineering. Computer science graduates are preferred, graduates of related degrees such as telecommunications, physics or mathematics need a higher average grade, and graduates of other degrees are admitted only exceptionally. Applicants must show a background in "programming, data structures, development tools and data processing, as well as in linear algebra, calculus, probability and statistics". In the 2024 plan students choose seven six-credit subjects and write an 18-ECTS thesis [8].
- **Saarland University, M.Sc. Language Science and Technology.** Four semesters and 120 ECTS credits, taught in English, building on a bachelor's degree in computational linguistics "or a closely related subject such as computer science or (theoretical) linguistics". Students must also obtain between 6 and 18 credit points in computer science or cognitive psychology [10].
- **Erasmus Mundus LCT.** Students spend one year at each of two European universities and receive two master's degrees. The modules combine "Language Technology, Computational and Theoretical Linguistics, and Computer Science". The programme has run since 2006 [9].

Read together, these pages show two models. Some programmes admit both profiles and teach each group what it lacks [3][4][7][10]. Others assume a technical degree and treat linguistics as one subject among several [8].

### 2.3 The doctorate

The UKRI Centre for Doctoral Training in NLP at the University of Edinburgh describes a four-year PhD with integrated study. Students come from "computer science, artificial intelligence, maths and statistics, engineering, linguistics, cognitive science, and psychology", and all of them complete 180 taught credits during the first three years in addition to the research [11]. Its example path includes the courses "Doing Research in NLP" and "Case Studies in AI Ethics" [11].

A second Edinburgh centre, Designing Responsible Natural Language Processing, also lasts four years full time. For entry in 2027-28 it asks for a UK 2:1 honours degree in a related area and gives as examples informatics, computer science, AI, cognitive science, mathematics, design, linguistics, psychology, philosophy, law, and social and political science [12].

The ELLIS PhD programme, a European programme in machine learning rather than in NLP alone, adds mobility. In its academic track the two partner institutions must be in different European countries and the student spends at least six months at the second one [13]. Its admission guidelines add that "it is expected that students will publish the results of their research in top-tier venues" [14].

## 3. Technical skills

### 3.1 Mathematics and statistics

Stanford's graduate course CS224N (Winter 2026) lists four prerequisites: proficiency in Python, college calculus and linear algebra, basic probability and statistics, and foundations of machine learning. Students "should be comfortable taking (multivariable) derivatives and understanding matrix/vector notation and operations" [1]. The University of Washington asks for some "multivariable calculus (partial derivatives/gradients) and some linear algebra" [3].

### 3.2 Programming and tools

All CS224N assignments are "in Python (using NumPy and PyTorch)" [1]. The documentation of the Transformers library says that it "defines each model once, in PyTorch" [18]. The Hugging Face LLM course teaches the Transformers, Datasets, Tokenizers and Accelerate libraries, requires "a good knowledge of Python" and is better taken after an introductory deep learning course [17]. A researcher is also expected to report "the total computational budget (e.g., GPU hours), and computing infrastructure used", which presupposes experience with training on GPUs [19].

### 3.3 Core knowledge of NLP and machine learning

The textbook by Jurafsky and Martin, which CS224N lists among its reference texts [1], has three volumes in its draft release of 19 August 2026: Large Language Models (tokens, n-gram models, logistic regression, embeddings, neural networks, transformers and pretraining), Advanced LLM Topics and Tools (among them interpretability, retrieval, machine translation and speech), and Annotating Linguistic Structure (among them dependency parsing, semantic role labelling and coreference) [2]. The CS224N schedule for 2026 covers word vectors, backpropagation, transformers, pretraining, post-training, efficient adaptation, agents and retrieval, benchmarking and evaluation, and interpretability [1]. The final project counts for 49% of the grade, and the default project is a minimal implementation of GPT-2 [1].

### 3.4 Linguistic knowledge

Opitz, Wein and Schneider argue in *Computational Linguistics* (2025) that linguistics still contributes to NLP in six areas, summarised in the acronym RELIES: Resources, Evaluation, Low-resource settings, Interpretability, Explanation and the Study of language [22]. Universal Dependencies is a concrete example of a resource that needs this knowledge: it is a framework for "consistent annotation of grammar (parts of speech, morphological features, and syntactic dependencies)" with over 600 contributors and over 200 treebanks in over 150 languages [24].

The field itself is divided on how much structure is needed. In the NLP Community Metasurvey, run from May to June 2022, respondents were split in half on "the necessity of linguistic structure and inductive bias for solving NLP problems", and the community underestimated its own belief in the importance of "linguistic structure, inductive bias, and interdisciplinary science" [23].

### 3.5 Experimental method

Dror and colleagues examined the long papers of ACL 2017. Out of 180 experimental papers "only 63 papers included a statistical significance test", and 21 of those 63 did not name the test [20]. The ACL Rolling Review checklist now asks authors whether they described the limitations of the work, the hyperparameter search, and descriptive statistics such as "error bars around results". Submissions that systematically fail to answer can be desk-rejected [19].

### 3.6 Data documentation and research ethics

Bender and Friedman define a data statement as "a characterization of a dataset that provides context". Its schema covers curation rationale, language variety, speaker demographic, annotator demographic, speech situation, text characteristics, recording quality and other information [21]. The same checklist asks about human annotators, refers to data statements, and asks authors to declare any use of AI assistants [19].

### 3.7 Reading and writing research

On the date of access, the ACL Anthology listed 139,765 papers, 149,920 authors and 549 venues, which gives an idea of the literature a researcher must learn to search [25]. Coursework trains the writing as well: in CS224N the written project report alone is worth 32% of the grade, inside a final project that also has a proposal, a milestone and a poster [1].

## 4. Profile in one table

| Area | What the sources ask for | Sources |
|---|---|---|
| Degree | Master's as typical entry level; four-year doctorates with taught courses | [11][12][15] |
| Background | Computer science, mathematics or engineering, or linguistics with added technical courses | [3][4][7][8][10] |
| Mathematics | Calculus, linear algebra, probability and statistics | [1][3][8] |
| Programming | Python, NumPy, PyTorch, Transformers, data structures and algorithms | [1][3][17][18] |
| Linguistics | Morphology, syntax, semantics, typology, annotation | [2][4][22][24] |
| Method | Evaluation, significance testing, reporting of compute and limitations | [19][20] |
| Data and ethics | Data statements, annotator information, AI ethics courses | [11][19][21] |

## 5. Limitations

- The pages were read on one day, through an automated fetch tool, and they can change. The AI Index, UNED and Edinburgh pages refer to specific years.
- The Bureau of Labor Statistics page [15] was opened once through the fetch tool. A second, plain request received an "Access Denied" page, so its figures were read only once.
- The percentages of new AI PhDs in [16] come from the text description of a chart on the page, not from the full report, which was not opened.
- For [20] and [21] the article PDF was opened and its text extracted. For [22] and [23] only the ACL Anthology page with the abstract was opened, not the full article.
- A page with the University of Washington prerequisites at a different address returned "404 Not Found"; the two pages cited as [3] and [4] were used instead.
- The syllabus in [6] belongs to a plan that the university lists as pending approval [5].
- The labour figures in [15] describe the United States and a category wider than NLP. No job advertisements were consulted.
- The sample has five master's programmes and three doctoral programmes, from Spain, Germany, the United Kingdom, the United States and European consortia. It is not a survey of all programmes.
- The ELLIS pages [13][14] describe a machine learning programme, not one specific to NLP.

## 6. References

All pages were accessed on 21 December 2026.

1. *CS224N: Natural Language Processing with Deep Learning (Winter 2026)*. Stanford University. https://web.stanford.edu/class/cs224n/
2. D. Jurafsky and J. H. Martin, *Speech and Language Processing (3rd ed. draft)*. Stanford University (authors' page). https://web.stanford.edu/~jurafsky/slp3/
3. *Admissions, Master of Science in Computational Linguistics*. University of Washington. https://www.compling.uw.edu/admissions
4. *Preparing for the Program, Master of Science in Computational Linguistics*. University of Washington. https://www.compling.uw.edu/admissions/preparing-for-the-program
5. *Master in Language Analysis and Processing (new study plan)*. University of the Basque Country (UPV/EHU). https://www.ehu.eus/en/web/master/master-language-analysis-processing-new-study-plan
6. *Master in Language Analysis and Processing (new study plan): Syllabus*. University of the Basque Country (UPV/EHU). https://www.ehu.eus/en/web/master/master-language-analysis-processing-new-study-plan/syllabus
7. *Master in Language Analysis and Processing*. University of the Basque Country (UPV/EHU). https://www.ehu.eus/en/web/master/master-language-analysis-processing
8. *Máster Universitario en Tecnologías del Lenguaje (course 2026/2027)*. Universidad Nacional de Educación a Distancia (UNED). https://www.uned.es/universidad/inicio/en/estudios/masteres/master-universitario-en-tecnologias-del-lenguaje.html
9. *Language & Communication Technologies: European Masters Program*. LCT consortium. https://lct-master.org/
10. *Language Science and Technology (M.Sc.)*. Saarland University. https://www.uni-saarland.de/en/study/programmes/master/lst.html
11. *UKRI CDT in Natural Language Processing: Programme*. School of Informatics, University of Edinburgh. https://informatics.ed.ac.uk/ukri-cdt-in-natural-language-processing/programme
12. *Centre for Doctoral Training in Designing Responsible Natural Language Processing, PhD with Integrated Study*. University of Edinburgh. https://study.ed.ac.uk/programmes/postgraduate-research/1115-centre-for-doctoral-training-in-designing-responsible-natural
13. *PhD & Postdoc Program Details*. ELLIS. https://ellis.eu/research/phd-postdoc/phd-postdoc-program-details
14. *Guidelines for the PhD Admission Process*. ELLIS. https://ellis.eu/research/phd-postdoc/guidelines-phd-admission-process
15. *Computer and Information Research Scientists*, Occupational Outlook Handbook. U.S. Bureau of Labor Statistics. https://www.bls.gov/ooh/computer-and-information-technology/computer-and-information-research-scientists.htm
16. *Education, The 2026 AI Index Report*. Stanford Institute for Human-Centered AI (HAI). https://hai.stanford.edu/ai-index/2026-ai-index-report/education
17. *LLM Course, Chapter 1: Introduction*. Hugging Face. https://huggingface.co/learn/llm-course/chapter1/1
18. *Transformers documentation*. Hugging Face. https://huggingface.co/docs/transformers/index
19. *Responsible NLP Research checklist*. ACL Rolling Review. https://aclrollingreview.org/responsibleNLPresearch/
20. R. Dror, G. Baumer, S. Shlomov and R. Reichart, "The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing", *Proceedings of ACL 2018*, pages 1383-1392. ACL Anthology. https://aclanthology.org/P18-1128/ (PDF: https://aclanthology.org/P18-1128.pdf)
21. E. M. Bender and B. Friedman, "Data Statements for Natural Language Processing: Toward Mitigating System Bias and Enabling Better Science", *Transactions of the Association for Computational Linguistics*, volume 6 (2018), pages 587-604. ACL Anthology. https://aclanthology.org/Q18-1041/ (PDF: https://aclanthology.org/Q18-1041.pdf)
22. J. Opitz, S. Wein and N. Schneider, "Natural Language Processing RELIES on Linguistics", *Computational Linguistics*, volume 51, issue 3 (2025), pages 1009-1032. ACL Anthology. https://aclanthology.org/2025.cl-3.9/
23. J. Michael and ten co-authors, "What Do NLP Researchers Believe? Results of the NLP Community Metasurvey", *Proceedings of ACL 2023*, pages 16334-16368. ACL Anthology. https://aclanthology.org/2023.acl-long.903/
24. *Universal Dependencies* (home page, release 2.19 of 15 November 2026). Universal Dependencies project. https://universaldependencies.org/
25. *ACL Anthology* (home page). Association for Computational Linguistics. https://aclanthology.org/
