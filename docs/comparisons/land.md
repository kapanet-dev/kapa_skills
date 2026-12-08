<!-- SPDX-License-Identifier: AGPL-3.0-only -->

# 토지 감정평가 — 목적별 비교·선택

> **비공식 프로젝트입니다.** 한국산업인력공단(Q-Net), 국토교통부, 한국감정평가사협회와 무관하며, 이들 기관의 승인·후원을 받지 않았습니다. 공식 정답·법령 해석·감정평가 결과를 보증하지 않으니 중요한 판단은 원문과 공식 자료로 확인하세요.
>
> *Unofficial project — not affiliated with or endorsed by HRDK (Q-Net), the Ministry of Land, Infrastructure and Transport (MOLIT), or the Korea Association of Property Appraisers.*

**토지 파일럿 · 승인된 r12 결정 계약**. 가격·지수 산출이나 의뢰별 적용 판정은 하지 않는다 (`legal_verified=false`).

인용 원문은 저장소의 `4d1412d9d9d29d06a034277097264b2c65193de5` 고정본이다. 의뢰의 적용판본·부칙·특례는 별도 대조한다.

먼저 [평가 수행 F1–F6](../../appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md)에서 목적·물건·기준가치·조건·기준시점을 확인한다. 목적이 여럿이면 확인·분리하고, 공익사업은 [보상 근거법 → 특례 → 토지보상법령](../../laws/workflow-compensation-chain/SKILL.md)부터 읽는다. [거래사례 안내](../PRACTITIONER-COMPARABLES.md)와 [시점수정 안내](../PRACTITIONER-TIME-ADJUSTMENT.md)는 이 결정의 대안이 아니다.

## 목적별 비교

같은 필지라도 의뢰를 바꿔 비교하는 표다. 같은 방법·가격·권리범위라는 뜻이 아니며 이 표가 목적을 변경하지 않는다.

| 목적 | 범위·먼저 확인할 사실 | 시작할 스킬 | 주된 방법·대안·검토 자료 |
|---|---|---|---|
| [일반 시가](#purpose-general) | 일반 토지의 감정평가서 · 다른 목적 특칙이나 상담만을 위한 의뢰가 아닌지 확인한다. | [asset-land](../../appraisal-practice-standards/assets/real-estate/asset-land/SKILL.md), [workflow-appraisal](../../appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md) | [공시지가기준법](#claim-land-general-public-price-default) (주된 경로); [거래사례비교법](#claim-land-general-actual-eligible) (조건부); [다른 방식 시산가액](#claim-land-general-crosscheck) (별도 비교) |
| [공익사업 보상 — 취득](#purpose-public-acquisition) | 협의·수용재결 취득 토지; 정착물의 의뢰 포함 여부는 별도 확인 · 근거법·특례·판본, 사업인정 단계와 정착물 및 권리 범위를 확인한다. | [workflow-compensation-chain](../../laws/workflow-compensation-chain/SKILL.md), [overlay-compensation-land-acquisition](../../appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/SKILL.md), [lca-compensation-principles](../../laws/land-compensation-act/lca-compensation-principles/SKILL.md), [lca-land-compensation](../../laws/land-compensation-act/lca-land-compensation/SKILL.md) | [보상에 쓸 공시지가 선택](#claim-land-acquire-publication-pre) (주된 경로); [다른 방법의 가격과 비교·검토](#claim-land-acquire-crosscheck) (별도 비교); [보정 참작 사례](#claim-land-acquire-adjustment-other-project-case) (보정 자료) |
| [공익사업 보상 — 사용](#purpose-public-use) | 토지 자체 사용 · 근거법·특례·판본 확인 후 사용 범위와 가격시점 사건을 구별한다. 공간 사용의 기간이 불명확하면 식 선택을 보류한다. | [workflow-compensation-chain](../../laws/workflow-compensation-chain/SKILL.md), [overlay-compensation-land-use](../../appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/SKILL.md), [lca-compensation-principles](../../laws/land-compensation-act/lca-compensation-principles/SKILL.md), [lca-land-compensation](../../laws/land-compensation-act/lca-land-compensation/SKILL.md) | [임대사례비교법](#claim-land-use-rental-primary) (주된 경로); [적산법](#claim-land-use-rental-cost-eligible) (조건부); [다른 방법의 사용료](#claim-land-use-crosscheck) (별도 비교) |
| [공익사업 보상 — 사용](#purpose-public-use) | 지하·지상공간의 한시적 사용 · 근거법·특례·판본 확인 후 사용 범위와 가격시점 사건을 구별한다. 공간 사용의 기간이 불명확하면 식 선택을 보류한다. | [workflow-compensation-chain](../../laws/workflow-compensation-chain/SKILL.md), [overlay-compensation-land-use](../../appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/SKILL.md), [lca-compensation-principles](../../laws/land-compensation-act/lca-compensation-principles/SKILL.md), [lca-land-compensation](../../laws/land-compensation-act/lca-land-compensation/SKILL.md) | [제30조 사용료 × 입체이용저해율](#claim-land-use-space-temporary) (주된 경로); [다른 방법의 사용료](#claim-land-use-crosscheck) (별도 비교) |
| [공익사업 보상 — 사용](#purpose-public-use) | 지하·지상공간의 사실상 영구 사용 · 근거법·특례·판본 확인 후 사용 범위와 가격시점 사건을 구별한다. 공간 사용의 기간이 불명확하면 식 선택을 보류한다. | [workflow-compensation-chain](../../laws/workflow-compensation-chain/SKILL.md), [overlay-compensation-land-use](../../appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/SKILL.md), [lca-compensation-principles](../../laws/land-compensation-act/lca-compensation-principles/SKILL.md), [lca-land-compensation](../../laws/land-compensation-act/lca-land-compensation/SKILL.md) | [제22조 토지가격 × 입체이용저해율](#claim-land-use-space-permanent) (주된 경로); [다른 방법의 사용료](#claim-land-use-crosscheck) (별도 비교) |
| [담보](#purpose-collateral) | 대출의 담보물건인 토지 · 권리·처분 제한, 기관 인수 및 조건, 협약의 정합성을 확인한다. | [overlay-collateral](../../appraisal-practice-standards/overlays/purpose/overlay-collateral/SKILL.md), [asset-land](../../appraisal-practice-standards/assets/real-estate/asset-land/SKILL.md) | [공시지가기준법](#claim-land-general-public-price-default) (주된 경로); [거래사례비교법](#claim-land-general-actual-eligible) (조건부); [다른 방식 시산가액](#claim-land-general-crosscheck) (별도 비교) |
| [경매](#purpose-execution-auction) | 집행법원 의뢰의 토지 · 집행경매·보상 관련 소송·보상 외 소송을 구별한다. | [overlay-auction](../../appraisal-practice-standards/overlays/purpose/overlay-auction/SKILL.md), [asset-land](../../appraisal-practice-standards/assets/real-estate/asset-land/SKILL.md) | [공시지가기준법](#claim-land-general-public-price-default) (주된 경로); [거래사례비교법](#claim-land-general-actual-eligible) (조건부); [다른 방식 시산가액](#claim-land-general-crosscheck) (별도 비교) |
| [과세 — 확인 경로만](#purpose-tax) | 세무 의뢰에서의 토지 공시 자료 · 세목·적용일·산출물을 확인한다. 해당 세법의 방법·인정요건은 원문 확인 전까지 보류한다. | [pda-individual-land-price](../../laws/price-disclosure-act/pda-individual-land-price/SKILL.md) | 방법·대안·적용근거 미제공 |

<a id="purpose-general"></a>

### 일반 시가

**같은 토지의 다른 의뢰:** [담보](#purpose-collateral), [경매](#purpose-execution-auction), [공익사업 보상 — 취득](#purpose-public-acquisition), [공익사업 보상 — 사용](#purpose-public-use), [과세 — 확인 경로만](#purpose-tax)

**판단·보류·참고 기록:** [land.general.actual.adequacy-gate](#claim-land-general-actual-adequacy-gate), [land.general.actual.date-gate](#claim-land-general-actual-date-gate), [land.general.actual.eligible](#claim-land-general-actual-eligible), [land.general.actual.future-date](#claim-land-general-actual-future-date), [land.general.actual.inadequate](#claim-land-general-actual-inadequate), [land.general.actual.outside-window](#claim-land-general-actual-outside-window), [land.general.actual.report-gate](#claim-land-general-actual-report-gate), [land.general.actual.unreported](#claim-land-general-actual-unreported), [land.general.crosscheck](#claim-land-general-crosscheck), [land.general.crosscheck.allocation-ineligible](#claim-land-general-crosscheck-allocation-ineligible), [land.general.crosscheck.case-gate](#claim-land-general-crosscheck-case-gate), [land.general.crosscheck.future-date](#claim-land-general-crosscheck-future-date), [land.general.crosscheck.normal-ineligible](#claim-land-general-crosscheck-normal-ineligible), [land.general.crosscheck.omission-record](#claim-land-general-crosscheck-omission-record), [land.general.crosscheck.sales-evidence](#claim-land-general-crosscheck-sales-evidence), [land.general.crosscheck.same-method](#claim-land-general-crosscheck-same-method), [land.general.crosscheck.site-ineligible](#claim-land-general-crosscheck-site-ineligible), [land.general.crosscheck.special-reason-absent](#claim-land-general-crosscheck-special-reason-absent), [land.general.crosscheck.unreported](#claim-land-general-crosscheck-unreported), [land.general.primary-method.gate](#claim-land-general-primary-method-gate), [land.general.public-price.default](#claim-land-general-public-price-default), [land.general.sales.required](#claim-land-general-sales-required), [land.route.consulting](#claim-land-route-consulting), [land.route.general](#claim-land-route-general), [land.route.purpose-gate](#claim-land-route-purpose-gate), [land.context.market-value](#claim-land-context-market-value), [land.context.general-date](#claim-land-context-general-date)
- [시장가치를 기준으로 결정](#claim-land-context-market-value)
- [가격조사를 마친 날을 기준시점으로 사용](#claim-land-context-general-date)

<a id="purpose-public-acquisition"></a>

### 공익사업 보상 — 취득

**같은 토지의 다른 의뢰:** [담보](#purpose-collateral), [경매](#purpose-execution-auction), [일반 시가](#purpose-general), [공익사업 보상 — 사용](#purpose-public-use), [과세 — 확인 경로만](#purpose-tax)

**판단·보류·참고 기록:** [land.acquire.adjustment.case-gate](#claim-land-acquire-adjustment-case-gate), [land.acquire.adjustment.exclude-same-project-case](#claim-land-acquire-adjustment-exclude-same-project-case), [land.acquire.adjustment.ineligible-case](#claim-land-acquire-adjustment-ineligible-case), [land.acquire.adjustment.other-project-case](#claim-land-acquire-adjustment-other-project-case), [land.acquire.alternative.adoption-guidance](#claim-land-acquire-alternative-adoption-guidance), [land.acquire.alternative.eligible](#claim-land-acquire-alternative-eligible), [land.acquire.alternative.gate](#claim-land-acquire-alternative-gate), [land.acquire.alternative.not-eligible](#claim-land-acquire-alternative-not-eligible), [land.acquire.alternative.record](#claim-land-acquire-alternative-record), [land.acquire.building.1989-status-gate](#claim-land-acquire-building-1989-status-gate), [land.acquire.building.area-cap-2013](#claim-land-acquire-building-area-cap-2013), [land.acquire.building.area-cap-gate](#claim-land-acquire-building-area-cap-gate), [land.acquire.building.legal-deeming-1989](#claim-land-acquire-building-legal-deeming-1989), [land.acquire.building.no-1989-deeming](#claim-land-acquire-building-no-1989-deeming), [land.acquire.building.non-unpermitted](#claim-land-acquire-building-non-unpermitted), [land.acquire.building.ordinary-state](#claim-land-acquire-building-ordinary-state), [land.acquire.building.permit-gate](#claim-land-acquire-building-permit-gate), [land.acquire.building.use-change-2012](#claim-land-acquire-building-use-change-2012), [land.acquire.building.use-change-gate](#claim-land-acquire-building-use-change-gate), [land.acquire.building.use-change-version-trigger](#claim-land-acquire-building-use-change-version-trigger), [land.acquire.crosscheck](#claim-land-acquire-crosscheck), [land.acquire.index.fact-gate](#claim-land-acquire-index-fact-gate), [land.acquire.index.local-fallback](#claim-land-acquire-index-local-fallback), [land.acquire.index.local-zone](#claim-land-acquire-index-local-zone), [land.acquire.index.nearby](#claim-land-acquire-index-nearby), [land.acquire.index.version-gate](#claim-land-acquire-index-version-gate), [land.acquire.index.version-trigger](#claim-land-acquire-index-version-trigger), [land.acquire.price-date](#claim-land-acquire-price-date), [land.acquire.publication.act70-post-gate](#claim-land-acquire-publication-act70-post-gate), [land.acquire.publication.act70-post-trigger](#claim-land-acquire-publication-act70-post-trigger), [land.acquire.publication.act70-pre-gate](#claim-land-acquire-publication-act70-pre-gate), [land.acquire.publication.act70-pre-trigger](#claim-land-acquire-publication-act70-pre-trigger), [land.acquire.publication.act70-stage](#claim-land-acquire-publication-act70-stage), [land.acquire.publication.added-parcel](#claim-land-acquire-publication-added-parcel), [land.acquire.publication.decree38-gate](#claim-land-acquire-publication-decree38-gate), [land.acquire.publication.decree38-trigger](#claim-land-acquire-publication-decree38-trigger), [land.acquire.publication.metrics-gate](#claim-land-acquire-publication-metrics-gate), [land.acquire.publication.notice-cause-gate](#claim-land-acquire-publication-notice-cause-gate), [land.acquire.publication.original-parcel](#claim-land-acquire-publication-original-parcel), [land.acquire.publication.override](#claim-land-acquire-publication-override), [land.acquire.publication.post](#claim-land-acquire-publication-post), [land.acquire.publication.pre](#claim-land-acquire-publication-pre), [land.acquire.publication.subdivision](#claim-land-acquire-publication-subdivision), [land.acquire.publication.version-gate](#claim-land-acquire-publication-version-gate), [land.acquire.restriction.direct](#claim-land-acquire-restriction-direct), [land.acquire.restriction.gate](#claim-land-acquire-restriction-gate), [land.acquire.restriction.ordinary](#claim-land-acquire-restriction-ordinary), [land.acquire.restriction.zoning-current](#claim-land-acquire-restriction-zoning-current), [land.acquire.restriction.zoning-pre-change](#claim-land-acquire-restriction-zoning-pre-change), [land.acquire.unit.condo-building-method](#claim-land-acquire-unit-condo-building-method), [land.acquire.unit.condo-object-gate](#claim-land-acquire-unit-condo-object-gate), [land.acquire.unit.joint-and-record](#claim-land-acquire-unit-joint-and-record), [land.acquire.unit.land-only](#claim-land-acquire-unit-land-only), [land.acquire.unit.scope-gate](#claim-land-acquire-unit-scope-gate), [land.acquire.unit.separate](#claim-land-acquire-unit-separate), [land.acquire.use-state.1989](#claim-land-acquire-use-state-1989), [land.acquire.use-state.1995](#claim-land-acquire-use-state-1995), [land.acquire.use-state.1995-gate](#claim-land-acquire-use-state-1995-gate), [land.acquire.use-state.illegal-default](#claim-land-acquire-use-state-illegal-default), [land.acquire.use-state.unpaid-fallback](#claim-land-acquire-use-state-unpaid-fallback), [land.acquire.use-state.unpaid-former](#claim-land-acquire-use-state-unpaid-former), [land.route.compensation-project-law-confirmed](#claim-land-route-compensation-project-law-confirmed), [land.route.compensation-project-law-gate](#claim-land-route-compensation-project-law-gate), [land.context.acquisition-basis](#claim-land-context-acquisition-basis), [land.context.acquisition-date](#claim-land-context-acquisition-date)
- [공시지가 기준으로 법 제70조제1항의 요소를 고려한 적정가격](#claim-land-context-acquisition-basis)
- [가격시점은 협의성립 또는 수용재결 당시; 적용공시지가 선택일과 구별](#claim-land-context-acquisition-date)

<a id="purpose-public-use"></a>

### 공익사업 보상 — 사용

**같은 토지의 다른 의뢰:** [담보](#purpose-collateral), [경매](#purpose-execution-auction), [일반 시가](#purpose-general), [공익사업 보상 — 취득](#purpose-public-acquisition), [과세 — 확인 경로만](#purpose-tax)

**판단·보류·참고 기록:** [land.route.compensation-project-law-gate](#claim-land-route-compensation-project-law-gate), [land.use.crosscheck](#claim-land-use-crosscheck), [land.use.price-date](#claim-land-use-price-date), [land.use.price-date-gate](#claim-land-use-price-date-gate), [land.use.rental.cost-eligible](#claim-land-use-rental-cost-eligible), [land.use.rental.method-gate](#claim-land-use-rental-method-gate), [land.use.rental.primary](#claim-land-use-rental-primary), [land.use.rental.unpaid-check](#claim-land-use-rental-unpaid-check), [land.use.space.gate](#claim-land-use-space-gate), [land.use.space.permanent](#claim-land-use-space-permanent), [land.use.space.temporary](#claim-land-use-space-temporary)
- [각각 사용재결 당시 또는 협의성립 당시의 가격](#claim-land-use-price-date)

<a id="purpose-collateral"></a>

### 담보

**같은 토지의 다른 의뢰:** [경매](#purpose-execution-auction), [일반 시가](#purpose-general), [공익사업 보상 — 취득](#purpose-public-acquisition), [공익사업 보상 — 사용](#purpose-public-use), [과세 — 확인 경로만](#purpose-tax)

**판단·보류·참고 기록:** [land.collateral.agreement.limit](#claim-land-collateral-agreement-limit), [land.collateral.gate](#claim-land-collateral-gate), [land.collateral.gate-cleared](#claim-land-collateral-gate-cleared), [land.general.actual.adequacy-gate](#claim-land-general-actual-adequacy-gate), [land.general.actual.date-gate](#claim-land-general-actual-date-gate), [land.general.actual.eligible](#claim-land-general-actual-eligible), [land.general.actual.future-date](#claim-land-general-actual-future-date), [land.general.actual.inadequate](#claim-land-general-actual-inadequate), [land.general.actual.outside-window](#claim-land-general-actual-outside-window), [land.general.actual.report-gate](#claim-land-general-actual-report-gate), [land.general.actual.unreported](#claim-land-general-actual-unreported), [land.general.crosscheck](#claim-land-general-crosscheck), [land.general.crosscheck.allocation-ineligible](#claim-land-general-crosscheck-allocation-ineligible), [land.general.crosscheck.case-gate](#claim-land-general-crosscheck-case-gate), [land.general.crosscheck.future-date](#claim-land-general-crosscheck-future-date), [land.general.crosscheck.normal-ineligible](#claim-land-general-crosscheck-normal-ineligible), [land.general.crosscheck.omission-record](#claim-land-general-crosscheck-omission-record), [land.general.crosscheck.sales-evidence](#claim-land-general-crosscheck-sales-evidence), [land.general.crosscheck.same-method](#claim-land-general-crosscheck-same-method), [land.general.crosscheck.site-ineligible](#claim-land-general-crosscheck-site-ineligible), [land.general.crosscheck.special-reason-absent](#claim-land-general-crosscheck-special-reason-absent), [land.general.crosscheck.unreported](#claim-land-general-crosscheck-unreported), [land.general.primary-method.gate](#claim-land-general-primary-method-gate), [land.general.public-price.default](#claim-land-general-public-price-default), [land.general.sales.required](#claim-land-general-sales-required), [land.context.market-value](#claim-land-context-market-value), [land.context.general-date](#claim-land-context-general-date), [land.context.collateral-auction-apply](#claim-land-context-collateral-auction-apply), [land.context.collateral-auction-input](#claim-land-context-collateral-auction-input)
- [시장가치를 기준으로 결정](#claim-land-context-market-value)
- [가격조사를 마친 날을 기준시점으로 사용](#claim-land-context-general-date)
- [평가규칙 제14조제1–3항을 적용한다](#claim-land-context-collateral-auction-apply)
- [토지의 임대료·조성비용 등은 고려할 수 있다 (독립 방법 아님)](#claim-land-context-collateral-auction-input)
- 저장소 미수록 — 외부 원문/기관 확인: 인수기준·협약: 의뢰 기관에 확인

<a id="purpose-execution-auction"></a>

### 경매

**같은 토지의 다른 의뢰:** [담보](#purpose-collateral), [일반 시가](#purpose-general), [공익사업 보상 — 취득](#purpose-public-acquisition), [공익사업 보상 — 사용](#purpose-public-use), [과세 — 확인 경로만](#purpose-tax)

**판단·보류·참고 기록:** [land.general.actual.adequacy-gate](#claim-land-general-actual-adequacy-gate), [land.general.actual.date-gate](#claim-land-general-actual-date-gate), [land.general.actual.eligible](#claim-land-general-actual-eligible), [land.general.actual.future-date](#claim-land-general-actual-future-date), [land.general.actual.inadequate](#claim-land-general-actual-inadequate), [land.general.actual.outside-window](#claim-land-general-actual-outside-window), [land.general.actual.report-gate](#claim-land-general-actual-report-gate), [land.general.actual.unreported](#claim-land-general-actual-unreported), [land.general.crosscheck](#claim-land-general-crosscheck), [land.general.crosscheck.allocation-ineligible](#claim-land-general-crosscheck-allocation-ineligible), [land.general.crosscheck.case-gate](#claim-land-general-crosscheck-case-gate), [land.general.crosscheck.future-date](#claim-land-general-crosscheck-future-date), [land.general.crosscheck.normal-ineligible](#claim-land-general-crosscheck-normal-ineligible), [land.general.crosscheck.omission-record](#claim-land-general-crosscheck-omission-record), [land.general.crosscheck.sales-evidence](#claim-land-general-crosscheck-sales-evidence), [land.general.crosscheck.same-method](#claim-land-general-crosscheck-same-method), [land.general.crosscheck.site-ineligible](#claim-land-general-crosscheck-site-ineligible), [land.general.crosscheck.special-reason-absent](#claim-land-general-crosscheck-special-reason-absent), [land.general.crosscheck.unreported](#claim-land-general-crosscheck-unreported), [land.general.primary-method.gate](#claim-land-general-primary-method-gate), [land.general.public-price.default](#claim-land-general-public-price-default), [land.general.sales.required](#claim-land-general-sales-required), [land.route.auction](#claim-land-route-auction), [land.route.compensation-litigation](#claim-land-route-compensation-litigation), [land.route.noncomp-litigation](#claim-land-route-noncomp-litigation), [land.context.market-value](#claim-land-context-market-value), [land.context.general-date](#claim-land-context-general-date), [land.context.collateral-auction-apply](#claim-land-context-collateral-auction-apply), [land.context.collateral-auction-input](#claim-land-context-collateral-auction-input)
- [시장가치를 기준으로 결정](#claim-land-context-market-value)
- [가격조사를 마친 날을 기준시점으로 사용](#claim-land-context-general-date)
- [평가규칙 제14조제1–3항을 적용한다](#claim-land-context-collateral-auction-apply)
- [토지의 임대료·조성비용 등은 고려할 수 있다 (독립 방법 아님)](#claim-land-context-collateral-auction-input)
- 저장소 미수록 — 외부 원문/기관 확인: [민사집행법 제97조](https://www.law.go.kr/법령/민사집행법/제97조)
- 저장소 미수록 — 외부 원문/기관 확인: [민사집행규칙 제51조](https://www.law.go.kr/법령/민사집행규칙/제51조)

<a id="purpose-tax"></a>

### 과세 — 확인 경로만

**같은 토지의 다른 의뢰:** [담보](#purpose-collateral), [경매](#purpose-execution-auction), [일반 시가](#purpose-general), [공익사업 보상 — 취득](#purpose-public-acquisition), [공익사업 보상 — 사용](#purpose-public-use)

**판단·보류·참고 기록:** [land.tax.gateway](#claim-land-tax-gateway), [land.tax.method](#claim-land-tax-method)
- [세목·적용일·산출물 확인 후 공시 행정 자료만 안내](#claim-land-tax-gateway)
- [저장소 미수록 — 외부 원문 확인([E3])](#claim-land-tax-method)
- 저장소 미수록 — 외부 원문/기관 확인: [지방세법](https://www.law.go.kr/법령/지방세법)
- 저장소 미수록 — 외부 원문/기관 확인: [상속세 및 증여세법](https://www.law.go.kr/법령/상속세및증여세법)

## 같은 필지의 선택 예시

- 매도 전 확인: 평가서를 원하면 **일반 시가**, 조언만 원하면 상담·자문 경로를 먼저 확인한다.
- 공익사업: 취득인지 사용인지 구별하기 전에 근거법·특례·판본을 확인하고 미상 사실을 기록한다.
- 세무 검토: 세목을 특정하고 공개된 지가 자료와 해당 세법의 가액 인정 여부를 구별한다.

[주장별 근거표](#claims) · [합성 결정표·검증 fixture](../../comparisons/fixtures/pilot-land-fixtures.json) · [기계 색인](../comparison-index.json)

<a id="claims"></a>

## 주장별 근거표

`law`만 법적 효과가 있다. `pilot_policy`는 프로젝트의 탐색·확인·후보 비채택이고, `out_of_scope`는 범위 밖이라 보류한다. `source_checked`는 고정 원문 대조 상태이지 사건 적용 또는 현행성 보증이 아니다.

| 주장 ID | 종류 / 효과 | 발동 조건 → 표시 문구 | 근거 | 상태 |
|---|---|---|---|---|
| <a id="claim-land-acquire-adjustment-case-gate"></a>`land.acquire.adjustment.case-gate` | pilot_policy / — | 동일 사업 여부 또는 타 사업 사례 요건 미확인 → 보정 항목 선택 보류 | [adjustment-eligibility.1](#evidence-adjustment-eligibility-1) | candidate |
| <a id="claim-land-acquire-adjustment-exclude-same-project-case"></a>`land.acquire.adjustment.exclude-same-project-case` | law / must-not | 당해 사업 보상사례 → 보정 사례에서 제외 | [no-project-comp.1](#evidence-no-project-comp-1); [no-project-comp.2](#evidence-no-project-comp-2) | source_checked |
| <a id="claim-land-acquire-adjustment-ineligible-case"></a>`land.acquire.adjustment.ineligible-case` | law / must-not | 보정 참작자료의 필수요건 미충족 확인 → 해당 보정 후보를 제외 | [adjustment-eligibility.1](#evidence-adjustment-eligibility-1) | source_checked |
| <a id="claim-land-acquire-adjustment-other-project-case"></a>`land.acquire.adjustment.other-project-case` | law / may | 타 사업 사례로서 원문 요건 충족 → 보정 참작 가능 | [adjustment-eligibility.1](#evidence-adjustment-eligibility-1) | source_checked |
| <a id="claim-land-acquire-alternative-adoption-guidance"></a>`land.acquire.alternative.adoption-guidance` | pilot_policy / — | 대체방법 실제 채택 확인, 현저한 부적정 요인 미확인 → 채택 경위와 사유를 확보한다. 요인이 확인된 경우에만 제18조제2항의 사유 기재 의무가 적용된다. | [comp-alt.1](#evidence-comp-alt-1); [comp-record.1](#evidence-comp-record-1) | candidate |
| <a id="claim-land-acquire-alternative-eligible"></a>`land.acquire.alternative.eligible` | law / may | 규칙 방법이 크게 부적정할 요인 → 다른 적정 방법 가능; 상위법 기준 임의 배제 아님 | [comp-alt.1](#evidence-comp-alt-1); [comp-alt.2](#evidence-comp-alt-2) | source_checked |
| <a id="claim-land-acquire-alternative-gate"></a>`land.acquire.alternative.gate` | pilot_policy / — | 규칙 방법의 현저한 부적정 요인 미확인 → 대체 허용을 보류 | [comp-alt.1](#evidence-comp-alt-1); [comp-alt.2](#evidence-comp-alt-2) | candidate |
| <a id="claim-land-acquire-alternative-not-eligible"></a>`land.acquire.alternative.not-eligible` | law / must-not | 시행규칙 방법에 따라 평가해도 크게 부적정할 요인이 없다고 확인 → 시행규칙 제18조제2항에 따른 대체 방법 선택 제외; 제1항 비교 의무 유지 | [comp-alt.1](#evidence-comp-alt-1); [comp-alt.2](#evidence-comp-alt-2) | source_checked |
| <a id="claim-land-acquire-alternative-record"></a>`land.acquire.alternative.record` | law / must | 규칙 방법이 크게 부적정할 요인이 확인되고 다른 적정 방법을 실제로 채택 → 보상평가서에 이유 기재 | [comp-record.1](#evidence-comp-record-1) | source_checked |
| <a id="claim-land-acquire-building-1989-status-gate"></a>`land.acquire.building.1989-status-gate` | pilot_policy / — | 1989.1.24 당시 무허가건축물 등 해당 여부 미확인 → 존재 사실만으로 간주·현황·면적 특례를 결정하지 않음 | [building-legal.1](#evidence-building-legal-1); [building-use.1](#evidence-building-use-1); [building-cap.1](#evidence-building-cap-1) | candidate |
| <a id="claim-land-acquire-building-area-cap-2013"></a>`land.acquire.building.area-cap-2013` | law / must | 적법 간주 대상 및 2013.4.25 시행 후 보상계획 공고와 통지 → 법정 건폐율 상한 적용 | [building-cap.1](#evidence-building-cap-1); [building-cap.2](#evidence-building-cap-2); [building-cap.3](#evidence-building-cap-3) | source_checked |
| <a id="claim-land-acquire-building-area-cap-gate"></a>`land.acquire.building.area-cap-gate` | pilot_policy / — | 2013년 적용례 이전 또는 공고·통지 중 하나 이상 미발생·미확인 → 면적은 연혁 확인; 적법 간주·상정 상태와 별도 | [building-cap.1](#evidence-building-cap-1); [building-cap.2](#evidence-building-cap-2); [building-cap.3](#evidence-building-cap-3) | candidate |
| <a id="claim-land-acquire-building-legal-deeming-1989"></a>`land.acquire.building.legal-deeming-1989` | law / must | 1989.1.24 당시 존재하고 무허가건축물 등 해당 확인 → 해당 부칙의 보상에서 적법한 건축물로 봄 | [building-legal.1](#evidence-building-legal-1) | source_checked |
| <a id="claim-land-acquire-building-no-1989-deeming"></a>`land.acquire.building.no-1989-deeming` | pilot_policy / — | 1989.1.24 당시 무허가건축물 등 해당하지 않음 → 1989년 적법 간주·현황 특례·그 건폐율 상한 경로를 선택하지 않음 | [building-legal.1](#evidence-building-legal-1); [building-use.1](#evidence-building-use-1) | candidate |
| <a id="claim-land-acquire-building-non-unpermitted"></a>`land.acquire.building.non-unpermitted` | pilot_policy / — | 1989년 경과조치 미해당이고 해당 건축·용도변경은 무허가건축물 등에 해당하지 않음 → 제24조 무허가건축물 등 상정 분기로 보내지 않음 | [building-use.body](#evidence-building-use-body); [building-use.2](#evidence-building-use-2) | candidate |
| <a id="claim-land-acquire-building-ordinary-state"></a>`land.acquire.building.ordinary-state` | law / must | 1989년 경과조치 미해당, 무허가 건축 부지 → 건축 당시 이용상황 | [building-use.body](#evidence-building-use-body); [building-use.2](#evidence-building-use-2) | source_checked |
| <a id="claim-land-acquire-building-permit-gate"></a>`land.acquire.building.permit-gate` | pilot_policy / — | 1989년 경과조치 미해당이고 해당 건축·용도변경의 허가·신고 상태 불명 → 무허가 부지의 상정 상태 결정 보류 | [building-use.body](#evidence-building-use-body); [building-use.2](#evidence-building-use-2) | candidate |
| <a id="claim-land-acquire-building-use-change-2012"></a>`land.acquire.building.use-change-2012` | law / must | 2012년 제24조 적용례 통과, 확인된 무허가 용도변경, 1989년 특례 미해당 → 개정 제24조에 따라 용도변경 당시 이용상황 | [use-change.1](#evidence-use-change-1); [use-change.2](#evidence-use-change-2) | source_checked |
| <a id="claim-land-acquire-building-use-change-gate"></a>`land.acquire.building.use-change-gate` | pilot_policy / — | 최초 공고 또는 통지가 적용례 이전이거나, 최초 일자 불명 또는 양쪽 미발생 확인 → 개정 조문 자동 소급 없이 연혁 확인 | [use-change.1](#evidence-use-change-1); [use-change.2](#evidence-use-change-2) | candidate |
| <a id="claim-land-acquire-building-use-change-version-trigger"></a>`land.acquire.building.use-change-version-trigger` | law / must | 2012.1.2 이후 최초 보상계획 공고 또는 통지 확인; 다른 쪽은 더 이르지 않음 또는 미발생이 확인됨 → 개정 제24조 적용례만 통과; 상정 상태 별도 | [use-change.1](#evidence-use-change-1) | source_checked |
| <a id="claim-land-acquire-crosscheck"></a>`land.acquire.crosscheck` | law / must | 취득 토지 평가 → 다른 방법으로 구한 가격과 비교·검토 | [comp-compare.1](#evidence-comp-compare-1) | source_checked |
| <a id="claim-land-acquire-index-fact-gate"></a>`land.acquire.index.fact-gate` | pilot_policy / — | 제37조 적용례 통과, 지표 발표 또는 제2항 대체조건 미확인 → 지표를 자동 선택하지 않음 | [decree.version.effective](#evidence-decree-version-effective); [decree.version.37](#evidence-decree-version-37); [index-37.local-zone](#evidence-index-37-local-zone); [index-37.project-effect](#evidence-index-37-project-effect) | candidate |
| <a id="claim-land-acquire-index-local-fallback"></a>`land.acquire.index.local-fallback` | law / must | 제37조 적용례·판본 확인, 제2항 대체 미적용 확인 및 같은 용도지역 지표 미발표 확인 → 유사 용도지역, 동일 이용상황 또는 해당 시ㆍ군ㆍ구 평균 중 하나의 지표 후보를 검토(개별 지표 확정 아님) | [decree.version.effective](#evidence-decree-version-effective); [decree.version.37](#evidence-decree-version-37); [index-37.local-proviso](#evidence-index-37-local-proviso); [index-37.project-effect](#evidence-index-37-project-effect) | source_checked |
| <a id="claim-land-acquire-index-local-zone"></a>`land.acquire.index.local-zone` | law / must | 제37조 적용례 통과 및 적용판본 확인, 같은 용도지역 지표가 발표되고 제2항에 따른 인근 시·군·구 지표 적용 대상이 아님 → 비교표준지 소재 시·군·구의 같은 용도지역 지가변동률 적용 | [decree.version.effective](#evidence-decree-version-effective); [decree.version.37](#evidence-decree-version-37); [index-37.local-zone](#evidence-index-37-local-zone); [index-37.project-effect](#evidence-index-37-project-effect) | source_checked |
| <a id="claim-land-acquire-index-nearby"></a>`land.acquire.index.nearby` | law / must | 제37조 적용례 통과 및 판본 확인, 제2항 본문에 해당하고 제2항 단서에 해당하지 않음 → 해당 공익사업과 관계없는 인근 시ㆍ군ㆍ구의 지가변동률 적용 | [decree.version.effective](#evidence-decree-version-effective); [decree.version.37](#evidence-decree-version-37); [index-37.project-effect](#evidence-index-37-project-effect); [version-37.2](#evidence-version-37-2) | source_checked |
| <a id="claim-land-acquire-index-version-gate"></a>`land.acquire.index.version-gate` | pilot_policy / — | 제24544호 제37조: 보상계획 공고 및 통지 — 적용례 이전 또는 하나 이상 미발생·미확인 → 적용례 보류 및 해당 연혁·기준 사건 확인 | [decree.version.effective](#evidence-decree-version-effective); [decree.version.37](#evidence-decree-version-37); [version-37.2](#evidence-version-37-2) | candidate |
| <a id="claim-land-acquire-index-version-trigger"></a>`land.acquire.index.version-trigger` | law / must | 보상계획 공고와 통지가 제24544호 적용례 충족 → 제37조 개정규정 적용례 통과; 지표 적용 별도 | [decree.version.effective](#evidence-decree-version-effective); [decree.version.37](#evidence-decree-version-37); [version-37.2](#evidence-version-37-2) | source_checked |
| <a id="claim-land-acquire-price-date"></a>`land.acquire.price-date` | law / must | 수용재결에 의한 취득 → 이용상황 상정과 무관하게 수용재결 당시의 가격 | [unpaid-land.1](#evidence-unpaid-land-1); [unpaid-land.2](#evidence-unpaid-land-2); [unpaid-land.3](#evidence-unpaid-land-3) | source_checked |
| <a id="claim-land-acquire-publication-act70-post-gate"></a>`land.acquire.publication.act70-post-gate` | pilot_policy / — | 제8665호 제70조제5항: 사업인정 후 취득의 사업 계획·시행 공고 또는 고시 — 적용례 이전 또는 미확인 → 적용례 보류 및 해당 연혁·기준 사건 확인 | [act70.version.effective](#evidence-act70-version-effective); [act70.version.post](#evidence-act70-version-post) | candidate |
| <a id="claim-land-acquire-publication-act70-post-trigger"></a>`land.acquire.publication.act70-post-trigger` | law / must | 제8665호 제70조제5항: 사업인정 후 취득의 사업 계획·시행 공고 또는 고시가 시행일 이상 → 해당 개정규정의 적용례 통과 | [act70.version.effective](#evidence-act70-version-effective); [act70.version.post](#evidence-act70-version-post) | source_checked |
| <a id="claim-land-acquire-publication-act70-pre-gate"></a>`land.acquire.publication.act70-pre-gate` | pilot_policy / — | 제8665호 제70조제5항: 사업인정 전 협의의 보상계획 공고 및 통지 — 적용례 이전 또는 미확인 → 적용례 보류 및 해당 연혁·기준 사건 확인 | [act70.version.effective](#evidence-act70-version-effective); [act70.version.pre](#evidence-act70-version-pre) | candidate |
| <a id="claim-land-acquire-publication-act70-pre-trigger"></a>`land.acquire.publication.act70-pre-trigger` | law / must | 제8665호 제70조제5항: 사업인정 전 협의의 보상계획 공고 및 통지가 시행일 이상 → 해당 개정규정의 적용례 통과 | [act70.version.effective](#evidence-act70-version-effective); [act70.version.pre](#evidence-act70-version-pre) | source_checked |
| <a id="claim-land-acquire-publication-act70-stage"></a>`land.acquire.publication.act70-stage` | pilot_policy / — | 사업인정 단계 불명: 제8665호 부칙 ② 본문/단서 선택 보류 — 적용례 이전 또는 미확인 → 적용례 보류 및 해당 연혁·기준 사건 확인 | [act70.version.effective](#evidence-act70-version-effective); [act70.version.pre](#evidence-act70-version-pre); [act70.version.post](#evidence-act70-version-post) | candidate |
| <a id="claim-land-acquire-publication-added-parcel"></a>`land.acquire.publication.added-parcel` | law / must | 사업인정 고시 후 지구 확장·변경에 따른 세목 추가고시에 대상 필지가 포함됨 → 추가고시일을 사업인정고시일로 봄 | [recognition-change.1](#evidence-recognition-change-1) | source_checked |
| <a id="claim-land-acquire-publication-decree38-gate"></a>`land.acquire.publication.decree38-gate` | pilot_policy / — | 제24544호 제38조의2: 사업 계획·시행 공고 또는 고시 — 적용례 이전 또는 미확인 → 적용례 보류 및 해당 연혁·기준 사건 확인 | [decree.version.effective](#evidence-decree-version-effective); [decree.version.38-2](#evidence-decree-version-38-2) | candidate |
| <a id="claim-land-acquire-publication-decree38-trigger"></a>`land.acquire.publication.decree38-trigger` | law / must | 제24544호 제38조의2: 사업 계획·시행 공고 또는 고시가 시행일 이상 → 해당 개정규정의 적용례 통과 | [decree.version.effective](#evidence-decree-version-effective); [decree.version.38-2](#evidence-decree-version-38-2) | source_checked |
| <a id="claim-land-acquire-publication-metrics-gate"></a>`land.acquire.publication.metrics-gate` | pilot_policy / — | 적용판본은 확인했으나 제38조의2 실체 요건 불명 → 공시지가 기준 보류 | [publication-override.1](#evidence-publication-override-1); [publication-override.2](#evidence-publication-override-2); [publication-override.3](#evidence-publication-override-3); [act70.version.effective](#evidence-act70-version-effective); [act70.version.pre](#evidence-act70-version-pre); [act70.version.post](#evidence-act70-version-post); [decree.version.effective](#evidence-decree-version-effective); [decree.version.38-2](#evidence-decree-version-38-2) | candidate |
| <a id="claim-land-acquire-publication-notice-cause-gate"></a>`land.acquire.publication.notice-cause-gate` | pilot_policy / — | 대상 필지가 추가고시 비대상으로 확정되지 않았고 변경고시 원인이 미상, 또는 지구 확장·변경에 따른 추가고시에서 대상 필지 포함 여부 미상 → 사실 확인 전 적용 보류 | [recognition-change.1](#evidence-recognition-change-1) | candidate |
| <a id="claim-land-acquire-publication-original-parcel"></a>`land.acquire.publication.original-parcel` | law / must-not | 대상 필지가 세목 추가고시의 추가 필지가 아님을 확인(변경고시 원인 미상 포함) → 해당 필지에는 추가고시일을 새 사업인정고시일로 쓰지 않음 | [recognition-change.1](#evidence-recognition-change-1) | source_checked |
| <a id="claim-land-acquire-publication-override"></a>`land.acquire.publication.override` | law / must | 법·영 적용례 및 영 제38조의2 실체 요건 충족 → 법 제70조제5항 우선 | [publication-override.1](#evidence-publication-override-1); [publication-override.2](#evidence-publication-override-2); [publication-override.3](#evidence-publication-override-3); [act70.version.effective](#evidence-act70-version-effective); [act70.version.pre](#evidence-act70-version-pre); [act70.version.post](#evidence-act70-version-post); [decree.version.effective](#evidence-decree-version-effective); [decree.version.38-2](#evidence-decree-version-38-2) | source_checked |
| <a id="claim-land-acquire-publication-post"></a>`land.acquire.publication.post` | law / must | 적용판본 확인 및 제5항 실체 요건 미충족, 사업인정 후 → 법 제70조제4항 적용 | [publication-override.1](#evidence-publication-override-1); [publication-override.2](#evidence-publication-override-2); [publication-override.3](#evidence-publication-override-3); [act70.version.effective](#evidence-act70-version-effective); [act70.version.post](#evidence-act70-version-post); [decree.version.effective](#evidence-decree-version-effective); [decree.version.38-2](#evidence-decree-version-38-2); [recognition-post.1](#evidence-recognition-post-1); [recognition-post.2](#evidence-recognition-post-2) | source_checked |
| <a id="claim-land-acquire-publication-pre"></a>`land.acquire.publication.pre` | law / must | 적용판본 확인 및 제5항 실체 요건 미충족, 사업인정 전 협의 → 법 제70조제3항 적용 | [publication-override.1](#evidence-publication-override-1); [publication-override.2](#evidence-publication-override-2); [publication-override.3](#evidence-publication-override-3); [act70.version.effective](#evidence-act70-version-effective); [act70.version.pre](#evidence-act70-version-pre); [decree.version.effective](#evidence-decree-version-effective); [decree.version.38-2](#evidence-decree-version-38-2); [recognition-pre.1](#evidence-recognition-pre-1); [recognition-pre.2](#evidence-recognition-pre-2) | source_checked |
| <a id="claim-land-acquire-publication-subdivision"></a>`land.acquire.publication.subdivision` | law / must-not | 지구 확장·변경 없는 지적분할 변경고시 → 변경고시일을 새 사업인정고시일로 보지 않음 | [recognition-change.1](#evidence-recognition-change-1) | source_checked |
| <a id="claim-land-acquire-publication-version-gate"></a>`land.acquire.publication.version-gate` | pilot_policy / — | 제70조제5항 또는 영 제38조의2 적용례 이전·불명 → 연혁 대조; 제3·4항 자동 복귀 없음 | [act70.version.effective](#evidence-act70-version-effective); [act70.version.pre](#evidence-act70-version-pre); [act70.version.post](#evidence-act70-version-post); [decree.version.effective](#evidence-decree-version-effective); [decree.version.38-2](#evidence-decree-version-38-2) | candidate |
| <a id="claim-land-acquire-restriction-direct"></a>`land.acquire.restriction.direct` | law / must | 당해 사업 직접 목적 제한 → 제한 없는 상태 상정 | [restriction.1](#evidence-restriction-1); [restriction.2](#evidence-restriction-2) | source_checked |
| <a id="claim-land-acquire-restriction-gate"></a>`land.acquire.restriction.gate` | pilot_policy / — | 제한인지 변경인지, 직접 목적 또는 변경의 시행절차 해당 사실 미확인 → 사실 확인 전 적용 보류 | [restriction.1](#evidence-restriction-1); [restriction.2](#evidence-restriction-2) | candidate |
| <a id="claim-land-acquire-restriction-ordinary"></a>`land.acquire.restriction.ordinary` | law / must | 당해 사업 직접 목적 아닌 제한 → 제한 상태 평가 | [restriction.1](#evidence-restriction-1); [restriction.2](#evidence-restriction-2) | source_checked |
| <a id="claim-land-acquire-restriction-zoning-current"></a>`land.acquire.restriction.zoning-current` | law / must | 용도지역 등 변경이 직접 목적 및 시행절차에 따른 변경에 모두 해당하지 않음 → 기준시점 용도지역 등을 기준으로 평가 | [restriction.1](#evidence-restriction-1); [restriction.2](#evidence-restriction-2) | source_checked |
| <a id="claim-land-acquire-restriction-zoning-pre-change"></a>`land.acquire.restriction.zoning-pre-change` | law / must | 용도지역·용도지구 등 변경이 직접 목적이거나 해당 사업의 시행에 따른 절차로 이루어짐 → 변경 전 용도지역 등을 기준으로 평가; 다른 제한까지 제거하지 않음 | [restriction.1](#evidence-restriction-1); [restriction.2](#evidence-restriction-2) | source_checked |
| <a id="claim-land-acquire-unit-condo-building-method"></a>`land.acquire.unit.condo-building-method` | law / must | 건물이 의뢰 대상이고 해당 건물이 집합건물법상 구분소유권의 대상인 사실 확인 → 건물 가격은 거래사례비교법; 평가 단위 별도 | [building-method.1](#evidence-building-method-1) | source_checked |
| <a id="claim-land-acquire-unit-condo-object-gate"></a>`land.acquire.unit.condo-object-gate` | pilot_policy / — | 건물이 의뢰 대상이고 건물이 구분소유권 대상인지 확인되지 않았거나 해당하지 않음 → 건물 명칭만으로 시행규칙 제33조제2항 단서의 가격방법을 선택하지 않음 | [building-method.1](#evidence-building-method-1) | candidate |
| <a id="claim-land-acquire-unit-joint-and-record"></a>`land.acquire.unit.joint-and-record` | law / must | 토지·정착물 포함 및 권리 범위 확인, 함께 거래 사례 또는 관행 중 하나 이상 확인 → 일괄 평가 및 보상평가서에 기재 | [unit.1](#evidence-unit-1); [unit.2](#evidence-unit-2); [mixed-purpose.2](#evidence-mixed-purpose-2) | source_checked |
| <a id="claim-land-acquire-unit-land-only"></a>`land.acquire.unit.land-only` | pilot_policy / — | 토지만 의뢰 대상으로 확인 → 토지 행으로 이동; 다른 대상 중복 가산하지 않음 | [unit.1](#evidence-unit-1); [unit.2](#evidence-unit-2); [mixed-purpose.2](#evidence-mixed-purpose-2) | candidate |
| <a id="claim-land-acquire-unit-scope-gate"></a>`land.acquire.unit.scope-gate` | pilot_policy / — | 정착물 의뢰 범위 또는 권리 범위 미확인, 또는 함께 거래 사례·관행 중 어느 것도 확인되지 않았고 하나 이상 미상 → 개별/일괄 결정 보류 및 확인 | [unit.1](#evidence-unit-1); [unit.2](#evidence-unit-2); [mixed-purpose.2](#evidence-mixed-purpose-2) | candidate |
| <a id="claim-land-acquire-unit-separate"></a>`land.acquire.unit.separate` | law / must | 토지·정착물 포함 및 권리 범위 확인, 함께 거래 사례와 관행 모두 없음 → 각각 평가 | [unit.1](#evidence-unit-1); [unit.2](#evidence-unit-2); [mixed-purpose.2](#evidence-mixed-purpose-2) | source_checked |
| <a id="claim-land-acquire-use-state-1989"></a>`land.acquire.use-state.1989` | law / must | 1989.1.24 당시 존재하고 무허가건축물 등 해당이 확인된 건축물 부지 → 기준시점의 현실적 이용상황 | [building-use.1](#evidence-building-use-1); [building-legal.1](#evidence-building-legal-1) | source_checked |
| <a id="claim-land-acquire-use-state-1995"></a>`land.acquire.use-state.1995` | law / must | 1995.1.7 당시 공익사업시행지구에 편입된 불법형질변경 토지 → 가격시점 현실적 이용상황 | [illegal-land-change.1](#evidence-illegal-land-change-1); [illegal-land-change.2](#evidence-illegal-land-change-2); [illegal-land-change.3](#evidence-illegal-land-change-3); [illegal-land-change.4](#evidence-illegal-land-change-4) | source_checked |
| <a id="claim-land-acquire-use-state-1995-gate"></a>`land.acquire.use-state.1995-gate` | pilot_policy / — | 1995.1.7 당시 편입 불명 → 형질변경 일자만으로 예외를 고르지 않음 | [illegal-land-change.1](#evidence-illegal-land-change-1); [illegal-land-change.2](#evidence-illegal-land-change-2); [illegal-land-change.3](#evidence-illegal-land-change-3); [illegal-land-change.4](#evidence-illegal-land-change-4) | candidate |
| <a id="claim-land-acquire-use-state-illegal-default"></a>`land.acquire.use-state.illegal-default` | law / must | 불법형질변경이고 경과조치 미해당 → 형질변경 당시 이용상황 | [illegal-land-change.1](#evidence-illegal-land-change-1); [illegal-land-change.2](#evidence-illegal-land-change-2); [illegal-land-change.3](#evidence-illegal-land-change-3); [illegal-land-change.4](#evidence-illegal-land-change-4) | source_checked |
| <a id="claim-land-acquire-use-state-unpaid-fallback"></a>`land.acquire.use-state.unpaid-fallback` | law / must | 종전 편입 당시의 이용상황 불명 → 당시 지목·인근 이용상황 등을 참작 | [unpaid-land.1](#evidence-unpaid-land-1); [unpaid-land.2](#evidence-unpaid-land-2); [unpaid-land.3](#evidence-unpaid-land-3) | source_checked |
| <a id="claim-land-acquire-use-state-unpaid-former"></a>`land.acquire.use-state.unpaid-former` | law / must | 종전 편입 당시의 이용상황 확인 → 그 당시 이용상황을 적용 | [unpaid-land.1](#evidence-unpaid-land-1); [unpaid-land.2](#evidence-unpaid-land-2); [unpaid-land.3](#evidence-unpaid-land-3) | source_checked |
| <a id="claim-land-collateral-agreement-limit"></a>`land.collateral.agreement.limit` | law / must-not | 협약이 관계법규·기준에 어긋남 → 해당 조건을 적용하지 않음 | [collateral-gate.1](#evidence-collateral-gate-1); [collateral-gate.2](#evidence-collateral-gate-2); [collateral-gate.3](#evidence-collateral-gate-3) | source_checked |
| <a id="claim-land-collateral-gate"></a>`land.collateral.gate` | pilot_policy / — | 권리·기관 판단·협약 미확인 또는 충돌 → 기관 확인 후 방법 확정 | [collateral-gate.1](#evidence-collateral-gate-1); [collateral-gate.2](#evidence-collateral-gate-2); [collateral-gate.3](#evidence-collateral-gate-3) | candidate |
| <a id="claim-land-collateral-gate-cleared"></a>`land.collateral.gate-cleared` | pilot_policy / — | 권리·수용 조건 및 협약 확인 → 담보 방법 검토로 이동 | [collateral-gate.1](#evidence-collateral-gate-1); [collateral-gate.2](#evidence-collateral-gate-2); [collateral-gate.3](#evidence-collateral-gate-3) | candidate |
| <a id="claim-land-context-acquisition-basis"></a>`land.context.acquisition-basis` | law / must | 협의 또는 재결로 취득하는 토지 → 공시지가 기준으로 법 제70조제1항의 요소를 고려한 적정가격 | [context.acquisition-basis](#evidence-context-acquisition-basis) | source_checked |
| <a id="claim-land-context-acquisition-date"></a>`land.context.acquisition-date` | law / must | 공익사업으로 취득하는 토지 → 가격시점은 협의성립 또는 수용재결 당시; 적용공시지가 선택일과 구별 | [context.compensation-date](#evidence-context-compensation-date) | source_checked |
| <a id="claim-land-context-collateral-auction-apply"></a>`land.context.collateral-auction-apply` | law / must | 감정평가법 제3조제2항에 따른 담보 또는 경매 토지 평가 → 평가규칙 제14조제1–3항을 적용한다 | [collateral-gate.3](#evidence-collateral-gate-3) | source_checked |
| <a id="claim-land-context-collateral-auction-input"></a>`land.context.collateral-auction-input` | law / may | 감정평가법 제3조제2항에 따른 담보 또는 경매 토지 평가 → 토지의 임대료·조성비용 등은 고려할 수 있다 (독립 방법 아님) | [collateral-gate.3](#evidence-collateral-gate-3) | source_checked |
| <a id="claim-land-context-general-date"></a>`land.context.general-date` | law / must | 다른 특칙이 없고 기준시점을 미리 정하지 않음 → 가격조사를 마친 날을 기준시점으로 사용 | [context.general-date](#evidence-context-general-date) | source_checked |
| <a id="claim-land-context-market-value"></a>`land.context.market-value` | law / must | 다른 법령의 특례와 평가규칙 제5조제2항 예외 없음 → 시장가치를 기준으로 결정 | [context.market-value](#evidence-context-market-value) | source_checked |
| <a id="claim-land-general-actual-adequacy-gate"></a>`land.general.actual.adequacy-gate` | pilot_policy / — | 거래기간·신고 확인, 법인등의 적정 판단 미확인 → 요청만으로 채택하지 않고 적정 판단 확인 | [actual-gate.1](#evidence-actual-gate-1); [actual-gate.2](#evidence-actual-gate-2) | candidate |
| <a id="claim-land-general-actual-date-gate"></a>`land.general.actual.date-gate` | pilot_policy / — | 거래일·기준시점 또는 지역 미확인 → 실거래 기준 판단 보류 | [actual-gate.1](#evidence-actual-gate-1); [actual-gate.2](#evidence-actual-gate-2); [actual-gate.3](#evidence-actual-gate-3) | candidate |
| <a id="claim-land-general-actual-eligible"></a>`land.general.actual.eligible` | law / may | 신고 가격·기간·감정평가법인등의 적정 판단 충족 → 적정 실거래 기준 채택 가능 | [actual-gate.1](#evidence-actual-gate-1); [actual-gate.2](#evidence-actual-gate-2); [actual-gate.3](#evidence-actual-gate-3) | source_checked |
| <a id="claim-land-general-actual-future-date"></a>`land.general.actual.future-date` | pilot_policy / — | 거래일이 기준시점 후 → 파일럿 정책: 기준시점 후 거래는 해당 후보만 채택하지 않는다. 기간 초과 예외·기재 분기는 적용하지 않으며 별도 비교 의무는 유지한다. 법적 금지 판단이 아니다. | [actual-gate.1](#evidence-actual-gate-1); [actual-gate.2](#evidence-actual-gate-2) | candidate |
| <a id="claim-land-general-actual-inadequate"></a>`land.general.actual.inadequate` | law / must-not | 법인등이 거래가격을 부적정하다고 판단 → 적정 실거래 기준으로 채택하지 않음 | [actual-gate.1](#evidence-actual-gate-1); [actual-gate.2](#evidence-actual-gate-2) | source_checked |
| <a id="claim-land-general-actual-outside-window"></a>`land.general.actual.outside-window` | law / must-not | 도시지역 3년 초과 또는 그 밖의 지역 5년 초과 사례 → 해당 사례를 법 제3조 단서의 적정 실거래 기준으로 채택하지 않음 | [actual-gate.1](#evidence-actual-gate-1); [actual-gate.2](#evidence-actual-gate-2); [actual-gate.3](#evidence-actual-gate-3) | source_checked |
| <a id="claim-land-general-actual-report-gate"></a>`land.general.actual.report-gate` | pilot_policy / — | 거래신고 미확인 → 실거래 기준 판단 보류 | [actual-gate.1](#evidence-actual-gate-1); [actual-gate.2](#evidence-actual-gate-2) | candidate |
| <a id="claim-land-general-actual-unreported"></a>`land.general.actual.unreported` | law / must-not | 신고된 실제 거래가격이 아님 → 적정 실거래 기준으로 채택하지 않음 | [actual-gate.1](#evidence-actual-gate-1); [actual-gate.2](#evidence-actual-gate-2) | source_checked |
| <a id="claim-land-general-crosscheck"></a>`land.general.crosscheck` | law / must | 다른 방식 사용이 곤란·불필요하지 않음 → 다른 방식 시산가액 비교 | [crosscheck.1](#evidence-crosscheck-1); [crosscheck.proviso](#evidence-crosscheck-proviso) | source_checked |
| <a id="claim-land-general-crosscheck-allocation-ineligible"></a>`land.general.crosscheck.allocation-ineligible` | law / must-not | 토지·지상건물 일체 거래에서 합리적 배분 불가 → 해당 후보를 제외; 별도 시산가액 비교 의무는 유지 | [sales-evidence.1](#evidence-sales-evidence-1) | source_checked |
| <a id="claim-land-general-crosscheck-case-gate"></a>`land.general.crosscheck.case-gate` | pilot_policy / — | 신고·특별사유 또는 각 호 선정 사실 미확인 → 특정 사례만 보류; 비교 의무 유지 | [crosscheck.1](#evidence-crosscheck-1); [sales-evidence.1](#evidence-sales-evidence-1) | candidate |
| <a id="claim-land-general-crosscheck-future-date"></a>`land.general.crosscheck.future-date` | pilot_policy / — | 검증용 거래사례의 거래일이 기준시점 후 → 파일럿 정책: 기준시점 후 거래는 해당 후보만 채택하지 않는다. 기간 초과 예외·기재 분기는 적용하지 않으며 별도 비교 의무는 유지한다. 법적 금지 판단이 아니다. | [sales-evidence.1](#evidence-sales-evidence-1) | candidate |
| <a id="claim-land-general-crosscheck-normal-ineligible"></a>`land.general.crosscheck.normal-ineligible` | law / must-not | 거래사정이 정상적이지 않고 정상으로 보정 불가 → 해당 후보를 제외; 별도 시산가액 비교 의무는 유지 | [sales-evidence.1](#evidence-sales-evidence-1) | source_checked |
| <a id="claim-land-general-crosscheck-omission-record"></a>`land.general.crosscheck.omission-record` | law / must | 대상물건 특성 등으로 다른 방법이 곤란하거나 불필요하여 제12조제2항 단서에 따라 비교 생략 → 시산가액 비교를 생략한 사유를 감정평가서에 기재; 부득이한 일부 기재 생략은 별도 단서 | [crosscheck.proviso](#evidence-crosscheck-proviso); [crosscheck.record.law](#evidence-crosscheck-record-law); [crosscheck.record.standard](#evidence-crosscheck-record-standard); [crosscheck.report.proviso](#evidence-crosscheck-report-proviso) | source_checked |
| <a id="claim-land-general-crosscheck-sales-evidence"></a>`land.general.crosscheck.sales-evidence` | law / must | 검증에 거래사례비교법을 쓰고 도시지역 3년 초과 또는 그 밖의 지역 5년 초과 사례를 선정 → 특별사유·각 호 요건 확인 및 이유 기재 | [sales-evidence.1](#evidence-sales-evidence-1) | source_checked |
| <a id="claim-land-general-crosscheck-same-method"></a>`land.general.crosscheck.same-method` | law / must-not | 주된 방법과 검토에 제시된 방법이 동일 → 같은 방법을 반복한 시산가액을 다른 방식의 검토로 인정하지 않음; 비교 의무는 유지 | [crosscheck.1](#evidence-crosscheck-1); [crosscheck.proviso](#evidence-crosscheck-proviso) | source_checked |
| <a id="claim-land-general-crosscheck-site-ineligible"></a>`land.general.crosscheck.site-ineligible` | law / must-not | 비교표준지 선정기준에 부적합 → 해당 후보를 제외; 별도 시산가액 비교 의무는 유지 | [sales-evidence.1](#evidence-sales-evidence-1) | source_checked |
| <a id="claim-land-general-crosscheck-special-reason-absent"></a>`land.general.crosscheck.special-reason-absent` | law / must-not | 기간을 초과했고 특별한 사유가 없음 → 해당 기간 초과 후보를 제외; 별도 시산가액 비교 의무는 유지 | [sales-evidence.1](#evidence-sales-evidence-1) | source_checked |
| <a id="claim-land-general-crosscheck-unreported"></a>`land.general.crosscheck.unreported` | law / must-not | 검증용 거래사례비교법의 후보가 신고된 실제 거래가격이 아님 → 해당 사례를 사용하지 않음; 별도 시산가액 비교 의무는 유지 | [sales-evidence.1](#evidence-sales-evidence-1) | source_checked |
| <a id="claim-land-general-primary-method-gate"></a>`land.general.primary-method.gate` | pilot_policy / — | 주된 방법의 대체 예외가 적용되거나 해당 여부가 미확인 → 실제 주된 방법 확인까지 방법 결정과 방법 간 비교를 보류 | [primary-exception.1](#evidence-primary-exception-1); [crosscheck.1](#evidence-crosscheck-1) | candidate |
| <a id="claim-land-general-public-price-default"></a>`land.general.public-price.default` | law / must | 일반 토지에서 적정 실거래 기준 미채택 및 다른 예외 없음 → 공시지가기준법 | [default-price.1](#evidence-default-price-1); [default-price.2](#evidence-default-price-2) | source_checked |
| <a id="claim-land-general-sales-required"></a>`land.general.sales.required` | law / must | 적정 실거래 기준을 법인등이 채택 → 거래사례비교법 적용 | [sales-required.1](#evidence-sales-required-1) | source_checked |
| <a id="claim-land-route-auction"></a>`land.route.auction` | pilot_policy / — | 집행법원이 최저매각가격 결정을 위해 의뢰 → 경매 [720] 경로 | [auction-v-litigation.1](#evidence-auction-v-litigation-1); [auction-v-litigation.2](#evidence-auction-v-litigation-2); [auction-v-litigation.3](#evidence-auction-v-litigation-3); [auction-v-litigation.4](#evidence-auction-v-litigation-4) | candidate |
| <a id="claim-land-route-compensation-litigation"></a>`land.route.compensation-litigation` | pilot_policy / — | 보상 관련 소송 → 보상 사슬 및 소송 범위를 별도 확인 | [auction-v-litigation.1](#evidence-auction-v-litigation-1); [auction-v-litigation.2](#evidence-auction-v-litigation-2); [auction-v-litigation.3](#evidence-auction-v-litigation-3); [auction-v-litigation.4](#evidence-auction-v-litigation-4) | candidate |
| <a id="claim-land-route-compensation-project-law-confirmed"></a>`land.route.compensation-project-law-confirmed` | pilot_policy / — | 사업 근거법·특례와 적용판본 확인 → 보상 사슬을 거쳐 취득 질문으로 이동 | [entry-chain.1](#evidence-entry-chain-1); [entry-chain.2](#evidence-entry-chain-2) | candidate |
| <a id="claim-land-route-compensation-project-law-gate"></a>`land.route.compensation-project-law-gate` | pilot_policy / — | 공익사업 근거법·특례·판본 중 미확인 → 취득/사용 방법 결정 보류 | [entry-chain.1](#evidence-entry-chain-1); [entry-chain.2](#evidence-entry-chain-2) | candidate |
| <a id="claim-land-route-consulting"></a>`land.route.consulting` | pilot_policy / — | 상담·조언·정보 제공만 요청 → 상담 [750] 경로 | [report-v-advisory.1](#evidence-report-v-advisory-1); [report-v-advisory.2](#evidence-report-v-advisory-2); [report-v-advisory.3](#evidence-report-v-advisory-3) | candidate |
| <a id="claim-land-route-general"></a>`land.route.general` | pilot_policy / — | 감정평가서 의뢰이고 별도 특칙 목적이 아님 → 일반 감정평가 경로 | [mixed-purpose.1](#evidence-mixed-purpose-1); [mixed-purpose.2](#evidence-mixed-purpose-2); [report-v-advisory.1](#evidence-report-v-advisory-1); [report-v-advisory.2](#evidence-report-v-advisory-2); [report-v-advisory.3](#evidence-report-v-advisory-3) | candidate |
| <a id="claim-land-route-noncomp-litigation"></a>`land.route.noncomp-litigation` | pilot_policy / — | 비보상 계속 소송 → 집행경매 대신 비보상 소송감정 경로 | [auction-v-litigation.1](#evidence-auction-v-litigation-1); [auction-v-litigation.2](#evidence-auction-v-litigation-2); [auction-v-litigation.3](#evidence-auction-v-litigation-3); [auction-v-litigation.4](#evidence-auction-v-litigation-4) | candidate |
| <a id="claim-land-route-purpose-gate"></a>`land.route.purpose-gate` | pilot_policy / — | 의뢰 목적이 복수 또는 미확인 → 하나/복수 의뢰 여부 및 목적 확정 요청 | [mixed-purpose.1](#evidence-mixed-purpose-1); [mixed-purpose.2](#evidence-mixed-purpose-2) | candidate |
| <a id="claim-land-tax-gateway"></a>`land.tax.gateway` | pilot_policy / — | 과세 문의 → 세목·적용일·산출물 확인 후 공시 행정 자료만 안내 | [tax-reference.1](#evidence-tax-reference-1) | candidate |
| <a id="claim-land-tax-method"></a>`land.tax.method` | out_of_scope / — | 세목별 방법 또는 가액 인정 판단 → 저장소 미수록 — 외부 원문 확인([E3]) | [tax-reference.1](#evidence-tax-reference-1) | hold |
| <a id="claim-land-use-crosscheck"></a>`land.use.crosscheck` | law / must | 사용료 평가 → 다른 방법의 사용료와 비교·검토 | [comp-compare.1](#evidence-comp-compare-1) | source_checked |
| <a id="claim-land-use-price-date"></a>`land.use.price-date` | law / must | 사용재결 또는 협의성립 → 각각 사용재결 당시 또는 협의성립 당시의 가격 | [use-time-check.1](#evidence-use-time-check-1); [use-time-check.2](#evidence-use-time-check-2) | source_checked |
| <a id="claim-land-use-price-date-gate"></a>`land.use.price-date-gate` | pilot_policy / — | 사용 보상에서 협의성립/사용재결 상태 미확인 → 가격시점의 기준 사건 확인; 사용료 비교·검토 의무와 별개 | [use-time-check.1](#evidence-use-time-check-1) | candidate |
| <a id="claim-land-use-rental-cost-eligible"></a>`land.use.rental.cost-eligible` | law / may | 적정 임대사례 없음 또는 특성상 부적합 → 적산법 가능 | [use-cost.1](#evidence-use-cost-1); [use-cost.proviso](#evidence-use-cost-proviso); [use-cost.item1](#evidence-use-cost-item1); [use-cost.item2](#evidence-use-cost-item2) | source_checked |
| <a id="claim-land-use-rental-method-gate"></a>`land.use.rental.method-gate` | pilot_policy / — | 적정 임대사례 또는 토지 특성상 적합성 불명 → 방법 단정 보류 | [use-rental-body.law](#evidence-use-rental-body-law); [use-rental-body.standard](#evidence-use-rental-body-standard) | candidate |
| <a id="claim-land-use-rental-primary"></a>`land.use.rental.primary` | law / must | 토지 자체 사용 → 임대사례비교법 적용 | [use-rental-body.law](#evidence-use-rental-body-law); [use-rental-body.standard](#evidence-use-rental-body-standard) | source_checked |
| <a id="claim-land-use-rental-unpaid-check"></a>`land.use.rental.unpaid-check` | pilot_policy / — | 미지급용지 → 고시 범위 확인; 적산법 자동 전환 아님 | [use-cost.1](#evidence-use-cost-1); [use-cost.proviso](#evidence-use-cost-proviso); [use-cost.item3](#evidence-use-cost-item3) | candidate |
| <a id="claim-land-use-space-gate"></a>`land.use.space.gate` | pilot_policy / — | 기간 미확인 → 식 선택 보류 | [space-permanent.1](#evidence-space-permanent-1); [space-permanent.2](#evidence-space-permanent-2); [space-permanent.3](#evidence-space-permanent-3); [space-temporary.1](#evidence-space-temporary-1); [space-temporary.2](#evidence-space-temporary-2) | candidate |
| <a id="claim-land-use-space-permanent"></a>`land.use.space.permanent` | law / must | 사실상 영구 공간 사용 → 제22조 토지가격 × 입체이용저해율 | [space-permanent.1](#evidence-space-permanent-1); [space-permanent.2](#evidence-space-permanent-2); [space-permanent.3](#evidence-space-permanent-3) | source_checked |
| <a id="claim-land-use-space-temporary"></a>`land.use.space.temporary` | law / must | 한시적 공간 사용 → 제30조 사용료 × 입체이용저해율 | [space-temporary.1](#evidence-space-temporary-1); [space-temporary.2](#evidence-space-temporary-2) | source_checked |

## 고정 원문 문장과 탐색 근거

지정 문장 범위만 아래에 발췌했다. `navigation`은 경로 안내이지 법적 효력의 근거가 아니다.

<a id="evidence-act70-version-effective"></a>

### `act70.version.effective` — 법률 제8665호 부칙 ① 단서

`source`
- [law/009295@289333 · 부 칙 <법률 제8665호, 2007. 10. 17.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/act.addenda.txt#L1): «제70조제5항 및 제78조제7항의 개정규정은 공포한 날부터 시행한다.»

<a id="evidence-act70-version-post"></a>

### `act70.version.post` — 법률 제8665호 부칙 ② 단서

`source`
- [law/009295@289333 · 부 칙 <법률 제8665호, 2007. 10. 17.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/act.addenda.txt#L1): «이 법 시행 후 공익사업의 계획 또는 시행이 공고 또는 고시되는 사업분부터 적용한다.»

<a id="evidence-act70-version-pre"></a>

### `act70.version.pre` — 법률 제8665호 부칙 ② 본문

`source`
- [law/009295@289333 · 부 칙 <법률 제8665호, 2007. 10. 17.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/act.addenda.txt#L1): «보상계획을 공고하고 토지소유자 및 관계인에게 보상계획을 통지하는 분부터 적용한다.»

<a id="evidence-actual-gate-1"></a>

### `actual-gate.1` — 평가규칙 제2조제12호의2

`source`
- [law/006140@254883 · 원문 43행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-principles-procedure/source.md#L43): «12의2. “적정한 실거래가”란 「부동산 거래신고 등에 관한 법률」 에 따라 신고된 실제 거래가격(이하 “거래가격”이라 한다)으로서 거래 시점이 도시지역( 「국토의 계획 및 이용에 관한 법률」 제36조 제1항 제1호 에 따른 도시지역을 말한다)은 3년 이내, 그 밖의 지역은 5년 이내인 거래가격 중에서 감정평가법인등이 인근지역의 지가수준 등을 고려하여 감정평가의 기준으로 적용하기에 적정하다고 판단하는 거래가격을 말한다.»

<a id="evidence-actual-gate-2"></a>

### `actual-gate.2` — 법 제3조제1항 단서

`source`
- [law/012481@250715 · 원문 15행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-appraisal-basics/source.md#L15): «다만, 적정한 실거래가가 있는 경우에는 이를 기준으로 할 수 있다.»

<a id="evidence-actual-gate-3"></a>

### `actual-gate.3` — 610-1.5.3.1-①-3

`source`
- [apps@2100000229230 · 원문 160행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/assets/real-estate/asset-land/source.md#L160): «3. 기준시점으로부터 도시지역( 「국토의 계획 및 이용에 관한 법률」 제36조제1항제1호 에 따른 도시지역을 말한다)은 3년 이내, 그 밖의 지역은 5년 이내에 거래된 사례일 것. 다만, 특별한 사유가 있는 경우에는 그 기간을 초과할 수 있다.»

<a id="evidence-adjustment-eligibility-1"></a>

### `adjustment-eligibility.1` — 810-5.6.6-②·③·④·⑤

`source`
- [apps@2100000229230 · 원문 162행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L162): «② 그 밖의 요인 보정을 할 때에는 해당 공익사업의 시행에 따른 가격의 변동은 보정하여서는 아니 된다.»
- [apps@2100000229230 · 원문 164행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L164): «③ 그 밖의 요인을 보정하는 경우에는 대상토지의 인근지역 또는 동일수급권 안의 유사지역(이하 "인근지역등"이라 한다)의 정상적인 거래사례나 보상사례(이하 이 조에서 "거래사례등"이라 한다)를 참작할 수 있다. 다만, 이 경우에도 그 밖의 요인 보정에 대한 적정성을 검토하여야 한다.»
- [apps@2100000229230 · 원문 166행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L166): «④ 제3항의 거래사례 등(보상사례의 경우 해당 공익사업에 관한 것은 제외한다.)은 다음 각 호의 요건을 갖추어야 한다. 다만, 제4호는 해당 공익사업의 시행에 따른 가격의 변동이 반영되어 있지 아니하다고 인정되는 사례의 경우에는 적용하지 아니한다.»
- [apps@2100000229230 · 원문 168행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L168): «1. 용도지역등 공법상 제한사항이 같거나 비슷할 것»
- [apps@2100000229230 · 원문 170행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L170): «2. 실제 이용상황 등이 같거나 비슷할 것»
- [apps@2100000229230 · 원문 172행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L172): «3. 주위환경 등이 같거나 비슷할 것»
- [apps@2100000229230 · 원문 174행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L174): «4. [810-5.6.3]에 따른 적용공시지가의 선택기준에 적합할 것»
- [apps@2100000229230 · 원문 176행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L176): «⑤ 제4항의 "해당 공익사업의 시행에 따른 가격의 변동이 반영되어 있지 아니하다고 인정되는 사례의 경우"에는 그 사유를 감정평가서에 기재하여야 한다.»

<a id="evidence-auction-v-litigation-1"></a>

### `auction-v-litigation.1` — 720-①·②

`source`
- [apps@2100000229230 · 원문 8행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/purpose/overlay-auction/source.md#L8): «① 경매평가란 해당 집행법원(경매사건의 관할 법원을 말한다)이 경매의 대상이 되는 물건의 경매에서 최저매각가격(물건의 매각을 허가하는 최저가격을 말한다)을 결정하기 위해 의뢰하는 감정평가를 말한다.»
- [apps@2100000229230 · 원문 10행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/purpose/overlay-auction/source.md#L10): «② 감정평가업자가 경매평가를 수행할 때에는 감정평가관계법규에서 따로 정한 것을 제외하고는 [100 총칙]부터 [600 물건별 감정평가]까지의 규정을 적용한다.»

<a id="evidence-auction-v-litigation-2"></a>

### `auction-v-litigation.2` — 시행령 제3조

`source`
- [law/012651@265547 · 원문 49행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-appraisal-basics/source.md#L49): «법 제3조 제2항 에서 “ 「주식회사 등의 외부감사에 관한 법률」 에 따른 재무제표 작성 등 기업의 재무제표 작성에 필요한 감정평가와 담보권의 설정ㆍ경매 등 대통령령으로 정하는 감정평가”란 법 제10조 제3호 ㆍ 제4호 (법원에 계속 중인 소송을 위한 감정평가 중 보상과 관련된 감정평가는 제외한다) 및 제5호에 따른 감정평가를 말한다.»

<a id="evidence-auction-v-litigation-3"></a>

### `auction-v-litigation.3` — 법 제10조제4호

`source`
- [law/012481@250715 · 원문 23행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-appraiser-qualification/source.md#L23): «4. 법원에 계속 중인 소송 또는 경매를 위한 토지등의 감정평가»

<a id="evidence-auction-v-litigation-4"></a>

### `auction-v-litigation.4` — 2. 근거법을 확정하고 특례를 먼저 확인한다

`navigation`
- [탐색 · 원문 36행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/workflow-compensation-chain/SKILL.md#L36): «1. 사업의 근거 법률을 확정한다.»
- [탐색 · 원문 38행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/workflow-compensation-chain/SKILL.md#L38): «- 의뢰서·사업인정고시·실시계획인가 등에 근거법이 적혀 있지 않으면 "의뢰인 확인 필요"로 남긴다.»
- [탐색 · 원문 39행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/workflow-compensation-chain/SKILL.md#L39): «근거법 스킬에서 토지보상법과 다르게 정한 내용을 찾는다.»

<a id="evidence-building-cap-1"></a>

### `building-cap.1` — 건설교통부령 제344호(2002.12.31.) 부칙 제5조제2항

`source`
- [law/009471@261727 · 부 칙 <건설교통부령 제344호, 2002. 12. 31.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/rule.addenda.txt#L1): «제1항에 따라 적법한 건축물로 보는 무허가건축물등에 대한 보상을 하는 경우 해당 무허가건축물등의 부지 면적은 「국토의 계획 및 이용에 관한 법률」 제77조에 따른 건폐율을 적용하여 산정한 면적을 초과할 수 없다.»

<a id="evidence-building-cap-2"></a>

### `building-cap.2` — 국토교통부령 제5호(2013.4.25.) 부칙 제1·5조

`source`
- [law/009471@261727 · 부 칙 <국토교통부령 제5호, 2013. 4. 25.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/rule.addenda.txt#L1): «이 규칙은 공포한 날부터 시행한다.»
- [law/009471@261727 · 부 칙 <국토교통부령 제5호, 2013. 4. 25.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/rule.addenda.txt#L1): «건설교통부령 제344호 공익사업을위한토지등의취득및보상에관한법률시행규칙 부칙 제5조제2항의 개정규정은 이 규칙 시행 후 법 제15조제1항(법 제26조제1항에 따라 준용되는 경우를 포함한다)에 따라 보상계획을 공고하고 토지소유자 및 관계인에게 보상계획을 통지하는 공익사업부터 적용한다.»

<a id="evidence-building-cap-3"></a>

### `building-cap.3` — 810-6.2.1-②

`source`
- [apps@2100000229230 · 원문 204행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L204): «② 제1항 단서의 1989년 1월 24일 당시의 무허가건축물 등의 부지면적은 해당 건축물 등의 적정한 사용에 제공되는 면적을 기준으로 하되, 관련 법령에 따른 건폐율을 적용하여 산정한 면적을 초과할 수 없다.»

<a id="evidence-building-legal-1"></a>

### `building-legal.1` — 건설교통부령 제344호(2002.12.31.) 부칙 제5조제1항

`source`
- [law/009471@261727 · 부 칙 <건설교통부령 제344호, 2002. 12. 31.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/rule.addenda.txt#L1): «1989년 1월 24일 당시의 무허가건축물등에 대하여는 제24조ㆍ제54조제1항 단서ㆍ제54조제2항 단서ㆍ제58조제1항 단서 및 제58조제2항 단서의 규정에 불구하고 이 규칙에서 정한 보상을 함에 있어 이를 적법한 건축물로 본다.»

<a id="evidence-building-method-1"></a>

### `building-method.1` — 시행규칙 제33조제2항 단서

`source`
- [law/009471@261727 · 원문 59행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-objects-compensation/source.md#L59): «다만, 주거용 건축물에 있어서는 거래사례비교법에 의하여 평가한 금액(공익사업의 시행에 따라 이주대책을 수립ㆍ실시하거나 주택입주권 등을 당해 건축물의 소유자에게 주는 경우 또는 개발제한구역안에서 이전이 허용되는 경우에 있어서의 당해 사유로 인한 가격상승분은 제외하고 평가한 금액을 말한다)이 원가법에 의하여 평가한 금액보다 큰 경우와 「집합건물의 소유 및 관리에 관한 법률」 에 의한 구분소유권의 대상이 되는 건물의 가격은 거래사례비교법으로 평가한다.»

<a id="evidence-building-use-1"></a>

### `building-use.1` — 810-6.2.1-① 단서

`source`
- [apps@2100000229230 · 원문 202행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L202): «다만, 1989년 1월 24일 당시의 무허가건축물 등의 부지에 대한 감정평가는 기준시점에서의 현실적인 이용상황을 기준으로 한다.»

<a id="evidence-building-use-2"></a>

### `building-use.2` — 시행규칙 제24조

`source`
- [law/009471@261727 · 원문 167행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L167): «「건축법」 등 관계법령에 의하여 허가를 받거나 신고를 하고 건축 또는 용도변경을 하여야 하는 건축물을 허가를 받지 아니하거나 신고를 하지 아니하고 건축 또는 용도변경한 건축물(이하 “무허가건축물등”이라 한다)의 부지 또는 「국토의 계획 및 이용에 관한 법률」 등 관계법령에 의하여 허가를 받거나 신고를 하고 형질변경을 하여야 하는 토지를 허가를 받지 아니하거나 신고를 하지 아니하고 형질변경한 토지(이하 “불법형질변경토지”라 한다)에 대하여는 무허가건축물등이 건축 또는 용도변경될 당시 또는 토지가 형질변경될 당시의 이용상황을 상정하여 평가한다.»

<a id="evidence-building-use-body"></a>

### `building-use.body` — 810-6.2.1-① 본문

`source`
- [apps@2100000229230 · 원문 202행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L202): «무허가건축물 등의 부지에 대한 감정평가는 해당 토지에 무허가건축물 등이 건축될 당시의 이용상황을 기준하여 감정평가한다.»

<a id="evidence-collateral-gate-1"></a>

### `collateral-gate.1` — 710-①·②·③

`source`
- [apps@2100000229230 · 원문 8행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/purpose/overlay-collateral/source.md#L8): «① 담보평가란 담보를 제공받고 대출 등을 하는 은행ㆍ보험회사ㆍ신탁회사ㆍ일반기업체 등(이하 "금융기관등"이라 한다)이 대출을 하거나 채무자(담보를 제공하고 대출 등을 받아 채무상환의 의무를 지닌 자를 말한다)가 대출을 받기 위하여 의뢰하는 담보물건(채무자로부터 담보로 제공받는 물건을 말한다)에 대한 감정평가를 말한다.»
- [apps@2100000229230 · 원문 10행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/purpose/overlay-collateral/source.md#L10): «② 감정평가업자가 담보평가를 수행할 때에는 감정평가관계법규에서 따로 정한 것을 제외하고는 [100 총칙]부터 [600 물건별 감정평가]까지의 규정을 적용한다.»
- [apps@2100000229230 · 원문 12행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/purpose/overlay-collateral/source.md#L12): «③ 감정평가업자는 담보평가의 의뢰와 수임, 절차와 방법, 감정평가서 기재사항 등에 관한 세부사항을 금융기관등과의 협약을 통하여 따로 정할 수 있다. 다만, 이 경우에도 관계법규 및 이 기준에 어긋나서는 아니 된다.»

<a id="evidence-collateral-gate-2"></a>

### `collateral-gate.2` — 법 제5조제2항

`source`
- [law/012481@250715 · 원문 37행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-appraisal-basics/source.md#L37): «② 금융기관ㆍ보험회사ㆍ신탁회사 또는 그 밖에 대통령령 으로 정하는 기관이 대출, 자산의 매입ㆍ매각ㆍ관리 또는 「주식회사 등의 외부감사에 관한 법률」 에 따른 재무제표 작성을 포함한 기업의 재무제표 작성 등과 관련하여 토지등의 감정평가를 하려는 경우에는 감정평가법인등에 의뢰하여야 한다.»

<a id="evidence-collateral-gate-3"></a>

### `collateral-gate.3` — 평가규칙 제14조제4항

`source`
- [law/006140@254883 · 원문 33행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-methods-by-object/source.md#L33): «④ 감정평가법인등은 법 제3조 제2항 에 따라 토지를 감정평가할 때에는 제1항부터 제3항까지의 규정을 적용하되, 해당 토지의 임대료, 조성비용 등을 고려하여 감정평가할 수 있다.»

<a id="evidence-comp-alt-1"></a>

### `comp-alt.1` — 시행규칙 제18조제2항 앞문장

`source`
- [law/009471@261727 · 원문 515행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L515): «이 규칙에서 정하는 방법으로 평가하는 경우 평가가 크게 부적정하게 될 요인이 있는 경우에는 적정하다고 판단되는 다른 방법으로 평가할 수 있다.»

<a id="evidence-comp-alt-2"></a>

### `comp-alt.2` — 법 제70조제1항

`source`
- [law/009295@289333 · 원문 15행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L15): «① 협의나 재결에 의하여 취득하는 토지에 대하여는 「부동산 가격공시에 관한 법률」 에 따른 공시지가를 기준으로 하여 보상하되, 그 공시기준일부터 가격시점까지의 관계 법령에 따른 그 토지의 이용계획, 해당 공익사업으로 인한 지가의 영향을 받지 아니하는 지역의 대통령령 으로 정하는 지가변동률, 생산자물가상승률( 「한국은행법」 제86조 에 따라 한국은행이 조사ㆍ발표하는 생산자물가지수에 따라 산정된 비율을 말한다)과 그 밖에 그 토지의 위치ㆍ형상ㆍ환경ㆍ이용상황 등을 고려하여 평가한 적정가격으로 보상하여야 한다.»

<a id="evidence-comp-compare-1"></a>

### `comp-compare.1` — 시행규칙 제18조제1항

`source`
- [law/009471@261727 · 원문 513행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L513): «①대상물건의 평가는 이 규칙에서 정하는 방법에 의하되, 그 방법으로 구한 가격 또는 사용료(이하 “가격등”이라 한다)를 다른 방법으로 구한 가격등과 비교하여 그 합리성을 검토하여야 한다.»

<a id="evidence-comp-record-1"></a>

### `comp-record.1` — 시행규칙 제18조제2항 뒷문장

`source`
- [law/009471@261727 · 원문 515행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L515): «이 경우 보상평가서에 그 사유를 기재하여야 한다.»

<a id="evidence-context-acquisition-basis"></a>

### `context.acquisition-basis` — 법 제70조제1항

`source`
- [law/009295@289333 · 원문 15행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L15): «① 협의나 재결에 의하여 취득하는 토지에 대하여는 「부동산 가격공시에 관한 법률」 에 따른 공시지가를 기준으로 하여 보상하되, 그 공시기준일부터 가격시점까지의 관계 법령에 따른 그 토지의 이용계획, 해당 공익사업으로 인한 지가의 영향을 받지 아니하는 지역의 대통령령 으로 정하는 지가변동률, 생산자물가상승률( 「한국은행법」 제86조 에 따라 한국은행이 조사ㆍ발표하는 생산자물가지수에 따라 산정된 비율을 말한다)과 그 밖에 그 토지의 위치ㆍ형상ㆍ환경ㆍ이용상황 등을 고려하여 평가한 적정가격으로 보상하여야 한다. <개정 2016. 1. 19.>»

<a id="evidence-context-compensation-date"></a>

### `context.compensation-date` — 법 제67조제1항

`source`
- [law/009295@289333 · 원문 119행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L119): «① 보상액의 산정은 협의에 의한 경우에는 협의 성립 당시의 가격을, 재결에 의한 경우에는 수용 또는 사용의 재결 당시의 가격을 기준으로 한다.»

<a id="evidence-context-general-date"></a>

### `context.general-date` — 평가규칙 제9조제2항

`source`
- [law/006140@254883 · 원문 149행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-principles-procedure/source.md#L149): «② 기준시점은 대상물건의 가격조사를 완료한 날짜로 한다. 다만, 기준시점을 미리 정하였을 때에는 그 날짜에 가격조사가 가능한 경우에만 기준시점으로 할 수 있다.»

<a id="evidence-context-market-value"></a>

### `context.market-value` — 평가규칙 제5조제1항

`source`
- [law/006140@254883 · 원문 67행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-principles-procedure/source.md#L67): «① 대상물건에 대한 감정평가액은 시장가치를 기준으로 결정한다.»

<a id="evidence-crosscheck-1"></a>

### `crosscheck.1` — 평가규칙 제12조제2항 본문

`source`
- [law/006140@254883 · 원문 177행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-principles-procedure/source.md#L177): «감정평가법인등은 대상물건의 감정평가액을 결정하기 위하여 제1항에 따라 어느 하나의 감정평가방법을 적용하여 산정(算定)한 가액[이하 “시산가액(試算價額)”이라 한다]을 제11조 각 호의 감정평가방식 중 다른 감정평가방식에 속하는 하나 이상의 감정평가방법(이 경우 공시지가기준법과 그 밖의 비교방식에 속한 감정평가방법은 서로 다른 감정평가방식에 속한 것으로 본다)으로 산출한 시산가액과 비교하여 합리성을 검토해야 한다.»

<a id="evidence-crosscheck-proviso"></a>

### `crosscheck.proviso` — 평가규칙 제12조제2항 단서

`source`
- [law/006140@254883 · 원문 177행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-principles-procedure/source.md#L177): «다만, 대상물건의 특성 등으로 인하여 다른 감정평가방법을 적용하는 것이 곤란하거나 불필요한 경우에는 그렇지 않다.»

<a id="evidence-crosscheck-record-law"></a>

### `crosscheck.record.law` — 평가규칙 제13조제3항제1호

`source`
- [law/006140@254883 · 원문 45행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-report-advisory/source.md#L45): «적용한 감정평가방법 및 시산가액 조정 등 감정평가액 결정 과정( 제12조 제1항 단서 또는 제2항 단서에 해당하는 경우 그 이유를 포함한다)»

<a id="evidence-crosscheck-record-standard"></a>

### `crosscheck.record.standard` — 400-4-② 단서

`source`
- [apps@2100000229230 · 원문 318행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-procedure-and-approaches/source.md#L318): «다만, 대상물건의 특성 등으로 인하여 다른 감정평가방법을 적용하는 것이 곤란하거나 불필요한 경우에는 그러하지 아니하되 그 사유를 감정평가서에 기재하여야 한다.»

<a id="evidence-crosscheck-report-proviso"></a>

### `crosscheck.report.proviso` — 평가규칙 제13조제3항 단서

`source`
- [law/006140@254883 · 원문 43행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-report-advisory/source.md#L43): «다만, 부득이한 경우에는 그 이유를 적고 일부를 포함하지 아니할 수 있다.»

<a id="evidence-decree-version-37"></a>

### `decree.version.37` — 대통령령 제24544호 부칙 제2조

`source`
- [law/009451@291739 · 부 칙 <대통령령 제24544호, 2013. 5. 28.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/decree.addenda.txt#L1): «제37조의 개정규정은 이 영 시행 후 법 제15조제1항(법 제26조제1항에 따라 준용되는 경우를 포함한다)에 따라 보상계획을 공고하고, 토지소유자 및 관계인에게 보상계획을 통지하는 경우부터 적용한다.»

<a id="evidence-decree-version-38-2"></a>

### `decree.version.38-2` — 대통령령 제24544호 부칙 제3조

`source`
- [law/009451@291739 · 부 칙 <대통령령 제24544호, 2013. 5. 28.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/decree.addenda.txt#L1): «제38조의2의 개정규정은 이 영 시행 후 공익사업의 계획 또는 시행이 공고되거나 고시되는 경우부터 적용한다.»

<a id="evidence-decree-version-effective"></a>

### `decree.version.effective` — 대통령령 제24544호 부칙 제1조

`source`
- [law/009451@291739 · 부 칙 <대통령령 제24544호, 2013. 5. 28.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/decree.addenda.txt#L1): «이 영은 공포한 날부터 시행한다.»

<a id="evidence-default-price-1"></a>

### `default-price.1` — 법 제3조제1항 본문

`source`
- [law/012481@250715 · 원문 15행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-appraisal-basics/source.md#L15): «① 감정평가법인등이 토지를 감정평가하는 경우에는 그 토지와 이용가치가 비슷하다고 인정되는 「부동산 가격공시에 관한 법률」 에 따른 표준지공시지가를 기준으로 하여야 한다.»

<a id="evidence-default-price-2"></a>

### `default-price.2` — 평가규칙 제14조제1항

`source`
- [law/006140@254883 · 원문 13행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-methods-by-object/source.md#L13): «① 감정평가법인등은 법 제3조 제1항 본문에 따라 토지를 감정평가할 때에는 공시지가기준법을 적용해야 한다.»

<a id="evidence-entry-chain-1"></a>

### `entry-chain.1` — 2. 근거법을 확정하고 특례를 먼저 확인한다

`navigation`
- [탐색 · 원문 36행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/workflow-compensation-chain/SKILL.md#L36): «1. 사업의 근거 법률을 확정한다.»
- [탐색 · 원문 38행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/workflow-compensation-chain/SKILL.md#L38): «- 의뢰서·사업인정고시·실시계획인가 등에 근거법이 적혀 있지 않으면 "의뢰인 확인 필요"로 남긴다.»
- [탐색 · 원문 39행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/workflow-compensation-chain/SKILL.md#L39): «근거법 스킬에서 토지보상법과 다르게 정한 내용을 찾는다.»

<a id="evidence-entry-chain-2"></a>

### `entry-chain.2` — 2단계 — 우선순위 스택을 정한다

`navigation`
- [탐색 · 원문 33행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L33): «보상평가면 근거법 특례 > 토지보상법령 순서 (laws/workflow-compensation-chain)»
- [탐색 · 원문 40행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L40): «위에서부터 확인하고, 위에서 정한 것은 아래가 덮어쓰지 않는다.»

<a id="evidence-illegal-land-change-1"></a>

### `illegal-land-change.1` — 시행규칙 제24조

`source`
- [law/009471@261727 · 원문 167행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L167): «「건축법」 등 관계법령에 의하여 허가를 받거나 신고를 하고 건축 또는 용도변경을 하여야 하는 건축물을 허가를 받지 아니하거나 신고를 하지 아니하고 건축 또는 용도변경한 건축물(이하 “무허가건축물등”이라 한다)의 부지 또는 「국토의 계획 및 이용에 관한 법률」 등 관계법령에 의하여 허가를 받거나 신고를 하고 형질변경을 하여야 하는 토지를 허가를 받지 아니하거나 신고를 하지 아니하고 형질변경한 토지(이하 “불법형질변경토지”라 한다)에 대하여는 무허가건축물등이 건축 또는 용도변경될 당시 또는 토지가 형질변경될 당시의 이용상황을 상정하여 평가한다.»

<a id="evidence-illegal-land-change-2"></a>

### `illegal-land-change.2` — 건설교통부령 제344호(2002-12-31) 부칙 제6조

`source`
- [law/009471@261727 · 부 칙 <건설교통부령 제344호, 2002. 12. 31.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/rule.addenda.txt#L1): «1995년 1월 7일 당시 공익사업시행지구에 편입된 불법형질변경토지 또는 무허가개간토지(관계법령에 의하여 허가ㆍ인가 등을 받고 개간을 하여야 하는 토지를 허가ㆍ인가 등을 받지 아니하고 개간한 토지를 말한다)에 대하여는 제24조 또는 제27조제1항의 규정에 불구하고 이를 현실적인 이용상황에 따라 보상하거나 개간비를 보상하여야 한다.»

<a id="evidence-illegal-land-change-3"></a>

### `illegal-land-change.3` — 810-6.2.2-①·②

`source`
- [apps@2100000229230 · 원문 208행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L208): «① 불법형질변경 토지는 그 토지의 형질변경이 될 당시의 이용상황을 기준으로 감정평가한다. 다만, 1995년 1월 7일 당시 공익사업시행지구에 편입된 토지는 기준시점에서의 현실적인 이용상황을 기준으로 감정평가한다.»
- [apps@2100000229230 · 원문 210행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L210): «② 제1항에도 불구하고 형질변경이 된 시점이 분명하지 아니하거나 불법형질변경 여부 등의 판단이 사실상 곤란한 경우에는 사업시행자가 제시한 기준에 따른다.»

<a id="evidence-illegal-land-change-4"></a>

### `illegal-land-change.4` — 법 제67조제1항

`source`
- [law/009295@289333 · 원문 119행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L119): «① 보상액의 산정은 협의에 의한 경우에는 협의 성립 당시의 가격을, 재결에 의한 경우에는 수용 또는 사용의 재결 당시의 가격을 기준으로 한다.»

<a id="evidence-index-37-local-proviso"></a>

### `index-37.local-proviso` — 시행령 제37조제1항 단서

`source`
- [law/009451@291739 · 원문 83행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L83): «다만, 비교표준지와 같은 용도지역의 지가변동률이 조사ㆍ발표되지 아니한 경우에는 비교표준지와 유사한 용도지역의 지가변동률, 비교표준지와 이용상황이 같은 토지의 지가변동률 또는 해당 시ㆍ군 또는 구의 평균지가변동률 중 어느 하나의 지가변동률을 말한다.»

<a id="evidence-index-37-local-zone"></a>

### `index-37.local-zone` — 시행령 제37조제1항 본문

`source`
- [law/009451@291739 · 원문 83행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L83): «법 제70조 제1항 에서 “대통령령으로 정하는 지가변동률”이란 「부동산 거래신고 등에 관한 법률 시행령」 제17조 에 따라 국토교통부장관이 조사ㆍ발표하는 지가변동률로서 평가대상 토지와 가치형성요인이 같거나 비슷하여 해당 평가대상 토지와 유사한 이용가치를 지닌다고 인정되는 표준지(이하 “비교표준지”라 한다)가 소재하는 시(행정시를 포함한다. 이하 이 조에서 같다)ㆍ군 또는 구(자치구가 아닌 구를 포함한다. 이하 이 조에서 같다)의 용도지역별 지가변동률을 말한다.»

<a id="evidence-index-37-project-effect"></a>

### `index-37.project-effect` — 시행령 제37조제2항

`source`
- [law/009451@291739 · 원문 85행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L85): «제1항을 적용할 때 비교표준지가 소재하는 시ㆍ군 또는 구의 지가가 해당 공익사업으로 인하여 변동된 경우에는 해당 공익사업과 관계없는 인근 시ㆍ군 또는 구의 지가변동률을 적용한다. 다만, 비교표준지가 소재하는 시ㆍ군 또는 구의 지가변동률이 인근 시ㆍ군 또는 구의 지가변동률보다 작은 경우에는 그러하지 아니하다.»

<a id="evidence-mixed-purpose-1"></a>

### `mixed-purpose.1` — 1단계 F1–F6·2단계

`navigation`
- [탐색 · 원문 13행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L13): «의뢰서의 [300-3-①] 기본적 사항(의뢰인, 대상물건, 감정평가 목적, 기준시점, 감정평가조건, 기준가치 등)에서 확인한다.»
- [탐색 · 원문 14행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L14): «의뢰서에 없는 사실은 추측하지 않고 "의뢰인 확인 필요"로 남긴다.»
- [탐색 · 원문 40행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L40): «위에서부터 확인하고, 위에서 정한 것은 아래가 덮어쓰지 않는다.»

<a id="evidence-mixed-purpose-2"></a>

### `mixed-purpose.2` — 300-3-①

`source`
- [apps@2100000229230 · 원문 34행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-engagement/source.md#L34): «① 감정평가 수임계약에는 업무 범위를 확정하고 분쟁을 예방하기 위하여 다음 각 호의 사항을 포함하여야 한다.»
- [apps@2100000229230 · 원문 36행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-engagement/source.md#L36): «1. 의뢰인»
- [apps@2100000229230 · 원문 38행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-engagement/source.md#L38): «2. 대상물건»
- [apps@2100000229230 · 원문 40행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-engagement/source.md#L40): «3. 감정평가 목적»
- [apps@2100000229230 · 원문 42행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-engagement/source.md#L42): «4. 기준시점»
- [apps@2100000229230 · 원문 44행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-engagement/source.md#L44): «5. 감정평가조건»
- [apps@2100000229230 · 원문 46행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-engagement/source.md#L46): «6. 기준가치»
- [apps@2100000229230 · 원문 48행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-engagement/source.md#L48): «7. 관련 전문가에 대한 자문 또는 용역(이하 "자문등"이라 한다)에 관한 사항»
- [apps@2100000229230 · 원문 50행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/foundations/foundation-engagement/source.md#L50): «8. 감정평가 수수료 및 실비의 청구와 지급에 관한 사항»

<a id="evidence-no-project-comp-1"></a>

### `no-project-comp.1` — 법 제67조제2항

`source`
- [law/009295@289333 · 원문 121행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L121): «② 보상액을 산정할 경우에 해당 공익사업으로 인하여 토지등의 가격이 변동되었을 때에는 이를 고려하지 아니한다.»

<a id="evidence-no-project-comp-2"></a>

### `no-project-comp.2` — 810-5.6.6-④

`source`
- [apps@2100000229230 · 원문 166행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L166): «④ 제3항의 거래사례 등(보상사례의 경우 해당 공익사업에 관한 것은 제외한다.)은 다음 각 호의 요건을 갖추어야 한다. 다만, 제4호는 해당 공익사업의 시행에 따른 가격의 변동이 반영되어 있지 아니하다고 인정되는 사례의 경우에는 적용하지 아니한다.»

<a id="evidence-primary-exception-1"></a>

### `primary-exception.1` — 평가규칙 제12조제1항 단서

`source`
- [law/006140@254883 · 원문 175행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-principles-procedure/source.md#L175): «다만, 주된 방법을 적용하는 것이 곤란하거나 부적절한 경우에는 다른 감정평가방법을 적용할 수 있다.»

<a id="evidence-publication-override-1"></a>

### `publication-override.1` — 법 제70조제5항

`source`
- [law/009295@289333 · 원문 23행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L23): «⑤ 제3항 및 제4항에도 불구하고 공익사업의 계획 또는 시행이 공고되거나 고시됨으로 인하여 취득하여야 할 토지의 가격이 변동되었다고 인정되는 경우에는 제1항에 따른 공시지가는 해당 공고일 또는 고시일 전의 시점을 공시기준일로 하는 공시지가로서 그 토지의 가격시점 당시 공시된 공시지가 중 그 공익사업의 공고일 또는 고시일과 가장 가까운 시점에 공시된 공시지가로 한다.»

<a id="evidence-publication-override-2"></a>

### `publication-override.2` — 시행령 제38조의2제1항 각 호·제2항

`source`
- [law/009451@291739 · 원문 105행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L105): «① 법 제70조 제5항 에 따른 취득하여야 할 토지의 가격이 변동되었다고 인정되는 경우는 도로, 철도 또는 하천 관련 사업을 제외한 사업으로서 다음 각 호를 모두 충족하는 경우로 한다.»
- [law/009451@291739 · 원문 107행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L107): «1. 해당 공익사업의 면적이 20만 제곱미터 이상일 것»
- [law/009451@291739 · 원문 109행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L109): «2. 해당 공익사업지구 안에 있는 「부동산 가격공시에 관한 법률」 제3조 에 따른 표준지공시지가(해당 공익사업지구 안에 표준지가 없는 경우에는 비교표준지의 공시지가를 말하며, 이하 이 조에서 “표준지공시지가”라 한다)의 평균변동률과 평가대상토지가 소재하는 시(행정시를 포함한다. 이하 이 조에서 같다)ㆍ군 또는 구(자치구가 아닌 구를 포함한다. 이하 이 조에서 같다) 전체의 표준지공시지가 평균변동률과의 차이가 3퍼센트포인트 이상일 것»
- [law/009451@291739 · 원문 111행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L111): «3. 해당 공익사업지구 안에 있는 표준지공시지가의 평균변동률이 평가대상토지가 소재하는 시ㆍ군 또는 구 전체의 표준지공시지가 평균변동률보다 30퍼센트 이상 높거나 낮을 것»
- [law/009451@291739 · 원문 113행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L113): «② 제1항제2호 및 제3호에 따른 평균변동률은 해당 표준지별 변동률의 합을 표준지의 수로 나누어 산정하며, 공익사업지구가 둘 이상의 시ㆍ군 또는 구에 걸쳐 있는 경우 평가대상토지가 소재하는 시ㆍ군 또는 구 전체의 표준지공시지가 평균변동률은 시ㆍ군 또는 구별로 평균변동률을 산정한 후 이를 해당 시ㆍ군 또는 구에 속한 공익사업지구 면적 비율로 가중평균(加重平均)하여 산정한다. 이 경우 평균변동률의 산정기간은 해당 공익사업의 계획 또는 시행이 공고되거나 고시된 당시 공시된 표준지공시지가 중 그 공고일 또는 고시일에 가장 가까운 시점에 공시된 표준지공시지가의 공시기준일부터 법 제70조 제3항 또는 제4항 에 따른 표준지공시지가의 공시기준일까지의 기간으로 한다.»

<a id="evidence-publication-override-3"></a>

### `publication-override.3` — 810-5.6.3-①-3

`source`
- [apps@2100000229230 · 원문 120행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L120): «3. 제1호와 제2호에도 불구하고 해당 공익사업의 계획 또는 시행이 공고되거나 고시됨에 따라 취득하여야 할 토지의 가격이 변동되었다고 인정되는 경우에는 해당 공고일 또는 고시일 전의 시점을 공시기준일로 하는 공시지가로서 해당 토지의 기준시점 당시 공시된 공시지가 중에서 해당 공익사업의 공고일 또는 고시일에 가장 가까운 시점의 것으로 한다.»

<a id="evidence-recognition-change-1"></a>

### `recognition-change.1` — 810-5.6.3-④

`source`
- [apps@2100000229230 · 원문 132행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L132): «사업인정의 고시가 있은 이후에 공익사업시행지구의 확장이나 변경 등으로 토지의 세목 등이 추가고시됨에 따라 그 추가고시된 토지를 감정평가하는 경우에는 그 토지의 세목 등이 추가고시된 날짜를 사업인정고시일로 본다. 다만, 공익사업시행지구의 확장이나 변경 등이 없이 지적 분할 등에 의해 토지의 세목 등이 변경고시된 경우에는 그러하지 아니하다.»

<a id="evidence-recognition-post-1"></a>

### `recognition-post.1` — 법 제70조제4항

`source`
- [law/009295@289333 · 원문 21행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L21): «④ 사업인정 후의 취득의 경우에 제1항에 따른 공시지가는 사업인정고시일 전의 시점을 공시기준일로 하는 공시지가로서, 해당 토지에 관한 협의의 성립 또는 재결 당시 공시된 공시지가 중 그 사업인정고시일과 가장 가까운 시점에 공시된 공시지가로 한다.»

<a id="evidence-recognition-post-2"></a>

### `recognition-post.2` — 810-5.6.3-①-2

`source`
- [apps@2100000229230 · 원문 118행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L118): «2. 사업인정 후의 취득의 경우에는 사업인정고시일 전의 시점을 공시기준일로 하는 공시지가로서, 해당 토지에 대한 협의 또는 재결 당시 공시된 공시지가 중에서 해당 사업인정고시일에 가장 가까운 시점의 것으로 한다.»

<a id="evidence-recognition-pre-1"></a>

### `recognition-pre.1` — 법 제70조제3항

`source`
- [law/009295@289333 · 원문 19행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L19): «사업인정 전 협의에 의한 취득의 경우에 제1항에 따른 공시지가는 해당 토지의 가격시점 당시 공시된 공시지가 중 가격시점과 가장 가까운 시점에 공시된 공시지가로 한다.»

<a id="evidence-recognition-pre-2"></a>

### `recognition-pre.2` — 810-5.6.3-①-1

`source`
- [apps@2100000229230 · 원문 116행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L116): «사업인정(다른 법률의 규정에 따라 사업인정으로 보는 경우를 포함한다. 이하 같다) 전의 협의에 의한 취득의 경우에는 해당 토지의 기준시점 당시에 공시된 공시지가 중에서 기준시점에 가장 가까운 시점의 것으로 한다.»

<a id="evidence-report-v-advisory-1"></a>

### `report-v-advisory.1` — 1단계 F2

`navigation`
- [탐색 · 원문 19행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/workflows/workflow-appraisal/SKILL.md#L19): «담보, 경매, 도정법 정비사업, 외감법 재무보고(공공 자산 재평가 포함), 상담자문·정보제공 중 하나인가?»

<a id="evidence-report-v-advisory-2"></a>

### `report-v-advisory.2` — 법 제10조제6·7호

`source`
- [law/012481@250715 · 원문 27행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-appraiser-qualification/source.md#L27): «6. 감정평가와 관련된 상담 및 자문»
- [law/012481@250715 · 원문 29행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-appraiser-qualification/source.md#L29): «7. 토지등의 이용 및 개발 등에 대한 조언이나 정보 등의 제공»

<a id="evidence-report-v-advisory-3"></a>

### `report-v-advisory.3` — 750-1

`source`
- [apps@2100000229230 · 원문 10행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/purpose/overlay-consulting/source.md#L10): «감정평가업자가 법 제10조제6호 에 따른 감정평가와 관련된 상담 및 자문(이하 "상담자문등"이라 한다)이나 법 제10조제7호 에 따른 토지등의 이용 및 개발 등에 대한 조언이나 정보 등의 제공(이하 "정보제공등"이라 한다) 등의 업무를 수행할 때에는 감정평가관계법규에서 따로 정한 것을 제외하고는 이 절에서 정하는 바에 따르고, 이 절에서 정하지 않은 사항은 [100 총칙]부터 [600 물건별 감정평가]까지의 규정을 준용한다.»

<a id="evidence-restriction-1"></a>

### `restriction.1` — 시행규칙 제23조제1·2항

`source`
- [law/009471@261727 · 원문 161행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L161): «①공법상 제한을 받는 토지에 대하여는 제한받는 상태대로 평가한다. 다만, 그 공법상 제한이 당해 공익사업의 시행을 직접 목적으로 하여 가하여진 경우에는 제한이 없는 상태를 상정하여 평가한다.»
- [law/009471@261727 · 원문 163행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L163): «②당해 공익사업의 시행을 직접 목적으로 하여 용도지역 또는 용도지구 등이 변경된 토지에 대하여는 변경되기 전의 용도지역 또는 용도지구 등을 기준으로 평가한다.»

<a id="evidence-restriction-2"></a>

### `restriction.2` — 810-6.1.1·810-6.1.2

`source`
- [apps@2100000229230 · 원문 188행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L188): «공법상 제한을 받는 토지는 제한받는 상태대로 감정평가한다. 다만, 그 공법상 제한이 해당 공익사업의 시행을 직접 목적으로 하여 가하여진 경우에는 제한이 없는 상태를 상정하여 평가한다.»
- [apps@2100000229230 · 원문 192행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L192): «용도지역등이 변경된 토지는 기준시점에서의 용도지역등을 기준으로 감정평가한다. 다만, 다음 각 호의 어느 하나에 해당하는 경우에는 변경 전 용도지역등을 기준으로 감정평가한다.»
- [apps@2100000229230 · 원문 194행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L194): «1. 용도지역등의 변경이 해당 공익사업의 시행을 직접 목적으로 하는 경우»
- [apps@2100000229230 · 원문 196행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L196): «2. 용도지역등의 변경이 해당 공익사업의 시행에 따른 절차로서 이루어진 경우»

<a id="evidence-sales-evidence-1"></a>

### `sales-evidence.1` — 610-1.5.3.1-① 각 호 및 ②

`source`
- [apps@2100000229230 · 원문 154행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/assets/real-estate/asset-land/source.md#L154): «① 거래사례는 다음 각 호의 선정기준을 모두 충족하는 거래가격 중에서 대상토지의 감정평가에 가장 적절하다고 인정되는 거래가격을 선정한다. 다만, 한 필지의 토지가 둘 이상의 용도로 이용되고 있거나 적절한 감정평가액의 산정을 위하여 필요하다고 인정되는 경우에는 둘 이상의 거래사례를 선정할 수 있다.»
- [apps@2100000229230 · 원문 156행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/assets/real-estate/asset-land/source.md#L156): «1. 「부동산 거래신고에 관한 법률」 에 따라 신고된 실제 거래가격일 것»
- [apps@2100000229230 · 원문 158행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/assets/real-estate/asset-land/source.md#L158): «2. 거래사정이 정상적이라고 인정되는 사례나 정상적인 것으로 보정이 가능한 사례일 것»
- [apps@2100000229230 · 원문 160행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/assets/real-estate/asset-land/source.md#L160): «3. 기준시점으로부터 도시지역( 「국토의 계획 및 이용에 관한 법률」 제36조제1항제1호 에 따른 도시지역을 말한다)은 3년 이내, 그 밖의 지역은 5년 이내에 거래된 사례일 것. 다만, 특별한 사유가 있는 경우에는 그 기간을 초과할 수 있다.»
- [apps@2100000229230 · 원문 162행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/assets/real-estate/asset-land/source.md#L162): «4. 토지 및 그 지상건물이 일체로 거래된 경우에는 배분법의 적용이 합리적으로 가능한 사례일 것»
- [apps@2100000229230 · 원문 164행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/assets/real-estate/asset-land/source.md#L164): «5. [610-1.5.2.1]에 따른 비교표준지의 선정기준에 적합할 것»
- [apps@2100000229230 · 원문 166행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/assets/real-estate/asset-land/source.md#L166): «② 제1항제3호 단서의 경우에는 그 이유를 감정평가서에 기재하여야 한다.»

<a id="evidence-sales-required-1"></a>

### `sales-required.1` — 평가규칙 제14조제3항

`source`
- [law/006140@254883 · 원문 31행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/appraisal-act/apa-rule-methods-by-object/source.md#L31): «③ 감정평가법인등은 법 제3조 제1항 단서에 따라 적정한 실거래가를 기준으로 토지를 감정평가할 때에는 거래사례비교법을 적용해야 한다.»

<a id="evidence-space-permanent-1"></a>

### `space-permanent.1` — 시행규칙 제31조제1항·제22조

`source`
- [law/009471@261727 · 원문 225행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L225): «①토지의 지하 또는 지상공간을 사실상 영구적으로 사용하는 경우 당해 공간에 대한 사용료는 제22조 의 규정에 의하여 산정한 당해 토지의 가격에 당해 공간을 사용함으로 인하여 토지의 이용이 저해되는 정도에 따른 적정한 비율(이하 이 조에서 “입체이용저해율”이라 한다)을 곱하여 산정한 금액으로 평가한다.»
- [law/009471@261727 · 원문 145행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L145): «①취득하는 토지를 평가함에 있어서는 평가대상토지와 유사한 이용가치를 지닌다고 인정되는 하나 이상의 표준지의 공시지가를 기준으로 한다.»

<a id="evidence-space-permanent-2"></a>

### `space-permanent.2` — 820-5.2.1-2

`source`
- [apps@2100000229230 · 원문 50행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/source.md#L50): «2. 구분지상권을 설정하거나 임대차계약 등에 따라 사실상 영구적으로 사용하는 경우 : [810-5.6]에 따른 해당 토지의 감정평가액에 입체이용저해율을 곱하여 감정평가한다.»

<a id="evidence-space-permanent-3"></a>

### `space-permanent.3` — 810-5.6

`source`
- [apps@2100000229230 · 원문 100행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L100): «토지 보상평가는 표준지 공시지가를 기준으로 하되, 그 공시기준일부터 기준시점까지의 관련 법령에 따른 해당 토지의 이용계획, 해당 공익사업으로 인한 지가의 영향을 받지 아니하는 지역의 토지보상법 시행령으로 정하는 지가변동률, 생산자물가상승률( 「한국은행법」 제86조 에 따라 한국은행이 조사ㆍ발표하는 생산자물가지수에 따라 산정된 비율을 말한다. 이하 같다), 그 밖에 해당 토지의 위치ㆍ형상ㆍ환경ㆍ이용상황 등을 고려한 적정가격으로 감정평가한다.»

<a id="evidence-space-temporary-1"></a>

### `space-temporary.1` — 시행규칙 제31조제2항·제30조

`source`
- [law/009471@261727 · 원문 227행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L227): «②토지의 지하 또는 지상공간을 일정한 기간동안 사용하는 경우 당해 공간에 대한 사용료는 제30조 의 규정에 의하여 산정한 당해 토지의 사용료에 입체이용저해율을 곱하여 산정한 금액으로 평가한다.»

<a id="evidence-space-temporary-2"></a>

### `space-temporary.2` — 820-5.2.1-1

`source`
- [apps@2100000229230 · 원문 48행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/source.md#L48): «1. 한시적으로 사용하는 경우 : [820-5.1]에 따른 사용료의 감정평가액에 입체이용저해율을 곱하여 감정평가한다.»

<a id="evidence-tax-reference-1"></a>

### `tax-reference.1` — 법 제10조제1항·제2항 후단·제4항·제5항 본문 및 단서

`source`
- [law/001827@219361 · 원문 15행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/price-disclosure-act/pda-individual-land-price/source.md#L15): «① 시장ㆍ군수 또는 구청장은 국세ㆍ지방세 등 각종 세금의 부과, 그 밖의 다른 법령에서 정하는 목적을 위한 지가산정에 사용되도록 하기 위하여 제25조 에 따른 시ㆍ군ㆍ구부동산가격공시위원회의 심의를 거쳐 매년 공시지가의 공시기준일 현재 관할 구역 안의 개별토지의 단위면적당 가격(이하 “개별공시지가”라 한다)을 결정ㆍ공시하고, 이를 관계 행정기관 등에 제공하여야 한다.»
- [law/001827@219361 · 원문 17행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/price-disclosure-act/pda-individual-land-price/source.md#L17): «이 경우 표준지로 선정된 토지에 대하여는 해당 토지의 표준지공시지가를 개별공시지가로 본다.»
- [law/001827@219361 · 원문 21행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/price-disclosure-act/pda-individual-land-price/source.md#L21): «④ 시장ㆍ군수 또는 구청장이 개별공시지가를 결정ㆍ공시하는 경우에는 해당 토지와 유사한 이용가치를 지닌다고 인정되는 하나 또는 둘 이상의 표준지의 공시지가를 기준으로 토지가격비준표를 사용하여 지가를 산정하되, 해당 토지의 가격과 표준지공시지가가 균형을 유지하도록 하여야 한다.»
- [law/001827@219361 · 원문 23행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/price-disclosure-act/pda-individual-land-price/source.md#L23): «⑤ 시장ㆍ군수 또는 구청장은 개별공시지가를 결정ㆍ공시하기 위하여 개별토지의 가격을 산정할 때에는 그 타당성에 대하여 감정평가법인등의 검증을 받고 토지소유자, 그 밖의 이해관계인의 의견을 들어야 한다. 다만, 시장ㆍ군수 또는 구청장은 감정평가법인등의 검증이 필요 없다고 인정되는 때에는 지가의 변동상황 등 대통령령 으로 정하는 사항을 고려하여 감정평가법인등의 검증을 생략할 수 있다.»

<a id="evidence-unit-1"></a>

### `unit.1` — 시행규칙 제20조제1항

`source`
- [law/009471@261727 · 원문 529행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L529): «①취득할 토지에 건축물ㆍ입목ㆍ공작물 그 밖에 토지에 정착한 물건(이하 “건축물등”이라 한다)이 있는 경우에는 토지와 그 건축물등을 각각 평가하여야 한다. 다만, 건축물등이 토지와 함께 거래되는 사례나 관행이 있는 경우에는 그 건축물등과 토지를 일괄하여 평가하여야 하며, 이 경우 보상평가서에 그 내용을 기재하여야 한다.»

<a id="evidence-unit-2"></a>

### `unit.2` — 810-5.4

`source`
- [apps@2100000229230 · 원문 82행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L82): «토지 보상평가는 건축물 등이 없는 상태를 상정하여 감정평가한다. 다만, 건축물 등이 토지와 함께 거래되는 사례나 관행이 있어 그 건축물 등과 토지를 일괄하여 감정평가하는 경우에는 그러하지 아니하다.»

<a id="evidence-unpaid-land-1"></a>

### `unpaid-land.1` — 시행규칙 제25조제1항 본문 및 단서

`source`
- [law/009471@261727 · 원문 171행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L171): «①종전에 시행된 공익사업의 부지로서 보상금이 지급되지 아니한 토지(이하 이 조에서 “미지급용지”라 한다)에 대하여는 종전의 공익사업에 편입될 당시의 이용상황을 상정하여 평가한다. 다만, 종전의 공익사업에 편입될 당시의 이용상황을 알 수 없는 경우에는 편입될 당시의 지목과 인근토지의 이용상황 등을 참작하여 평가한다.»

<a id="evidence-unpaid-land-2"></a>

### `unpaid-land.2` — 810-6.2.3-①·②

`source`
- [apps@2100000229230 · 원문 214행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L214): «① 미지급용지는 종전의 공익사업에 편입될 당시의 이용상황을 기준으로 감정평가한다.»
- [apps@2100000229230 · 원문 216행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-acquisition/source.md#L216): «② 미지급용지의 비교표준지는 종전 및 해당 공익사업의 시행에 따른 가격의 변동이 포함되지 않은 표준지를 선정한다.»

<a id="evidence-unpaid-land-3"></a>

### `unpaid-land.3` — 법 제67조제1항

`source`
- [law/009295@289333 · 원문 119행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L119): «① 보상액의 산정은 협의에 의한 경우에는 협의 성립 당시의 가격을, 재결에 의한 경우에는 수용 또는 사용의 재결 당시의 가격을 기준으로 한다.»

<a id="evidence-use-change-1"></a>

### `use-change.1` — 국토해양부령 제427호(2012.1.2.) 부칙 제1·2조

`source`
- [law/009471@261727 · 부 칙 <국토해양부령 제427호, 2012. 1. 2.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/rule.addenda.txt#L1): «이 규칙은 공포한 날부터 시행한다.»
- [law/009471@261727 · 부 칙 <국토해양부령 제427호, 2012. 1. 2.> · 원문 1행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/sources/laws/land-compensation-act/rule.addenda.txt#L1): «제24조의 개정규정은 이 규칙 시행 후 최초로 보상계획을 공고하거나 토지소유자 및 관계인에게 보상계획을 통지하는 공익사업부터 적용한다.»

<a id="evidence-use-change-2"></a>

### `use-change.2` — 시행규칙 제24조

`source`
- [law/009471@261727 · 원문 167행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L167): «「건축법」 등 관계법령에 의하여 허가를 받거나 신고를 하고 건축 또는 용도변경을 하여야 하는 건축물을 허가를 받지 아니하거나 신고를 하지 아니하고 건축 또는 용도변경한 건축물(이하 “무허가건축물등”이라 한다)의 부지 또는 「국토의 계획 및 이용에 관한 법률」 등 관계법령에 의하여 허가를 받거나 신고를 하고 형질변경을 하여야 하는 토지를 허가를 받지 아니하거나 신고를 하지 아니하고 형질변경한 토지(이하 “불법형질변경토지”라 한다)에 대하여는 무허가건축물등이 건축 또는 용도변경될 당시 또는 토지가 형질변경될 당시의 이용상황을 상정하여 평가한다.»

<a id="evidence-use-cost-1"></a>

### `use-cost.1` — 시행규칙 제30조 단서

`source`
- [law/009471@261727 · 원문 221행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L221): «다만, 적정한 임대사례가 없거나 대상토지의 특성으로 보아 임대사례비교법으로 평가하는 것이 적정하지 아니한 경우에는 적산법으로 평가할 수 있다.»

<a id="evidence-use-cost-item1"></a>

### `use-cost.item1` — 820-5.1-1

`source`
- [apps@2100000229230 · 원문 36행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/source.md#L36): «적절한 임대사례가 없는 경우»

<a id="evidence-use-cost-item2"></a>

### `use-cost.item2` — 820-5.1-2

`source`
- [apps@2100000229230 · 원문 38행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/source.md#L38): «대상토지의 특성으로 보아 임대사례비교법으로 감정평가하는 것이 적절하지 아니한 경우»

<a id="evidence-use-cost-item3"></a>

### `use-cost.item3` — 820-5.1-3

`source`
- [apps@2100000229230 · 원문 40행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/source.md#L40): «미지급용지에 대한 사용료를 감정평가하는 경우»

<a id="evidence-use-cost-proviso"></a>

### `use-cost.proviso` — 820-5.1 단서

`source`
- [apps@2100000229230 · 원문 34행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/source.md#L34): «다만, 다음 각 호의 어느 하나에 해당하는 경우에는 적산법으로 감정평가할 수 있다.»

<a id="evidence-use-rental-body-law"></a>

### `use-rental-body.law` — 시행규칙 제30조 본문

`source`
- [law/009471@261727 · 원문 221행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L221): «토지의 사용료는 임대사례비교법으로 평가한다.»

<a id="evidence-use-rental-body-standard"></a>

### `use-rental-body.standard` — 820-5.1 첫 문장

`source`
- [apps@2100000229230 · 원문 34행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/appraisal-practice-standards/overlays/compensation/overlay-compensation-land-use/source.md#L34): «토지사용 보상평가는 임대사례비교법에 따른다.»

<a id="evidence-use-time-check-1"></a>

### `use-time-check.1` — 법 제67조제1항

`source`
- [law/009295@289333 · 원문 119행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L119): «① 보상액의 산정은 협의에 의한 경우에는 협의 성립 당시의 가격을, 재결에 의한 경우에는 수용 또는 사용의 재결 당시의 가격을 기준으로 한다.»

<a id="evidence-use-time-check-2"></a>

### `use-time-check.2` — 시행규칙 제18조제1항

`source`
- [law/009471@261727 · 원문 513행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-compensation-principles/source.md#L513): «①대상물건의 평가는 이 규칙에서 정하는 방법에 의하되, 그 방법으로 구한 가격 또는 사용료(이하 “가격등”이라 한다)를 다른 방법으로 구한 가격등과 비교하여 그 합리성을 검토하여야 한다.»

<a id="evidence-version-37-2"></a>

### `version-37.2` — 시행령 제37조

`source`
- [law/009451@291739 · 원문 83행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L83): «법 제70조 제1항 에서 “대통령령으로 정하는 지가변동률”이란 「부동산 거래신고 등에 관한 법률 시행령」 제17조 에 따라 국토교통부장관이 조사ㆍ발표하는 지가변동률로서 평가대상 토지와 가치형성요인이 같거나 비슷하여 해당 평가대상 토지와 유사한 이용가치를 지닌다고 인정되는 표준지(이하 “비교표준지”라 한다)가 소재하는 시(행정시를 포함한다. 이하 이 조에서 같다)ㆍ군 또는 구(자치구가 아닌 구를 포함한다. 이하 이 조에서 같다)의 용도지역별 지가변동률을 말한다.»
- [law/009451@291739 · 원문 83행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L83): «다만, 비교표준지와 같은 용도지역의 지가변동률이 조사ㆍ발표되지 아니한 경우에는 비교표준지와 유사한 용도지역의 지가변동률, 비교표준지와 이용상황이 같은 토지의 지가변동률 또는 해당 시ㆍ군 또는 구의 평균지가변동률 중 어느 하나의 지가변동률을 말한다.»
- [law/009451@291739 · 원문 85행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L85): «② 제1항을 적용할 때 비교표준지가 소재하는 시ㆍ군 또는 구의 지가가 해당 공익사업으로 인하여 변동된 경우에는 해당 공익사업과 관계없는 인근 시ㆍ군 또는 구의 지가변동률을 적용한다. 다만, 비교표준지가 소재하는 시ㆍ군 또는 구의 지가변동률이 인근 시ㆍ군 또는 구의 지가변동률보다 작은 경우에는 그러하지 아니하다.»
- [law/009451@291739 · 원문 87행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L87): «③ 제2항 본문에 따른 비교표준지가 소재하는 시ㆍ군 또는 구의 지가가 해당 공익사업으로 인하여 변동된 경우는 도로, 철도 또는 하천 관련 사업을 제외한 사업으로서 다음 각 호의 요건을 모두 충족하는 경우로 한다.»
- [law/009451@291739 · 원문 89행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L89): «1. 해당 공익사업의 면적이 20만 제곱미터 이상일 것»
- [law/009451@291739 · 원문 91행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L91): «2. 비교표준지가 소재하는 시ㆍ군 또는 구의 사업인정고시일부터 가격시점까지의 지가변동률이 3퍼센트 이상일 것. 다만, 해당 공익사업의 계획 또는 시행이 공고되거나 고시됨으로 인하여 비교표준지의 가격이 변동되었다고 인정되는 경우에는 그 계획 또는 시행이 공고되거나 고시된 날부터 가격시점까지의 지가변동률이 5퍼센트 이상인 경우로 한다.»
- [law/009451@291739 · 원문 93행](https://github.com/kapanet-dev/kapa_skills/blob/4d1412d9d9d29d06a034277097264b2c65193de5/laws/land-compensation-act/lca-land-compensation/source.md#L93): «3. 사업인정고시일부터 가격시점까지 비교표준지가 소재하는 시ㆍ군 또는 구의 지가변동률이 비교표준지가 소재하는 시ㆍ도의 지가변동률보다 30퍼센트 이상 높거나 낮을 것»

---

English summary: Compare land appraisal paths by assignment purpose and trace each claim to its pinned evidence. The tax gateway supplies references only; this pilot is not an appraisal or legal verification.
