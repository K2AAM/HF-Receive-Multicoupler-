# AMC-21 rev E.4 — sourcing review for the critical parts

Searched 2026-12-16 from distributor and aggregator pages via web search. Stock and price figures are snapshots taken from those pages, some of
them cached on unknown dates. **They are not quotes and must be rechecked at the distributor before ordering.** No order was placed and
no distributor was contacted.

**Authenticity rule.** A marketplace or broker listing is not evidence that a part is genuine.

- **Preferred:** the manufacturer, or a franchised (authorised) distributor of that manufacturer.
- **Otherwise:** an independent distributor, then incoming inspection of every part (section 3) before any of them is fitted.

## 1. Transistors from the TMC circuit

| Part | Manufacturer / status found | Where | Stock / price seen | Assessment |
| --- | --- | --- | --- | --- |
| **2N3866** (9 per board, including Q103) | **Central Semiconductor: discontinued** (product discontinuation notice PDN01114, 2019, "stock only"); DigiKey lists Central's 2N3866 PBFREE as obsolete | DigiKey | Central part obsolete | Not a future source |
| | **Microchip (Microsemi) 2N3866** — DigiKey part 150-2N3866-ND (TO-39) | DigiKey (franchised for Microchip) | Stock not shown in the snapshot | **First choice to check.** Microchip's 2N3866A (non-JAN) is listed obsolete |
| | Semicoa JAN2N3866A (military qualified) | Through Avnet (franchised) | Large minimum quantities (500) seen | Genuine, but costly and in bulk |
| | Solid State Manufacturing 2N3866 | Farnell / element14 (order code 2101467) | Listed; one snapshot showed 226 in stock at about $4 | Second choice; check the data sheet matches (fT, Cob) |
| | New Jersey Semiconductor 2N3866 | Quest Components (broker) | About 29 000 listed, $4–12 | Broker: inspect |
| **2N5160** (2 per board: Q101, Q102) | **No franchised source found.** Motorola, Solid State Manufacturing and others list it **obsolete**; New Jersey Semiconductor lists it active | Quest Components (broker), NJ Semiconductor parts | NJS 2N5160 about 5 250 listed at $23–30; other brokers a few pieces at about $20 | **Highest sourcing risk on the board.** Buy from NJ Semiconductor directly if possible, otherwise a broker with a traceability statement; inspect every part |

## 2. Other critical parts

| Part | Status / source found | Notes |
| --- | --- | --- |
| Fair-Rite 2873000202 (T1 cores A/B/C/F) | In production. DigiKey about 6 900, Newark about 2 200 in snapshots; about $0.26–0.61 | Buy 10+ (AL varies by lot) |
| Fair-Rite 2843000202 (candidate D) | Mouser about 56 900 in stock in a snapshot, about $1.15 | |
| Fair-Rite 2873000302 | Not checked in detail | Only needed for the short-core variant |
| KEMET **EC2-12NU** relays (7 per board) | **DigiKey 399-11029-5-ND, Active.** A cached DigiKey US page (retrieved 2026-09-27) showed 20,732 in stock, $2.80 each (1 off), factory lead time 29 weeks; other DigiKey regional pages showed 16–99 weeks and one backorder; RS showed it unavailable. Owner reports substantial DigiKey US stock (2026-12-16) | Confirm at order; buy the seven (plus spares) together from DigiKey |
| 1N4148W-7-F, Diodes Incorporated, SOD-123 (D201 … D502, OPT only, 8 per board) | Active; DigiKey sells it as a franchised distributor. Snapshots from different DigiKey regional sites disagreed (hundreds of thousands in stock on one, backorder on another); a few cents each | Any 1N4148W in SOD-123 from a franchised source is equivalent |
| 1N456A (D101, TMC CR1) | Microchip lists it in production; onsemi 1N456A listed active at Future Electronics | Genuine source available |
| TLV1702 (U801/U802) | Not checked in this session | TI, normally stocked |
| 1N5351BG (D611, 14 V 5 W; replaces 1N5352B) | onsemi; not checked in this session | Common part |
| Sensata-Airpax 67L090 (optional bracket thermostat) | Active at DigiKey; AC rating to confirm from the Sensata data sheet | Optional |
| TIP127, LM337, L7912, 2N6505, 1N4751A, 1N4752A, RXEF250, 1N5404 | Not checked in this session | Common parts; check at order time |
| Hammond 186E28 transformer | Not checked in this session | Any 28 VAC (REF) / 24 VAC (OPT), ≥ 2 A, floating secondary will do |

## 3. Incoming inspection (every 2N3866 and 2N5160, before fitting)

1. Markings, can finish and lead finish are consistent within the lot. Photograph them.
2. **Case–collector continuity** (ohmmeter): case connected to pin 3. A case that is not the collector is not a 2N3866 / 2N5160.
3. Junction check with a diode tester: B–E and B–C forward drops of 0.6–0.75 V; correct polarity (2N3866 NPN, 2N5160 PNP).
4. **hFE** at the operating current: 2N3866 at 50 mA, VCE 5 V; 2N5160 at 20–50 mA. Record each part; reject outliers beyond 2× the lot median.
5. **VEBO** with a 100 µA current-limited supply: the 2N3866 must not break down below about 3.5 V, the 2N5160 below about 4 V.
6. **fT screen** (optional but useful): in a simple common-emitter fixture, |h21| at 100 MHz × 100 MHz gives fT; compare with the minimum in the
   data sheet of the maker you bought from. Parts far below are relabelled low-frequency devices.
7. Keep the results with the board's worksheets; match the four output pairs by hFE where possible.
