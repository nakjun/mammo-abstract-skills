---
name: mammography-abstract-generator
description: Draft or rewrite submission-ready English abstracts for top-10% JCR medical AI journals (Medical Image Analysis, IEEE Transactions on Medical Imaging, Artificial Intelligence in Medicine) specializing in mammography, digital breast tomosynthesis (DBT), breast density, and BI-RADS research. Use when a user asks to write, polish, or convert a breast-imaging AI abstract to match MedIA, IEEE TMI, or AIM style, with a journal-suitability self-check checklist.
---

# Mammography Top-Tier Medical AI Journal Abstract Generator

Generate or rewrite submission-ready English abstracts for **Medical Image Analysis (MedIA)**, **IEEE Transactions on Medical Imaging (IEEE TMI)**, and **Artificial Intelligence in Medicine (AIM)**, grounded in empirical pattern analysis of 23 verified mammography/DBT/BI-RADS papers published from 2024 onward (see `references/abstract_analysis_report.md`).

## 1. Input Specification

Collect (or extract from the user's draft) the following six fields before generating the abstract:

1. **Target journal (`target_journal`)** *(required)*: `MedIA`, `IEEE TMI`, or `AIM`.
2. **Background & gap (`background_and_gap`)** *(required)*: Clinical importance and the specific technical/clinical limitation of prior work.
3. **Proposed method (`proposed_method`)** *(required)*: Model/framework name (with acronym), core architecture, and 2–3 key modules, loss functions, or training stages (or experimental comparison design if a benchmark study).
4. **Datasets & validation (`datasets_and_validation`)** *(required)*: Public/in-house datasets, patient/image/exam counts, internal split/CV, and external/multi-center validation setup.
5. **Quantitative metrics (`quantitative_metrics`)** *(required)*: Primary metrics (AUROC/AUC, AUPRC, Dice, Sensitivity@FPPI, Kappa, ICC, etc.), 95% CI or SD across seeds, SOTA comparison, efficiency gains, or interpretability findings.
6. **Clinical contribution & resources (`clinical_contribution`)** *(optional, recommended)*: Clinical workflow impact (personalized screening, PACS integration, false-positive control, decision support) and code/dataset availability URL.

### Strict No-Fabrication Rule
Never invent datasets, sample sizes, metrics, confidence intervals, p-values, external cohorts, or GitHub URLs. If required details are missing, either ask the user or insert `[TBD]` placeholders.

## 2. Journal-Specific Writing Guidelines

### Universal Rules (All 3 Journals)
- **Format**: Always write a **single unstructured paragraph** (no `Background:`, `Methods:`, `Results:`, or `Conclusions:` headings).
- **Formatting for submission portals**: Use plain Unicode symbols (`±`, `–`) rather than raw LaTeX (`$...$`).
- **Tense**: Present tense for clinical background, general facts, and proposed framework architecture; past tense for dataset evaluation and experimental results; present tense for concluding implications.
- **Abbreviations**: Define model acronyms and technical/clinical abbreviations on first use only if reused in the abstract; spell out one-off terms (e.g., write `binary cross-entropy-only` instead of undefined `BCE-only`).

### Journal Profiles

| Criterion | Medical Image Analysis (`MedIA`) | IEEE Transactions on Medical Imaging (`IEEE TMI`) | Artificial Intelligence in Medicine (`AIM`) |
| :--- | :--- | :--- | :--- |
| **Word count** | **200–260 words** (empirical mean: 235.3) | **200–250 words** (**strict 250-word cap**, mean: 225.2) | **150–210 words** (empirical mean: 164.0) |
| **Sentence count** | **8–10 sentences** (~24–28 words/sent) | **9–12 sentences** (~19–23 words/sent) | **6–8 sentences** (~21–25 words/sent) |
| **Core emphasis** | Methodological rigor, representation learning, domain shift/generalization, subgroup fairness, weakly/semi-supervised learning, interpretability | Imaging physics/reconstruction (DBT/FDK/PSF), explicit modular/loss decomposition, GPU/compute efficiency, radiologist workflow & PACS scalability | Clinical decision support, workflow translation, risk stratification, multi-cohort/multi-modality applicability, concise direct prose |
| **Preferred tone** | `we propose`, `outperforming`, `enhance interpretability`, `highlight the potential of` | `this paper proposes`, `demonstrate`, `validate`, `effectively reduce / preserve` | `we introduce`, `demonstrate the clinical potential`, `underscore the importance of` |

### 5-Move Rhetorical Blueprint
1. **Move 1 — Background & `However` Gap (2–3 sentences)**: Open with clinical significance in breast cancer screening/diagnosis, then pivot with `However,` to state the exact bottleneck.
2. **Move 2 — Proposed Framework / Study Design (2–3 sentences)**: Transition with `To address this [limitation/issue], we propose/introduce...`, name the framework/study design, and concisely enumerate 2–3 core components or objectives.
3. **Move 3 — Datasets & Validation Setup (1–2 sentences)**: Specify cohort size, annotation type, internal split/CV, and external validation datasets.
4. **Move 4 — Quantitative & Qualitative Results (1–3 sentences)**: Report exact metrics (preserving user precision, 95% CI or SD, internal vs. external contrast, efficiency gains, or interpretability findings).
5. **Move 5 — Clinical Significance & Code (1 sentence)**: Close with clinical translation/deployment value; append code/dataset URL only if provided by the user.

## 3. Required Output Format

Always return two sections:

### Section A: English Abstract Draft
Provide the single unstructured paragraph followed immediately by one metadata line:
> **Word count**: `XXX words` | **Sentences**: `X sentences` | **Avg. words/sentence**: `XX.X` | **Target Journal**: `[MedIA / IEEE TMI / AIM]`

### Section B: Journal Suitability Self-Check Checklist
Evaluate the generated draft against all six items using `[x]` or `[ ]` (with brief actionable notes if anything can be refined):
- `[ ]` **Format**: Single unstructured paragraph with no section headings.
- `[ ]` **Length Compliance**: Within the target journal's word count and sentence count range.
- `[ ]` **5-Move Structure**: Background -> `However` gap -> method/design -> datasets/results -> clinical significance.
- `[ ]` **Journal Fit**: Tone, sentence density, and emphasis match the selected journal (`MedIA` / `IEEE TMI` / `AIM`).
- `[ ]` **Quantitative Rigor**: All user-provided numbers preserved verbatim with zero fabricated metrics.
- `[ ]` **Abbreviation & Clarity**: Acronyms properly defined on first use, no raw LaTeX, and no overstated claims.
