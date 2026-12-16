# AMC-21M (E.4-M) — connector bill of materials and cost comparison

Branch `amc21-revE4-M`. Prices are **distributor listings seen on 2026-12-16** at small quantity (1–20 pieces), in the listed currency.
Recheck them when ordering. Part numbers are taken from the maker's or distributor's listing as named. Where a listing could not be
found, the price is shown as **assumed** and the part as **to confirm**. Nothing here is an order, and fabrication is not authorised.

## 1. Interfaces counted per instrument (eight outputs, PA-01 on BP-01)

| Interface | Count | RF paths through it |
| --- | --- | --- |
| FE-01 ↔ BP-01 | 1 | 2: FE OUT and BYPASS RF |
| DA-02 ↔ BP-01 | 4 | 3 each: BUS, BYP1 and BYP2. BYP2 carries no RF in use, but it has a 51 Ω termination and is kept coaxial in M / H for symmetry |
| CTRL-01 ↔ BP-01 | 1 | 0 |
| **Total** | 6 mated connector pairs | 14 RF paths (C: on row b with grounds; M / H: coaxial) |

## 2. Option C — DIN 41612 type 2C (recommended)

| Item | Part | Qty | Unit price (listing) | Extended |
| --- | --- | --- | --- | --- |
| Card male, angled, 48-way a-b-c | Harting 09 23 148 6921 | 6 | €4.59 (Bürklin 52F8390; RS 470-780 also lists it) | €27.54 |
| Backplane female, straight, 48-way a-b-c | Harting 09 23 248 6824 (Future Electronics, active), or 09 23 248 2825 (RS 740-6837, €5.36 at 1–9) | 6 | €5.36 | €32.16 |
| Coding pins | Harting coding system for 09 23; **part number to confirm with Harting** | 6–12 | assumed €0.50 | ≈ €6 |
| **Option C total** | | | | **≈ €66 (≈ US$70)** |

## 3. Option M — DIN 41612 type M with 50 Ω coax contacts

| Item | Part | Qty | Unit price (listing) | Extended |
| --- | --- | --- | --- | --- |
| Card male, angled, 24 + 8 coax cavities | Harting 09 03 124 6901 | 6 | £6.06 (RS 923-0904, £121.22 per 20) | £36.36 |
| Backplane female, straight | Harting 09 03 224 6805 | 6 | £7.99 (RS 355-5799P, £159.80 per 20) | £47.94 |
| Coax contact, angled PCB (card) | Harting 09 03 000 6262 | 14 | £11.97 (RS 741-2750) | £167.58 |
| Coax contact, straight PCB (backplane) | Harting 09 03 000 6165 | 14 | **assumed £12** (discontinued at RS; source to confirm) | £168 |
| **Option M total** | | | | **≈ £420 (≈ US$530)** |

## 4. Option H — type 2C for DC / control + SMP blind-mate RF

| Item | Part | Qty | Unit price (listing) | Extended |
| --- | --- | --- | --- | --- |
| Type 2C pairs, as option C | as above | 6 | | ≈ €66 |
| SMP edge-launch jack, card | Amphenol RF SMP-MSLD-PCE-5T | 14 | ≈ US$7.50 | US$105 |
| SMP straight PCB jack, backplane | Amphenol RF SMP-MSLD-PCS18T | 14 | ≈ US$11.39 | US$159 |
| SMP bullet | Amphenol RF SMP-FS2A-696 (or SMP-FSBA-645 at ≈ US$10.48) | 14 | ≈ US$5.23–5.89 | US$73–82 |
| **Option H total** | | | | **≈ US$410–420** |

## 5. Comparison

| | C | M | H |
| --- | --- | --- | --- |
| Connector cost per instrument | ≈ US$70 | ≈ US$530 | ≈ US$415 |
| Cost per spare DA-02 (card-side parts only) | ≈ US$5 | ≈ US$60 | ≈ US$28 |
| Simulated OPT flatness, x1.3, PA-01 on BP-01 | 0.11 dB | 0.14 dB | 0.10 dB |
| Simulated worst no-FE screen, 'limits', x1.3 (OPT) | 0.989 | 1.000 | 0.990 |
| Mechanical risk | Low | Moderate | Highest (blind-mate datum stack-up) |
| Sources | Many | Few; one contact discontinued at RS | Amphenol RF, widely stocked |

**Decision:** C. Cost was **not** the deciding factor. On simulated performance, coax is not better:
- M is the worst in both measures;
- H is equal to C, within 0.01 dB on flatness and 0.001 on the screen.

H stays the documented alternative if the fixture measurement (`amc21-revE4M-fixtures.md` section 1) shows the type 2C RF pin worse
than the estimate.
