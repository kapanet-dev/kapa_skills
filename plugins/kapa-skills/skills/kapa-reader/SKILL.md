---
name: kapa-reader
description: KAPA 감정평가 스킬·관계법령·실무기준 원문을 이 플러그인 판에 고정된 위치에서 읽는 입구와 Claude MCP 준비 상태 확인
---

# kapa-reader — KAPA 원문 읽기 입구

비공식 도구다. 한국산업인력공단(Q-Net)·국토교통부·한국감정평가사협회와 무관하며 공식 정답·법령 해석·감정평가 결과를 보증하지 않는다.

## 언제 읽나

- 감정평가 실무(일반·보상·담보·경매 평가), 감정평가서 검토, 관계법령·「감정평가 실무기준」 조항 질의, 감정평가사 시험 학습에서 근거 원문을 찾을 때.

## 읽는 방법

이 플러그인 판(`plugin-v0.1.0`)에 고정된 원문을 읽는다. 움직이는 기본 브랜치 대신 아래 주소를 쓴다.

1. 읽기 규칙을 먼저 따른다: [skill-reading-rules](https://github.com/kapanet-dev/kapa_skills/blob/plugin-v0.1.0/rules/skill-reading-rules/SKILL.md). 원문 확인, 인용 형식, 규범 우선순위, 판본 규칙이 여기에만 있다.
2. 저장소 입구에서 작업 갈래를 고른다: [00-kapa-start](https://github.com/kapanet-dev/kapa_skills/blob/plugin-v0.1.0/00-kapa-start/SKILL.md).
   - 실무기준: [00-practice-standards-start](https://github.com/kapanet-dev/kapa_skills/blob/plugin-v0.1.0/appraisal-practice-standards/00-practice-standards-start/SKILL.md)
   - 관계법령: [00-laws-start](https://github.com/kapanet-dev/kapa_skills/blob/plugin-v0.1.0/laws/00-laws-start/SKILL.md)
3. 판단하거나 인용하기 전에 해당 스킬 폴더의 `source.md` 원문을 확인한다. 찾지 못한 원문과 확인하지 못한 판본은 그대로 보고한다.

## Claude Code의 kapa MCP

- Claude Code 플러그인에는 로컬 `kapa` MCP 서버 하나(`plugin:kapa:kapa`)가 있다. Codex 플러그인에는 MCP 서버가 없으며 위 원문 주소로 읽는다.
- 먼저 `kapa_setup_status` 도구로 준비 상태를 확인한다. `setup_required`이면 KAPA 조회 도구는 열리지 않는다. 결과의 이유를 사용자에게 그대로 전하고 다른 경로의 서버로 대신하지 않는다.
- 플러그인 설치와 자료 준비는 별개다. 시험 자료·스킬·지식 원본은 사용자가 판본·크기·저장 위치를 보고 따로 동의하기 전에는 내려받지 않는다.
- 검색 결과나 준비 상태는 법적 검증이 아니다. 원문과 공식 자료로 확인한다.
