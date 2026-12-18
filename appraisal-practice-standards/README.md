# appraisal-practice-standards — 감정평가 실무기준

「감정평가 실무기준」(국토교통부고시 제2023-522호, 2023. 9. 13. 일부개정·시행) 전 조항을 담은 컬렉션이다.
- 내용 스킬 41개
- 입구 1개
- 작업 절차 스킬 4개

**에이전트는 [00-practice-standards-start](00-practice-standards-start/SKILL.md) 부터 읽는다.**
이 README 는 사람용 색인이다. @skills 리졸버는 SKILL.md 가 없는 파일을 콘텐츠로 취급하지 않는다.

## 층 구조

폴더는 실무기준의 장 순서가 아니라 **에이전트가 규정을 쌓아 쓰는 방식**대로 나눴다. 설계 근거는 [docs/ROUTING.md](../docs/ROUTING.md) 에 있다.

| 층 | 폴더 | 실무기준 | 역할 |
|---|---|---|---|
| 입구 | [00-practice-standards-start](00-practice-standards-start/SKILL.md) | — | 작업 유형 → 작업 절차 스킬 |
| 작업 절차 | [workflows/](workflows) | — | 평가 수행, 조항 찾기, 평가서 검토, 수임 판단. 무엇을 어떤 순서로 읽을지 정한다 |
| 기반: 공통 | [foundations/](foundations) | [100]–[500] (+[900], 부칙) | 모든 평가에 깔리는 정의·윤리·수임·절차와 방법·감정평가서 |
| 기반: 물건 | [assets/](assets) | [600] | 물건 계열별 하위 폴더: real-estate · industrial · movables · intangibles · income-and-loss |
| 특칙 | [overlays/](overlays) | [700] 목적별 · [800] 보상평가 | 기반 위에 덮어쓰는 규정: purpose/ · compensation/ |

## 스킬 색인 (조항 → 스킬)

고시 순서로 배열했다. 굵은 제목은 하위 항목을 묶으며 부칙은 한 행으로 모았다. [법령명별 색인](../laws/by-name.md)

<!-- BEGIN GENERATED:index -->
| 조항 | 제목 | 스킬 |
|---|---|---|
| [100] | 총칙 | [foundation-general-provisions](foundations/foundation-general-provisions/SKILL.md) |
| [200] | 감정평가업자의 윤리 | [foundation-ethics](foundations/foundation-ethics/SKILL.md) |
| [300] | 감정평가 의뢰와 수임 | [foundation-engagement](foundations/foundation-engagement/SKILL.md) |
| [400] | 감정평가의 절차와 방법 | [foundation-procedure-and-approaches](foundations/foundation-procedure-and-approaches/SKILL.md) |
| [500] | 감정평가서 | [foundation-appraisal-report](foundations/foundation-appraisal-report/SKILL.md) |
| **[600]** | **물건별 감정평가** | 하위 항목 참조 |
| **[610]** | **토지 및 그 정착물** | 하위 항목 참조 |
| [610-1] | 토지의 감정평가 | [asset-land](assets/real-estate/asset-land/SKILL.md) |
| [610-2] | 건물의 감정평가 | [asset-building](assets/real-estate/asset-building/SKILL.md) |
| **[610-3]** | **토지와 건물의 일괄감정평가** | 하위 항목 참조 |
| [610-3.1] | 구분소유 부동산의 감정평가 | [asset-condominium](assets/real-estate/asset-condominium/SKILL.md) |
| [610-3.2] | 복합부동산의 감정평가 | [asset-land-building-composite](assets/real-estate/asset-land-building-composite/SKILL.md) |
| [610-4] | 산림의 감정평가 | [asset-forest](assets/real-estate/asset-forest/SKILL.md) |
| [610-5] | 과수원의 감정평가 | [asset-orchard](assets/real-estate/asset-orchard/SKILL.md) |
| [610-6] | 염전의 감정평가 | [asset-salt-farm](assets/real-estate/asset-salt-farm/SKILL.md) |
| [610-7] | 공사중단 건축물등의 감정평가 | [asset-suspended-construction](assets/real-estate/asset-suspended-construction/SKILL.md) |
| **[620]** | **공장재단과 광업재단** | 하위 항목 참조 |
| [620-1] | 공장재단의 감정평가 | [asset-factory-foundation](assets/industrial/asset-factory-foundation/SKILL.md) |
| [620-2] | 광업재단의 감정평가 | [asset-mining-foundation](assets/industrial/asset-mining-foundation/SKILL.md) |
| [630] | 기계기구류 | [asset-machinery](assets/industrial/asset-machinery/SKILL.md) |
| **[640]** | **의제부동산** | 하위 항목 참조 |
| [640-1] | 자동차의 감정평가 | [asset-vehicle](assets/movables/asset-vehicle/SKILL.md) |
| [640-2] | 건설기계의 감정평가 | [asset-construction-machinery](assets/movables/asset-construction-machinery/SKILL.md) |
| [640-3] | 선박의 감정평가 | [asset-ship](assets/movables/asset-ship/SKILL.md) |
| [640-4] | 항공기의 감정평가 | [asset-aircraft](assets/movables/asset-aircraft/SKILL.md) |
| **[650]** | **권리** | 하위 항목 참조 |
| [650-1] | 광업권의 감정평가 | [asset-mining-right](assets/intangibles/asset-mining-right/SKILL.md) |
| [650-2] | 어업권의 감정평가 | [asset-fishery-right](assets/intangibles/asset-fishery-right/SKILL.md) |
| [650-3] | 영업권의 감정평가 | [asset-goodwill](assets/intangibles/asset-goodwill/SKILL.md) |
| [650-4] | 지식재산권의 감정평가 | [asset-intellectual-property](assets/intangibles/asset-intellectual-property/SKILL.md) |
| **[660]** | **유가증권 등** | 하위 항목 참조 |
| [660-1] | 주식의 감정평가 | [asset-stock](assets/intangibles/asset-stock/SKILL.md) |
| [660-2] | 채권의 감정평가 | [asset-bond](assets/intangibles/asset-bond/SKILL.md) |
| [660-3] | 기업가치의 감정평가 | [asset-enterprise-value](assets/intangibles/asset-enterprise-value/SKILL.md) |
| **[670]** | **동산 등** | 하위 항목 참조 |
| [670-1] | 동산의 감정평가 | [asset-movable](assets/movables/asset-movable/SKILL.md) |
| [670-2] | 소음등으로 인한 대상물건의 가치하락분에 대한 감정평가 | [asset-noise-value-loss](assets/income-and-loss/asset-noise-value-loss/SKILL.md) |
| [670-3] | 임대료의 감정평가 | [asset-rent](assets/income-and-loss/asset-rent/SKILL.md) |
| [670-4] | 권리금의 감정평가 | [asset-key-money](assets/income-and-loss/asset-key-money/SKILL.md) |
| [670-5] | 그 밖의 물건의 감정평가 | [asset-other](assets/asset-other/SKILL.md) |
| **[700]** | **목적별 감정평가** | 하위 항목 참조 |
| [710] | 담보평가 | [overlay-collateral](overlays/purpose/overlay-collateral/SKILL.md) |
| [720] | 경매평가 | [overlay-auction](overlays/purpose/overlay-auction/SKILL.md) |
| [730] | 도시정비평가 | [overlay-urban-redevelopment](overlays/purpose/overlay-urban-redevelopment/SKILL.md) |
| [740] | 재무보고평가 | [overlay-financial-reporting](overlays/purpose/overlay-financial-reporting/SKILL.md) |
| [750] | 감정평가와 관련된 상담 및 자문 등 | [overlay-consulting](overlays/purpose/overlay-consulting/SKILL.md) |
| **[800]** | **보상평가** | 하위 항목 참조 |
| [810] | 취득하는 토지의 보상평가 | [overlay-compensation-land-acquisition](overlays/compensation/overlay-compensation-land-acquisition/SKILL.md) |
| [820] | 사용하는 토지의 보상평가 | [overlay-compensation-land-use](overlays/compensation/overlay-compensation-land-use/SKILL.md) |
| [830] | 권리의 보상평가 | [overlay-compensation-rights](overlays/compensation/overlay-compensation-rights/SKILL.md) |
| [840] | 영업손실의 보상평가 | [overlay-compensation-business-loss](overlays/compensation/overlay-compensation-business-loss/SKILL.md) |
| [900] | 행정사항 | [foundation-general-provisions](foundations/foundation-general-provisions/SKILL.md) |
| [부칙] | 부칙(개정 이력) | [foundation-general-provisions](foundations/foundation-general-provisions/SKILL.md) |
<!-- END GENERATED:index -->
