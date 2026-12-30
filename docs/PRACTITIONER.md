<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# 실무자 가이드

**설치 없이 읽기:** [GitHub 저장소](https://github.com/kapanet-dev/kapa_skills) 또는 [GitHub Pages](https://kapanet.dev/kapa_skills/)에서 아래 스킬과 원문을 열 수 있다. 두 컬렉션의 전체 지도는 [저장소 입구](../00-kapa-start/SKILL.md)를 참고한다.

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

## 업무별 입력과 판단을 유보할 때

위 표의 첫 스킬과 원문을 아래 조건에 맞춰 읽는다. 에이전트에서는 `kapa_route_task`에 업무·목적·대상을 설명하고 `kapa_read_document`로 반환된 입구와 읽기 규칙을 확인한다. 허용된 스킬과 원문도 `kapa_read_document`로 열고, 조회할 수 없으면 위 링크로 직접 대조한다.

각 업무에서 사건의 기준시점과 적용할 법령·실무기준의 시행일을 구분한다. [읽기 규칙의 판본 확인 절차](../rules/skill-reading-rules/SKILL.md)에 따라 문서명·조항·시행일과 확인한 저장소 리비전을 기록한다. 해당 시점의 원문이나 경과규정을 확인하지 못하면 적용 여부를 미확인으로 남긴다.

| 업무 | 먼저 받을 정보와 확인 경로 | 자료가 부족할 때 |
|---|---|---|
| 감정평가 | 의뢰 목적, 물건 종류·권리 범위, 기준시점을 `workflow-appraisal`의 분류표와 대조한다. | 목적이 불분명하면 가능한 경로를 제시하고 특칙 선택을 보류한다. |
| 시점수정 | `foundation-procedure-and-approaches`와 토지의 경우 `asset-land`를 읽는다. 사례일과 기준시점에 대응하는 동일 판본·지역·계열의 지수 원값을 제공기관 표에서 확인한다. | 한쪽 값이 없거나 기간 대응이 불명확하면 비율을 산출하지 않는다. |
| 보상평가 | 사업명, 근거법, 고시일과 취득·사용 등 보상 유형을 `workflow-compensation-chain`에 따라 확인한다. | 사업 고시나 유형을 확인하지 못하면 사업별 특례 적용을 유보한다. |
| 담보평가 | `overlay-collateral`과 기관 의뢰서의 작성일·대상 권리·제한 조건을 대조한다. | 의뢰서에 없는 기관 조건은 추정하지 않고 확인을 요청한다. |
| 경매평가 | `overlay-auction`과 법원 의뢰서·물건목록·현장 확인 기록을 대조한다. | 목록과 현황이 다르면 차이를 적고 해당 부분의 포함 여부를 유보한다. |
| 평가서 문안 검토 | `workflow-report-review`에서 검토할 문서 버전·쪽·문구, 평가 목적과 증빙을 회신 양식에 연결한다. | 발췌문만 있으면 해당 문구에 한정해 의견을 쓰고 보고서 전체의 누락 여부는 유보한다. |
| 아파트 거래사례 | `asset-condominium`과 [비교표 안내](PRACTITIONER-COMPARABLES.md)를 읽고 시군구·거래 유형·계약일 범위로 아래 거래 조회를 수행한다. | 수록 범위가 불명확하면 사례 부재 결론을 보류한다. 비교 가능성을 확인하지 못한 사례는 채택하지 않는다. |
| 시장 통계 | `workflow-appraisal`에서 평가 목적을 확인하고 아래 공개 통계표의 지역·기간·단위·판본과 잠정 여부를 기록한다. | 지역이나 집계 단위가 다르면 직접 비교를 유보한다. 거래 검색 결과로 공식 지수를 대체하지 않는다. |

거래 조회는 별도 `kapa-data`에서 `list_data_capabilities`로 지원 서비스를 확인한 뒤 `get_data_coverage`와 `search_transactions`의 `provenance.manifest_sha256`을 대조한다. 다르면 같은 ACTIVE 판본으로 다시 조회한다. ACTIVE가 없거나 손상되면 조회 불가로 기록한다. 통계와 지수는 아래 데이터셋의 해당 표에서 별도로 확인한다.

시험 통계와 문항별 법령 링크는 수험생용이다. 실무 검토에는 위 원문과 사건별 증빙을 사용한다.

## 시장자료: 무엇을 보여 주는가

**자료 선택** · 개별 거래는 실거래 자료에서, 지역별 거래 추세는 월간 요약에서 확인한다. 다음 자료는 제공기관 원표나 확인한 공개 판본에서 직접 확인한다. 기본 MCP와 별도 거래 조회 서버 `kapa-data` 모두 아래 자료의 직접 조회를 지원하지 않는다.

- **R-ONE** · 가격 움직임은 같은 표·지역·기준기간의 지수로 비교한다. [시점수정 계산표](PRACTITIONER-TIME-ADJUSTMENT.md)에 수준값을 옮길 때 변동률(%)을 넣지 않는다.
- **공시가격** · 토지·주택 유형과 물건 식별자, 공시기준일, 정정 공시를 대조한다. 토지의 원/㎡와 주택의 원/호를 구분한다.
- **KOSIS** · 생산자물가지수와 건설공사비지수 중 조사 목적에 맞는 표를 고르고 기관·표 ID, 항목·분류, 기준년, 대상 월과 잠정 여부를 기록한다.

### 공시가격 유형별 Hugging Face 자료

| 확인 대상 | 공개 판본 | 대조 항목 |
|---|---|---|
| 표준지공시지가 | [standard-land](https://huggingface.co/datasets/kapanet-dev/kapa-official-prices-standard-land) | 표준지 소재지·지번, 원/㎡ |
| 표준주택가격 | [standard-house](https://huggingface.co/datasets/kapanet-dev/kapa-official-prices-standard-house) | 표준 단독주택 소재지·식별자, 원/호 |
| 공동주택가격 | [apartment](https://huggingface.co/datasets/kapanet-dev/kapa-official-prices-apartment) | 단지·동·호, 원/호 |

기본 MCP와 `kapa-data`는 공시가격 직접 조회를 지원하지 않는다. `search_transactions`는 실거래 조회용이다. 공동주택 공시가격과 거래금액은 구분해 기록한다.

위 링크에서 수록 연도와 지역을 확인하고 해당 판본의 물건과 공시기준일을 원공시·정정 공시와 대조한다. 출처와 판본(commit SHA), 단위를 함께 남긴다. 대상이 없으면 미확인으로 남기고, 개별공시지가·개별주택가격이 필요하면 해당 개별 공시를 따로 확인한다.

### 아파트 실거래와 시장 통계

아파트 실거래는 전국 시군구별 수집을 목표로 서울부터 수집했다. 실제 조회 범위는 검증된 ACTIVE 스냅샷에 수록된 시군구와 계약월에 따라 달라진다. 부산 아파트 거래를 찾을 때는 먼저 해당 판본의 시군구와 계약월을 확인한다. 전국 집계만으로 부산의 값을 대신할 수 없다.

현재 비교표가 지원하는 서울 아파트 실거래를 조회해 채택·배제 사유를 남기려면 [거래사례 비교표 안내](PRACTITIONER-COMPARABLES.md)를 참고한다.

| 공개 데이터 | 범위·단위 | 제공기관·출처 |
|---|---|---|
| [kapa-market-data](https://huggingface.co/datasets/kapanet-dev/kapa-market-data) | 아파트 개별 실거래(지역·기간은 판본별 확인) | 국토교통부 / 공공데이터포털 |
| [kapa-market-stats](https://huggingface.co/datasets/kapanet-dev/kapa-market-stats) | 서울 아파트 실거래의 자치구별 월간 요약 | 국토교통부 / 공공데이터포털 (실거래 자료를 요약) |
| [rone-stats](https://huggingface.co/datasets/kapanet-dev/rone-stats/tree/ee1f1c74a6985186dca7e5311c01915b18cbd539) | 233표, 5,567,525행 · [고정 안내 카드](https://huggingface.co/datasets/kapanet-dev/rone-stats/blob/c92b865b541b855453e59cf05ac1980e598282fb/README.md)에서 표별 범위 확인 | 한국부동산원 R-ONE |
| [kosis-stats](https://huggingface.co/datasets/kapanet-dev/kosis-stats) | 전국 월간 생산자물가지수·건설공사비지수 | 한국은행·한국건설기술연구원(KOSIS) |

두 통계는 원천 API 키 없이 Hugging Face에서 조회한다. R-ONE은 `metadata/tables.json`에서 표와 주기를 확인한다. 주간 아파트 매매·전세는 전국 집계와 서울만 2025년 51주부터 2026년 50주까지 수록한다. 월간 지가변동률과 구분한다.

KOSIS는 아래 config 중 하나를 선택하고 `train` split에서 같은 항목·분류의 월별 값(`yyyymm`, `index_value`)을 비교한다.

| 전국 월간 지수(2020년 = 100) | config | 수록 월 | 행 수 |
| --- | --- | --- | ---: |
| 생산자물가지수 | `producer_price_index` | 202610–202611 | 1,050 |
| 건설공사비지수 | `construction_cost_index` | 202609–202610 | 48 |

두 지수는 2026년 10월만 겹친다. 서로 다른 계열을 이어 붙이지 않는다. `indices.parquet`는 기존 직접 파일 조회용 호환본으로 두 config의 1,098행을 모두 담고 있어 합산하지 않는다.

- 2025-10 서울 실거래 자료에서 일부 자치구 누락 사례가 있었다(판본별로 다름). 최신 수록 월은 잠정치다. 월간 요약을 비교할 때도 해당 판본의 수록 범위를 확인한다. **0건은 거래가 없었다는 뜻이 아니다.** 미수집·제외·조회 범위 밖인지 구분하고, 알 수 없으면 미확인으로 남긴다.
- 주간 아파트 지수는 **토지 지가변동률이 아니다.** 거래·요약·지수를 개별 물건의 시가로 전용하지 않는다.
- 자료를 인용할 때 남길 기록 예시(빈 양식):

  ```text
  제공기관·출처 | 데이터셋·표 | 단위 | 수집일 | 리비전(판본) | 수록 범위(지역·기간·대상) | 확인하지 못한 점
               |              |      |        |              |                           |
  ```

  확인하지 못한 범위나 판본은 그 이유와 함께 남긴다.

## 에이전트로 자료를 찾을 때

검색·원문 조회의 실행 방법과 도구별 입력·결과는 [kapa_mcp 안내](https://kapanet.dev/kapa_mcp/)에서 확인한다. Claude Code와 Codex의 연결 절차는 서로 다르다.

`kapa_route_task`가 반환한 후보는 키워드 검색 결과다. 위 업무별 표와 대조해 목적·물건·기준시점에 맞는 스킬을 고른 뒤 [읽기 규칙](../rules/skill-reading-rules/SKILL.md)에 따라 원문과 판본을 확인한다. 맞는 후보가 없으면 표에서 경로를 직접 찾는다. 목적이 여럿이거나 정보가 부족해 경로를 정하기 어려우면 필요한 입력을 먼저 확인한다. 원문을 확인하지 못했다면 확인하지 못한 범위를 명시한다.

판례·해석이 필요하면 반환된 Knowledge 입구와 읽기 규칙을 따라 쟁점·원문·자료별 검토 상태를 확인한다. 예를 들어 미지급용지는 쟁점 지도의 조사 범위와 개별 자료의 검토 상태를 함께 살핀다. 쟁점 미수록, 개정에 따른 재검토 필요, 개별 사안에 대한 적용 여부 미확인을 구분해 기록한다. Skills에서 읽은 원문의 리비전이 Knowledge가 참조하는 Skills 리비전과 다르면 적용할 원문과 경과규정을 다시 확인할 때까지 결론을 유보한다.

검토를 재현할 수 있도록 대상·목적·기준시점, 선택한 스킬과 제외한 후보, 원문의 조항·시행일·리비전, Knowledge 자료의 검토 상태를 기록한다. 계산했다면 자료의 판본·지역·기간·단위와 입력값·산식·결과를 남긴다. 자료나 기준시점이 바뀌면 영향을 받는 근거와 계산을 다시 확인한다.

거래 조회 `kapa-data`는 선택이며 `kapa`와 별도로 등록하고([kapa_runtime](https://github.com/kapanet-dev/kapa_runtime#로컬-데이터-조회-mcp)), 조회 0건과 ACTIVE 스냅샷 부재·손상을 구별해 읽는다. 역할별 시작 경로와 공지는 [kapanet-dev 허브](https://kapanet.dev/)에 있다. 이 안내는 법령의 적용 여부나 개별 물건의 가격을 판단하는 자료가 아니다.
