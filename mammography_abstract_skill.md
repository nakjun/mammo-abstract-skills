---
name: mammography-abstract-generator
description: Generates submission-ready English abstracts for top-10% JCR medical AI journals (Medical Image Analysis, IEEE Transactions on Medical Imaging, Artificial Intelligence in Medicine) specializing in mammography, digital breast tomosynthesis (DBT), breast density, and BI-RADS research, accompanied by a journal-suitability self-check checklist.
---

# Mammography Top-Tier Medical AI Journal Abstract Generation Skill

이 스킬은 2024년 이후 **Medical Image Analysis (MedIA)**, **IEEE Transactions on Medical Imaging (IEEE TMI)**, **Artificial Intelligence in Medicine (AIM)**에 실제 게재된 맘모그래피/유방영상 AI 논문 23편의 초록 패턴 실증 분석([abstract_analysis_report.md](./abstract_analysis_report.md))을 기반으로 설계되었습니다.

---

## 1. 입력 명세 (Input Specification)

초록을 생성하기 전, 사용자로부터 아래 6개 핵심 연구 정보를 입력받습니다. 필수 항목이 누락된 경우, 임의로 수치나 데이터셋을 창작하지 말고 사용자에게 보완 입력을 요청하거나 `[TBD]` 플레이스홀더로 명시해야 합니다.

| 항목 | 필수 여부 | 상세 입력 내용 | 입력 예시 |
| :--- | :---: | :--- | :--- |
| **1. 타겟 저널 (`target_journal`)** | 필수 | `MedIA`, `IEEE TMI`, `AIM` 중 택 1 | `IEEE TMI` |
| **2. 연구 배경 및 문제점 (`background_and_gap`)** | 필수 | 임상적 중요성과 기존 방법의 명확한 기술적/임상적 한계(Gap) | 전영역 맘모그램 분류에서 ROI 어노테이션 비용이 높고, 기존 멀티뷰 모델은 좌우·CC/MLO 간 상호작용을 충분히 반영하지 못함 |
| **3. 제안 모델 및 방법론 (`proposed_method`)** | 필수 | 모델명(약어 포함), 핵심 아키텍처, 2~3개의 주요 모듈/손실함수/학습 전략 | `MV-AsymNet`: (1) CC-MLO 동측 정렬 모듈, (2) 좌우 유방 대칭성 비교 어텐션, (3) 약지도 환자 단위 학습 손실 |
| **4. 사용 데이터셋 및 검증 설계 (`datasets_and_validation`)** | 필수 | 공개/자체 데이터셋명, 환자·영상 수, 내부/외부·다기관 검증 여부 | EMBED(8,500명) 학습 및 내부 검증, CSAW(5,200명) 및 국내 다기관 코호트(1,200명) 외부 검증 |
| **5. 주요 정량 지표 (`quantitative_metrics`)** | 필수 | 핵심 성능 수치(AUC, Sensitivity@FPPI, Kappa, ICC 등), 95% CI, SOTA 대비 개선폭, 연산/메모리 절감률, 해석가능성 결과 | 외부 검증 AUC 0.892 (95% CI: 0.871–0.913), SOTA 대비 +0.034 향상, GPU 메모리 68% 절감 |
| **6. 임상적 기여 및 자원 공개 (`clinical_contribution`)** | 선택(권장) | 임상 워크플로(맞춤형 검진, 판독 보조, PACS 연동 등) 적용 가치, 코드/데이터 공개 URL 여부 | 판독의 위양성 감소 및 맞춤형 검진 주기 설정 지원; GitHub 코드 공개 예정 |

> **엄격한 사실성 원칙 (No Fabrication Rule)**: 사용자가 제공하지 않은 데이터셋 규모, AUC/CI 수치, p-value, 외부 검증 여부, GitHub 링크를 절대 임의로 생성하지 않습니다.

---

## 2. 저널별 작성 가이드라인 (Writing Guidelines)

### 2.1 공통 형식 규칙
* **단일 비구조화 문단 (Unstructured Single Paragraph)**: 3개 저널 모두 `Background:`, `Methods:`, `Results:`, `Conclusions:` 같은 소제목 없이 **1개의 연속된 영문 문단**으로 작성합니다. (실증 데이터 23/23편 100% 준수)
* **시제 규칙**:
  * 배경·일반적 사실 및 제안 모델 구조 설명: **현재 시제** (`is`, `propose`, `integrates`, `consists of`)
  * 실험 수행 및 특정 코호트 검증 결과: **과거 시제** (`evaluated`, `achieved`, `demonstrated`) 또는 결과 해석 시 현재 시제 (`outperforms`, `highlight`)
* **약어 규칙**: 모델명과 임상/기술 약어(예: `digital breast tomosynthesis (DBT)`, `craniocaudal (CC)`, `mediolateral oblique (MLO)`, `region of interest (ROI)`)는 초록 내 최초 등장 시 풀네임과 함께 정의합니다. (단, 1회만 등장하는 용어는 불필요한 약어 정의 지양)

### 2.2 저널별 분량·문장 밀도·성향 맞춤 규칙

| 항목 | Medical Image Analysis (MedIA) | IEEE Transactions on Medical Imaging (IEEE TMI) | Artificial Intelligence in Medicine (AIM) |
| :--- | :--- | :--- | :--- |
| **권장 단어 수** | **200 – 260 words** (실증 평균 235.3, 중앙값 216) | **200 – 250 words** (**250단어 엄격 상한**, 실증 평균 225.2) | **150 – 210 words** (실증 평균 164.0) |
| **권장 문장 수** | **8 – 10 sentences** (문장당 ~24–28단어, 고밀도 복합문 허용) | **9 – 12 sentences** (문장당 ~19–23단어, 명료하고 간결한 공학 문체) | **6 – 8 sentences** (문장당 ~21–25단어, 직관적이고 군더더기 없는 문체) |
| **핵심 강조 축** | 방법론적 독창성, 표현학습(representation), 도메인 일반화/공정성(domain shift, subgroup disparity), 약지도/종단적 리스크 모델링, 해석가능성 | 시스템/영상 물리·기하학(FDK, DBT 재구성), 명확한 모듈/손실함수 분해, 연산/GPU 메모리 효율, 판독의 워크플로 모사 및 PACS 확장성 | 임상 의사결정 지원, 위험 계층화(risk stratification), 다중 질환·다중 모달리티 확장성, 임상 번역(clinical translation) 가치 |
| **선호 동사/어조** | `we propose`, `outperforming`, `enhance interpretability`, `highlight the potential of` | `this paper proposes`, `demonstrate`, `validate`, `effectively reduce / preserve` | `this paper introduces`, `demonstrates promising results`, `extend the value of routine scans` |

### 2.3 5-Move 표준 문장 구성 규칙 (Sentence Construction Blueprint)

아래 5단계 흐름에 따라 문장을 배치합니다.

1. **Move 1 — 배경 및 한계점 전환 (2~3문장)**
   * *1문장*: 유방암 검진/진단(또는 해당 영상 기술)의 임상적 중요성 또는 최신 AI의 잠재력 제시.
   * *2문장*: **`However,`** 로 시작하여 기존 방법의 핵심 병목(어노테이션 부담, 도메인 시프트, 저유병률, 3D 연산량, 멀티뷰 미반영, 치밀유방 마스킹 등)을 정확히 타격.
2. **Move 2 — 제안 방법론 및 핵심 구성요소 (2~4문장)**
   * *도입*: `To address this limitation, we propose [Full Name] ([ACRONYM]), a novel [end-to-end / multi-view / ...] framework that ...`
   * *구체화*: 핵심 구성을 **2~3개의 명확한 모듈, 단계(stages), 또는 손실 함수**로 분해하여 서술 (`Specifically, ... integrates ... through three components: (1) ..., (2) ..., and (3) ...` 또는 `revolves around two key modules: ...`).
3. **Move 3 — 데이터셋 및 검증 설계 (1~2문장)**
   * 공개 벤치마크(`EMBED`, `CSAW`, `CBIS-DDSM`, `INbreast`, `BCS-DBT` 등)와 자체/다기관 코호트를 명시하고, 환자/영상 수 및 내부·외부 검증 구분을 기재.
4. **Move 4 — 정량적·정성적 성과 보고 (1~2문장)**
   * **구체적 수치 보고 우선**: 핵심 지표(AUC, Kappa, ICC, Sensitivity@FPPI 등)를 **소수점 3자리(예: 0.892)**와 **95% CI**로 제시하고, 내부 vs. 외부 검증 수치를 구분.
   * 연산 효율(GPU 메모리/FLOPs 절감 %)이나 하위집단 공정성/어텐션 시각화 기반 해석가능성 결과를 1문장으로 보강.
   * 다중 태스크·다중 백본 실험으로 단일 수치 압축이 어려운 경우 `consistently outperforms state-of-the-art methods across ...` 형태로 일관된 우위를 요약.
5. **Move 5 — 임상적 의의 및 자원 공개 (1문장)**
   * `These results highlight the potential of [ACRONYM] to support personalized breast cancer screening / clinical decision-making.`
   * 코드/데이터셋 공개 계획이 입력된 경우 마지막 문장에 `The code is available at [URL].` 추가.

---

## 3. 출력 형식 (Output Format)

스킬 실행 시 반드시 아래 **2개 섹션**으로 구성된 응답을 출력합니다.

### 섹션 A: 영문 초록 초안 (English Abstract Draft)
* 타겟 저널 규정에 맞춘 **단일 비구조화 문단** 영문 초록 전문.
* 초록 직후 메타 요약 1줄 표기:
  > **Word count**: `XXX words` | **Sentences**: `X sentences` | **Avg. words/sentence**: `XX.X` | **Target Journal**: `[MedIA / IEEE TMI / AIM]`

### 섹션 B: 저널 적합성 자가 점검 체크리스트 (Journal Suitability Self-Check Checklist)
생성된 초록을 아래 항목에 대해 자동 검증하고 `[x]` 또는 `[ ]`(개선 제안 포함)로 보고합니다.

```markdown
### Journal Suitability Self-Check Checklist ([Target Journal])
- [ ] **Format**: 소제목 없는 단일 비구조화 문단(Unstructured single paragraph)으로 작성되었는가?
- [ ] **Length Compliance**: 타겟 저널 권장 단어 수 및 문장 수 범위(MedIA: 200–260w / 8–10s, IEEE TMI: ≤250w / 9–12s, AIM: 150–210w / 6–8s)를 준수하였는가?
- [ ] **5-Move Structure**: 배경→한계(`However`)→제안 모델(약어+핵심 모듈)→데이터셋/검증→정량 성과→임상 의의의 5단계가 빠짐없이 연결되었는가?
- [ ] **Journal Fit**: 타겟 저널의 고유 성향(MedIA: 일반화·표현학습·해석성 / IEEE TMI: 공학적 모듈·물리·연산 효율 / AIM: 임상 의사결정·범용 확장성)이 문체와 강조점에 반영되었는가?
- [ ] **Quantitative Rigor**: 입력된 정량 지표(AUC, 95% CI, 외부 검증, SOTA 대비 개선폭, 효율 절감률 등)가 왜곡이나 창작 없이 정확히 기재되었는가?
- [ ] **Abbreviation & Clarity**: 모델 약어 및 핵심 의학/공학 용어가 최초 등장 시 정확히 정의되었으며, 모호한 과장 표현이 배제되었는가?
```
