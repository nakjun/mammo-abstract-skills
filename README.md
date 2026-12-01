# Mammography Abstract Generator Skill (MedIA · IEEE TMI · AIM)

JCR 상위 10% 의료 AI 저널 3종(**Medical Image Analysis**, **IEEE Transactions on Medical Imaging**, **Artificial Intelligence in Medicine**)에 2024년 이후 실제 게재된 유방영상(Mammography / DBT / Breast Density / BI-RADS) 논문 초록을 실증 분석하고, 그 패턴을 반영해 **OpenAI Codex 및 Agent Skills 호환 도구에서 바로 사용할 수 있도록 패키징한 초록 작성·리라이팅 스킬 리포지토리**입니다.

---

## 주요 특징

- **실제 학술 DB 기반 설계**: PubMed E-utilities API 및 OpenAlex API로 검증된 2024년 이후 실제 논문 **23편**(MedIA 10편, IEEE TMI 11편, AIM 2편)의 초록 전문을 통계·정성 분석해 규칙을 도출했습니다.
- **저널별 문체·분량 최적화**: 각 저널의 평균 단어 수, 문장 밀도, 핵심 강조점(일반화·공정성 vs. 영상 물리·모듈·효율 vs. 임상 번역)을 반영합니다.
- **5-Move 표준 구조 + 엄격한 사실성 원칙**: `배경 → However 한계 → 제안 모델/설계 → 데이터셋·정량 결과 → 임상적 의의` 구조를 따르며, 사용자가 제공하지 않은 수치나 데이터셋을 임의로 생성하지 않습니다.
- **자가 점검 체크리스트 자동 출력**: 영문 초록 초안과 함께 단어/문장 수 메타데이터 및 6개 항목 저널 적합성 체크리스트를 함께 제공합니다.

---

## 저널별 핵심 스타일 요약

| 대상 저널 | 권장 단어 수 | 권장 문장 수 | 형식 | 핵심 강조 포인트 |
| :--- | :---: | :---: | :---: | :--- |
| **Medical Image Analysis (MedIA)** | 200–260 words | 8–10 sentences | 단일 비구조화 문단 | 표현학습, 도메인 일반화, 하위집단 공정성, 약지도/종단적 리스크 모델링, 해석가능성 |
| **IEEE Transactions on Medical Imaging (IEEE TMI)** | 200–250 words *(250단어 엄격 상한)* | 9–12 sentences | 단일 비구조화 문단 | 영상 물리·재구성 기하학, 명확한 모듈·손실함수 분해, GPU/연산 효율, PACS 확장성 |
| **Artificial Intelligence in Medicine (AIM)** | 150–210 words | 6–8 sentences | 단일 비구조화 문단 | 임상 의사결정 지원, 위험 계층화, 간결한 직관적 서술, 임상 워크플로 번역 가치 |

---

## 리포지토리 구조

```text
.
├── .agents/skills/mammography-abstract-generator/   # Codex / Agent Skills 공식 배포 패키지
│   ├── SKILL.md                                     # 스킬 본체 (YAML frontmatter + 작성 규칙 + 체크리스트)
│   ├── agents/openai.yaml                           # Codex UI 메타데이터
│   └── references/abstract_analysis_report.md       # 23편 실증 분석 근거 보고서
├── collect_mammography_papers.py                    # PubMed + OpenAlex 논문 수집 스크립트
├── analyze_abstracts.py                             # 수집 초록 통계·패턴 분석 스크립트
├── mammography_papers_2024_present.csv              # 실제 수집된 논문 23편 메타데이터 및 초록
├── abstract_analysis_report.md                      # 2단계 초록 패턴 분석 보고서
└── mammography_abstract_skill.md                    # 독립 문서형 스킬 원본
```

---

## Codex에서 설치 및 사용하는 방법

### 1. 이 리포지토리 안에서 바로 사용하기
`.agents/skills/mammography-abstract-generator/` 경로가 이미 Codex의 프로젝트 스킬 규격에 맞춰 구성되어 있습니다. 이 리포지토리를 clone한 뒤 해당 디렉터리에서 Codex를 실행하면 자동으로 스킬을 인식합니다.

### 2. 내 컴퓨터의 모든 프로젝트에서 전역(Global)으로 사용하기

**Windows (PowerShell):**
```powershell
git clone https://github.com/nakjun/mammo-abstract-skills.git
Copy-Item -Recurse -Force "mammo-abstract-skills\.agents\skills\mammography-abstract-generator" "$HOME\.agents\skills\mammography-abstract-generator"
```

**macOS / Linux:**
```bash
git clone https://github.com/nakjun/mammo-abstract-skills.git
mkdir -p ~/.agents/skills
cp -R mammo-abstract-skills/.agents/skills/mammography-abstract-generator ~/.agents/skills/
```
*(구버전 Codex 경로를 사용하는 경우 `.agents/skills` 대신 `.codex/skills`에 복사하세요.)*

### 3. 사용(호출) 예시

* **명시적 스킬 호출**:
  ```text
  $mammography-abstract-generator
  아래 초록을 AIM 투고 스타일로 변환하고 저널 적합성 체크리스트도 같이 출력해줘.
  <초록 원문 또는 연구 정보>
  ```
* **자연어 자동 호출**:
  ```text
  내 유방촬영(mammography) 논문 초록을 IEEE TMI 250단어 이내 규정에 맞춰 다듬어줘.
  ```

---

## 데이터 수집 및 분석 재현 방법

Python 3.10 이상(표준 라이브러리만 사용, 추가 패키지 설치 불필요)에서 아래 순서로 최신 논문을 다시 수집·분석할 수 있습니다.

```bash
# 1. PubMed + OpenAlex API로 2024년 이후 논문 수집
python collect_mammography_papers.py

# 2. 수집된 CSV 기반 단어/문장 수 및 핵심 학술 표현 통계 출력
python analyze_abstracts.py
```

---

## 참고 사항
- 수집된 논문 데이터는 PubMed E-utilities 및 OpenAlex API의 공개 메타데이터/초록을 기준으로 하며, 저널별 최신 출판 현황에 따라 재실행 시 편수가 늘어날 수 있습니다.
- `AIM` 저널의 경우 2024년 이후 맘모그래피 관련 표본 수가 소규모(n=2)이므로, 세부 수치는 투고 시점의 최신 [Author Guidelines](https://www.sciencedirect.com/journal/artificial-intelligence-in-medicine)와 함께 확인하는 것을 권장합니다.
