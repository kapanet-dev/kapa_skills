<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# 시점수정 계산표

**법적 검증 아님 / 적용 지수의 적정성은 감정평가사 판단.** 이 도구는 감정평가사가 고른 지수의 수준값 또는 누적계수로 `기준시점 값 ÷ 사례시점 값`만 확인한다. 지수를 추천·조회하거나 거래가격·평가액을 계산하지 않는다.

1. **기준 확인.** 대상과 평가 목적에 맞는 실무기준을 확인한다. 거래사례비교법은 실무기준 [400-3.3.1.4 시점수정](../appraisal-practice-standards/foundations/foundation-procedure-and-approaches/source.md#400-3314), 공시지가기준법은 [610-1.5.2.3 시점수정](../appraisal-practice-standards/assets/real-estate/asset-land/source.md#610-1523)과 [610-1.5.2.3.1 지가변동률의 적용](../appraisal-practice-standards/assets/real-estate/asset-land/source.md#610-15231) 원문을 대조한다. 적용 판본은 [읽기 규칙](../rules/skill-reading-rules/SKILL.md)을 참고한다.
2. **자료 선택.** 감정평가사가 지수와 적용 사유를 정한다. 제공기관·출처·통계표와 지역·대상 범위·단위·지수 기준기간·조회일·판본을 남긴다. 사건 기준일과 각 사례일을 어느 일·ISO 주·월에 대응시켰는지 기록하고, 같은 계열의 원값을 문자열로 옮긴다. 기간별 변동률(%)을 그대로 넣지 않는다.
3. **계산표 확인.** [런타임 입력 예시](https://github.com/kapanet-dev/kapa_runtime/blob/main/docs/TIME-ADJUSTMENT.md)에 따라 JSON을 작성하고 `kapa-runtime time-adjustment --input case.json --format markdown --output result.md`를 실행한다. 표에서 산식·원값·반올림·경고·보류 사유를 확인한다. 원자료, 입력 JSON, 선택 사유, 계산표를 함께 보관한다.

**토지에 아파트 지수를 쓰지 않는다.** 이 명령은 토지에 지가변동률 외 계열을 선택하면 보류한다. 도구의 입력 제한은 관련 규정의 예외나 적용 가능성을 판단한 것이 아니다. 지가변동률의 누적·일수 적용과 공표 전 추정 등은 이 계산표가 대신하지 않는다. 기본값으로 빠진 기간을 채우지 않으며, 명시적 선형 보간도 외삽이나 실무기준에 따른 추정을 대신하지 않는다.

## 아파트 지수 수동 입력 예시

[한국부동산원 R-ONE 고정 안내 카드](https://huggingface.co/datasets/kapanet-dev/rone-stats/blob/c92b865b541b855453e59cf05ac1980e598282fb/README.md)에서 표를 확인한다. [해당 데이터 판본](https://huggingface.co/datasets/kapanet-dev/rone-stats/tree/ee1f1c74a6985186dca7e5311c01915b18cbd539)의 주간 아파트 매매(`sale`)·전세(`jeonse`)는 202551–202650의 52주 동안 전국 집계와 서울만 수록한다. 기준기간은 `2026-07-06=100`이다. 아파트 검토에 이 자료를 쓰기로 판단했다면 아래 순서로 옮긴다.

1. **같은 표와 같은 지역**을 고른다. 매매와 전세, 전국과 서울, 다른 판본의 값은 한 계열에 섞지 않는다. 내려받거나 확인한 데이터셋 판본과 조회일을 남긴다.
2. 주차 키를 ISO `YYYYWW`로 옮기고 해당 지수 수준값을 소수 문자열로 복사한다. 기준시점과 사례시점도 같은 주차 형식으로 적는다. `granularity`는 `weekly`, `unit`은 `지수`, `category`는 실제 고른 표에 따라 `아파트 매매가격지수` 또는 `아파트 전세가격지수`다.
3. 원자료에서 주차별 값의 공표 여부와 정정 여부를 확인한다. 필요한 주차가 없으면 기본값으로 보류한다. 주간 아파트 지수는 토지 지가변동률이 아니다.
