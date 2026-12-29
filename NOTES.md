# 작업 메모

다른 세션이나 다른 컴퓨터에서 이 저장소를 받아 작업을 이어 갈 때 먼저 읽는 메모이다.

## 목적과 원칙

- 영문 논문 원고를 전문 교정자가 손본 것처럼 자연스럽게 다듬는(humanize) Claude skill이다. 목적은 humanize이고, 잘못 읽히는 문장을 막는 규칙은 부수적인 내용이다.
- 규칙 대부분은 전문 교정자가 고친 원고 한 편을 초안과 문장별로 대조한 결과이다. AI 상투 표현 규칙(규칙 6의 일부, `references/ai-phrasing.md` 2~11절)은 일반 지식에서 나왔다.
- 예문은 모두 가상의 박물관 진열장 연구로 짓는다. 실제 논문의 문장, 수치, 주제어를 넣지 않는다. 커밋 메시지와 이슈에도 적지 않는다.
- AI 사용을 숨기거나 AI 사용 고지문을 약하게 바꾸는 기능은 넣지 않는다. AI 탐지기의 결과를 보장한다고 적지 않는다.
- 이름은 저장소와 skill 모두 `manuscript-humanizer`이다. skill 이름에는 밑줄을 쓸 수 없다.

## 받아서 쓰기

```
git clone https://github.com/ForestGeoAI/manuscript-humanizer.git
```

`skills/manuscript-humanizer` 폴더를 `~/.claude/skills/`(모든 프로젝트) 또는 `.claude/skills/`(한 프로젝트)에 복사한다. 그다음 "이 고찰을 투고용으로 humanize 해줘"처럼 요청한다.

## 확인한 것 (2026-12-29)

- skill 형식 검사를 통과했고 점검 스크립트가 작동한다.
- 시험 과제 3개 가운데 2개(`humanizes-staged-paragraph`, `revises-compressed-paragraphs`)를 한 번씩 실행하였다. 두 결과 모두 수치와 인용이 그대로였고 상투 표현과 긴 줄표가 없어졌다. 첫 과제는 26% 짧아졌고 둘째 과제는 18% 길어졌다.
- 이 실행에서 드러난 지침끼리의 모순(길이 기준, 빈 문장을 지워도 되는지)은 `SKILL.md`에서 고쳤다. 고친 뒤 다시 실행하지는 않았다.
- 점검 스크립트의 오류를 고치고(번호 붙은 참고문헌 제목, Word의 옮긴 문장과 콘텐츠 컨트롤, 놓치던 분사구문, 글자 그대로의 landscape) 원문과 수정문을 대조하는 `compare_facts.py`를 더하였다. 테스트는 저장소 맨 위에서 `python -m unittest discover tests`로 실행한다.
- METASCI(https://github.com/kkhgeo/METASCI)를 읽고 아이디어만 참고해 세 가지를 새로 썼다. 그림·표 번호, 인용의 횟수와 순서, 지수의 대조(`compare_facts.py`), 의미 대조 단계(`SKILL.md` 6단계), 상투 표현 추가(R19~R21)이다. 문구와 코드는 옮기지 않았다.
- METASCI에서 넣지 않기로 한 것: 문장 길이를 일부러 들쭉날쭉하게 만들기, clearly나 surprisingly 같은 말 넣기, 표현 은행으로 바꾸기, 변경률로 수정본을 버리기.
- 영문 대조에 정도(some, in part), 상관(associated with), 인과(resulted from) 표현의 개수 비교를 더하였다. 점검 스크립트에서는 뜻을 바꿀 수 있는 "able to → could" 제안과 Surprisingly 지적을 뺐다.
- 맨체스터대 Academic Phrasebank의 문구는 재배포 허락을 확인하지 못했으므로 이 저장소에 넣지 않는다.

## 할 일

- [ ] **시험 과제를 새 문장으로 바꾸기.** 과제 문장 일부가 `references/`의 예문과 같아서, 결과가 좋아도 규칙이 통하는지 예문을 옮긴 것인지 구별되지 않는다. 박물관이 아닌 다른 가상 주제가 좋다.
- [ ] `revises-compressed-paragraphs` 과제의 앞뒤가 맞지 않는 곳 고치기. 겨울에는 9개를 모두 찾았다고 하면서 C29는 모든 계절에 놓쳤다고 적혀 있다.
- [ ] `translates-korean-paragraph` 과제 실행하기.
- [ ] skill을 쓰지 않은 결과와 비교하기.
- [ ] 작은 수의 표기 통일하기. `SKILL.md`는 "5 of the 22 readings"처럼 숫자로 쓰는데 `before-after.md`에는 "three, five, and nine"이 있다.
- [ ] 강조의 does를 `SKILL.md` 규칙에도 넣기. 지금은 점검 스크립트에만 있다.
- [ ] 예문을 원어민에게 검토받기.
- [ ] 라이선스 정하기. 없으면 다른 사람이 가져다 쓰기 어렵다.
