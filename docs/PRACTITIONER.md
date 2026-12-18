<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# 감정평가 실무자 시작 안내

**설치 없이 읽기:** [GitHub 저장소](https://github.com/kapanet-dev/kapa_skills) 또는 [GitHub Pages](https://kapanet-dev.github.io/kapa_skills/)에서 아래 스킬과 원문을 열 수 있다. 두 컬렉션의 전체 지도는 [저장소 입구](../00-kapa-start/SKILL.md)를 참고한다.

[토지 목적별 비교 파일럿](comparisons/land.md)에서 같은 필지의 일반·보상·담보·경매 경로와 근거를 대조할 수 있다.

## 내 업무에서 첫 원문까지

아래 업무별 출발점은 **일반 관행(검증 필요)**에 따른 예시다. 오른쪽은 먼저 대조할 원문이지, 사건에 적용되는 규정의 전체 목록이 아니다.

| 내 업무 | 첫 스킬 | 확인할 원문 |
|---|---|---|
| 감정평가: 의뢰 목적·물건에 맞는 기준 찾기 | [workflow-appraisal](../appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md) | [실무기준 원문](../appraisal-practice-standards/foundations/foundation-engagement/source.md) [300-3]·[300-4]의 수임계약 기본사항·기준시점, 그리고 해당 물건의 원문 |
| 시점수정: 선택한 지수로 비율 확인 | [시점수정 계산표 안내](PRACTITIONER-TIME-ADJUSTMENT.md) | [실무기준 원문](../appraisal-practice-standards/foundations/foundation-procedure-and-approaches/source.md) [400-3.3.1.4], [토지 실무기준 원문](../appraisal-practice-standards/assets/real-estate/asset-land/source.md) [610-1.5.2.3] |
| 보상평가: 공익사업의 근거법과 보상 기준 확인 | [workflow-compensation-chain](../laws/workflow-compensation-chain/SKILL.md) | 사업별 근거법, [토지보상법 제67조·제68조](../laws/land-compensation-act/lca-compensation-principles/source.md), 해당 보상 유형의 실무기준(예: 취득 토지 [810]의 [원문](../appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md)) |
| 담보평가: 기관의 의뢰조건과 기준상 요건 구분 | [overlay-collateral](../appraisal-practice-standards/overlays/purpose/overlay-collateral/SKILL.md) | [실무기준 원문](../appraisal-practice-standards/overlays/purpose/overlay-collateral/source.md) [710], 의뢰서 |
| 경매평가: 의뢰 범위와 확인하지 못한 사항 구분 | [overlay-auction](../appraisal-practice-standards/overlays/purpose/overlay-auction/SKILL.md) | [실무기준 원문](../appraisal-practice-standards/overlays/purpose/overlay-auction/source.md) [720], 사건별 법원 의뢰서·기록 |
| 평가서 검토: 기재·서명 요건과 검토 범위 대조 | [workflow-report-review](../appraisal-practice-standards/workflows/workflow-report-review/SKILL.md) | [실무기준 원문](../appraisal-practice-standards/foundations/foundation-appraisal-report/source.md) [500-3]·[500-4], 평가 목적·물건에 적용되는 규정 |

법령에서 바로 시작할 때는 [관계법령 입구](../laws/00-laws-start/SKILL.md)를 이용한다. 근거를 남길 때는 [읽기 규칙](../rules/skill-reading-rules/SKILL.md)과 [조항 찾기의 인용 상자 예시](../appraisal-practice-standards/workflows/lookup-clause/SKILL.md)를 참고한다.

검토 결과를 회신할 때는 [평가서 검토·회신 양식](../appraisal-practice-standards/workflows/workflow-report-review/reply-template.md)에 평가서 쪽, 근거, 증빙과 미해결 사항을 남긴다. 보상·담보·경매는 해당 특칙의 항목만 연결하며, 이 양식은 법정 적정성 심사를 대신하지 않는다.

## 시장자료: 무엇을 보여 주는가

아파트 실거래는 전국 시군구별 수집을 목표로 서울부터 수집했다. 실제 조회 범위는 검증된 ACTIVE 스냅샷에 수록된 시군구와 계약월에 따라 달라진다. 부산 아파트 거래를 찾을 때는 먼저 해당 판본의 시군구와 계약월을 확인한다. 전국 집계만으로 부산의 값을 대신할 수 없다.

현재 비교표가 지원하는 서울 아파트 실거래를 조회해 채택·배제 사유를 남기려면 [거래사례 비교표 안내](PRACTITIONER-COMPARABLES.md)를 참고한다.

| 공개 데이터 | 범위·단위 | 제공기관·출처 |
|---|---|---|
| [kapa-market-data](https://huggingface.co/datasets/kapanet-dev/kapa-market-data) | 아파트 개별 실거래(지역·기간은 판본별 확인) | 국토교통부 / 공공데이터포털 |
| [kapa-market-stats](https://huggingface.co/datasets/kapanet-dev/kapa-market-stats) | 서울 아파트 실거래의 자치구별 월간 요약 | 국토교통부 / 공공데이터포털 (실거래 자료를 요약) |
| [rone-stats](https://huggingface.co/datasets/kapanet-dev/rone-stats) | 전국·서울 주간 아파트 매매·전세 지수(2026-07-06 = 100) | 한국부동산원 R-ONE |

- 2025-10 서울 실거래 자료에서 일부 자치구 누락 사례가 있었다(판본별로 다름). 최신 수록 월은 잠정치다. 월간 요약을 비교할 때도 해당 판본의 수록 범위를 확인한다. **0건은 거래가 없었다는 뜻이 아니다.** 미수집·제외·조회 범위 밖인지 구분하고, 알 수 없으면 미확인으로 남긴다.
- 주간 아파트 지수는 **토지 지가변동률이 아니다.** 거래·요약·지수를 개별 물건의 시가로 전용하지 않는다.
- 자료를 인용할 때 남길 기록 예시(빈 양식):

  ```text
  제공기관·출처 | 데이터셋·표 | 단위 | 수집일 | 리비전(판본) | 수록 범위(지역·기간·대상) | 확인하지 못한 점
               |              |      |        |              |                           |
  ```

  확인하지 못한 범위나 판본은 그 이유와 함께 남긴다.

## 에이전트로 자료를 찾을 때

검색·원문 조회의 실행 방법과 도구별 입력·결과는 [kapa_mcp 안내](https://kapanet-dev.github.io/kapa_mcp/)에서 확인한다. Claude Code와 Codex의 연결 절차는 서로 다르다.

검색 결과에서 업무에 맞는 스킬을 고른 뒤 [읽기 규칙](../rules/skill-reading-rules/SKILL.md)에 따라 원문과 판본을 확인한다. 후보가 맞지 않으면 위 업무별 표에서 직접 찾는다. 원문을 확인하지 못했다면 그 범위를 명시한다.

거래 조회 `kapa-data`는 선택이며 `kapa`와 별도로 등록하고([kapa_runtime](https://github.com/kapanet-dev/kapa_runtime#로컬-데이터-조회-mcp)), 조회 0건과 ACTIVE 스냅샷 부재·손상을 구별해 읽는다. 역할별 시작 경로와 공지는 [kapanet-dev 허브](https://kapanet-dev.github.io/)에 있다. 이 안내는 법령의 적용 여부나 개별 물건의 가격을 판단하는 자료가 아니다.
