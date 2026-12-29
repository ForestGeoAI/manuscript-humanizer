# manuscript-humanizer

A Claude skill that edits journal manuscripts the way a professional language editor does.

It helps Claude draft, translate (Korean to English), and revise academic English so that the text uses complete sentences and a natural rhythm, avoids stock AI phrasing, and keeps every number, citation, and claim.

## What it changes

| Pattern | Draft | Humanized |
|---|---|---|
| Colon reveal | Sealing is no guarantee: in the north wing, sealed cases drifted by 6%. | Sealing does not guarantee a stable climate; in the north wing, the sealed cases drifted by 6%. |
| Punchy topic sentence | Two problems remain. | However, previous studies leave two problems unresolved. |
| Missing words | Lid type changed readings in two cases, both near outside wall. | The lid type changed the readings in two cases, both near the outside wall. |
| Contrast ending | Agreement between the loggers shows consistency, not accuracy. | Agreement between the loggers shows only that they are consistent. |
| Stock phrase | It is important to note that two loggers failed in winter. | Two loggers failed in winter. |

## Where the rules come from

- **A professional edit.** Most rules come from one manuscript that a professional editor revised, compared with its draft sentence by sentence.
- **Misreadings.** In more than fifty places, the edit changed the meaning or broke the grammar, almost always where the draft was compressed. The skill lists these constructions with safe rewrites, because a natural sentence should also have only one possible reading.
- **Checks on meaning.** The checks on claim strength, callouts, and repeated citations were prompted by reading [METASCI](https://github.com/kkhgeo/METASCI), a collection of research-writing skills. The wording and the code here are our own.
- **Stock AI phrasing.** This part comes from general knowledge of AI-written text. For a much longer list, see Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing).

All example sentences, studies, numbers, and citations are invented.

## Contents

```
skills/manuscript-humanizer/
├── SKILL.md                     ten rules, section notes, Korean-to-English notes
├── references/
│   ├── before-after.md          paired examples of conventional edits
│   ├── ai-phrasing.md           staged and stock phrasing, and when to keep it
│   └── misreadings.md           constructions that are easily misread, with safe rewrites
├── scripts/
│   ├── check_style.py           style checker for .md, .txt, and .docx
│   └── compare_facts.py         compares numbers, units, and citations before and after an edit
└── evals/                       three test cases
```

## Install

For Claude Code, copy the folder `skills/manuscript-humanizer` into `~/.claude/skills/` (all projects) or `.claude/skills/` (one project). In the Claude app, zip the same folder and upload it where you manage your skills.

Then ask for what you need, for example:

- "Humanize this discussion section for submission."
- "이 국문 문단을 영문 논문의 방법 문단으로 자연스럽게 옮겨줘."

## Use the scripts on their own

Both scripts need Python 3 and no other packages. They read files and never change them.

```
python skills/manuscript-humanizer/scripts/check_style.py manuscript.docx
```

Look at each flagged sentence before you change it, because many flagged sentences are fine as they are. The checker does not detect missing articles, ambiguous terms, or changes in meaning, and it is not an AI detector.

To check that an edit or a translation kept the facts, compare the two versions:

```
python skills/manuscript-humanizer/scripts/compare_facts.py source.docx revised.docx
```

It lists numbers, units, labels such as C04, and citations that are missing, new, or changed, and it warns when values appear in a different order. The source may be Korean, although number words such as 두 or 세 are not read. A listed difference is not always an error, and an empty list does not prove that the meaning is unchanged.

## Limits

- The rules come mainly from one manuscript and one editor, and they follow American usage by default. The guide of your target journal takes priority.
- The skill is for readability. It does not hide how a text was produced, and it makes no promise about the result of any AI detector. If you used AI to write a manuscript, declare it as your journal requires.

## 한국어 안내

영문 논문 원고를 전문 교정자가 손본 것처럼 자연스럽게 다듬는 Claude skill입니다. 영문 원고를 새로 쓰거나, 국문을 영문으로 옮기거나, 딱딱하고 AI가 쓴 것처럼 들리는 문장을 고칠 때 사용합니다.

- **규칙.** 전문 교정자가 고친 원고 한 편을 초안과 문장별로 대조하여 정리했고, AI 글에 흔한 상투 표현을 다루는 규칙을 더했습니다.
- **예문.** 모두 새로 지은 가상의 연구이며, 수치와 인용도 실제가 아닙니다.
- **설치.** `skills/manuscript-humanizer` 폴더를 `~/.claude/skills/`에 복사하면 됩니다.
- **수치 대조.** `scripts/compare_facts.py`에 원문과 수정문을 차례로 주면 빠지거나 바뀐 수치, 단위, 인용을 알려 줍니다. 국문 원문도 비교할 수 있습니다.
- **한계.** 투고할 학술지의 지침이 이 규칙보다 우선합니다. AI 사용을 숨기는 용도가 아니며, AI 탐지기의 결과를 보장하지 않습니다. 원고 작성에 AI를 썼다면 학술지 규정에 따라 밝혀야 합니다.
