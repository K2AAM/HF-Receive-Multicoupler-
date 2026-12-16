# Revision E.3: operating instructions

> **Reclassified during revision E.4 (2026-12-15): unverified experimental fallback, not a confirmed high-linearity design.** E.3's
> performance figures were computed with a Philips-era PZT2222A parameter set. Nexperia's own PXT2222A SPICE model (extraction
> dated week 25 of 2014), obtained during E.4, predicts much poorer in-band performance for the same circuit: IIP3 +30.2 / +20.3 dBm
> at 7 / 28 MHz (this document: +37.9 / +30.2), IIP2 +37 dBm at 7 MHz (+60), noise figure 14.8 to 17.3 dB (12.1 to 13.7) and
> adjacent-output isolation 38.5 dB (51). Which model is nearer the real part is not known; only a two-tone measurement on hardware
> can settle it. The figures below are kept unchanged as E.3's historical predictions. See docs/amc21-revE4-progress.md.

For the design and its analysis see [amc21-revE3.md](amc21-revE3.md); for building and testing,
[amc21-revE3-commissioning.md](amc21-revE3-commissioning.md). This replaces the E.2 instructions. What is different for the user:
the input limits (below), slightly more loss and noise, and a note on cables. **The unit has not been built. Every figure here is
simulated or calculated and has to be confirmed on the bench** (the commissioning manual says where).

## What it is, and what it is not

One receive antenna (or one of two) to eight receivers, each output buffered, about 1.2 dB of loss, 100 kHz to 30 MHz.
Noise figure about 12 dB (13.5 dB at 30 MHz) in simulation: after an active antenna that does not matter; with a small
passive antenna on the higher bands it will cost a little sensitivity.

**It is not a transmit/receive switch and must never be connected to a transmitter's output.** The MUTE input and
the overload trip protect this unit's own amplifier from strong signals picked up by the receive antenna. They do
not make it safe on a transmitting antenna, and they do not protect the receivers connected to it from a
transmitter. A station with a transmitter needs its own properly rated T/R switching.

## Connections

| Connector | Use |
| --- | --- |
| ANT A, ANT B (rear, BNC) | Receive antennas. The one not selected is terminated in 50 ohm |
| OUT 1 to OUT 8 (rear, BNC) | Receivers. Unused outputs can be left open |
| MUTE (rear, phono) | Contact closure to ground from a sequencer or the transmitter's keying line. Open = normal. About 0.1 mA flows; a positive voltage on the lead is blocked, but do not apply more than 30 V |
| DC IN (side wall, barrel jack, 2.0 mm pin, centre positive) | 15 V DC nominal, 14.5 to 18 V under load, about 0.45 A; a **linear** supply rated 0.8 A or more |

**Before connecting an active antenna or a bias tee to ANT A or ANT B, put a meter on the plug: it must read 0 V
DC.** This unit's input is a DC path to ground (a few ohms) in normal use. A bias tee belongs on the antenna side,
with its DC-blocked port towards this unit. The unit puts no DC on the antenna jacks and cannot power an antenna.

**Switch off any bias-tee (antenna power) output on the receiver connected to OUT 1.** With the unit powered every
output is DC-blocked, but with it unpowered the OUT 1 jack is either grounded (JP2 OFF) or connected straight to
ANT A (JP2 ON).

## Front panel

| Control | Down / off | Up / lit |
| --- | --- | --- |
| ANT | antenna A | antenna B |
| ATT | no attenuation | 10 dB pad in |
| AM REJECT | bypassed | medium-wave band-stop filter in (use above 3.5 MHz when broadcast signals are strong) |
| HPF | bypassed | 2 MHz high-pass filter in |
| POWER (green) | | supply present |
| OVERLOAD (red) | | **antenna disconnected**: an overload trip, MUTE asserted, or the supply too low |
| RESET (push-button) | | clears a latched overload trip |

The four toggle LEDs show the position of the switch (the relay is commanded), not that a contact has closed.

## Jumpers (inside, set once)

| Jumper | Default | Other position |
| --- | --- | --- |
| **JP1 TRIP** | **2-3 LATCH.** After an overload the antenna stays disconnected and OVERLOAD stays lit until RESET is pressed or the power is cycled | 1-2 AUTO: reconnects by itself 1.4 s after the overload ends, and keeps trying for as long as it lasts. Each try closes the relay onto the signal. Use it only where overloads are rare and brief |
| **JP2 BYPASS** | **2-3 OFF.** With the unit unpowered the antenna is disconnected and the OUT 1 jack is grounded. **The receiver on OUT 1 hears nothing when the unit is off** | 1-2 ON: with the unit unpowered, ANT A is connected straight to OUT 1 so that one receiver still works. **In that state there is no overload protection and no MUTE of any kind.** Use it only if the OUT 1 receiver can look after itself |

Pin 1 of each header is the square pad. The positions are printed beside them.

## Normal use

1. Meter the antenna plug for 0 V DC (see above). Connect antenna, receivers and supply.
2. Switch on. The antenna relay pulls in a few milliseconds after the supply is up; OVERLOAD is lit for those few milliseconds only, too briefly to notice.
3. Leave ATT off unless strong signals cause trouble. The pad lowers every signal by 10 dB and raises the level
   at which the amplifier overloads by the same amount.

## If OVERLOAD lights

| What you see | Meaning | Do |
| --- | --- | --- |
| Lit while the transmitter is keyed, out about 10 ms after | MUTE is doing its job | Nothing |
| Lit and stays lit; receivers dead | A latched overload trip: something reached about +21 dBm (0.1 W) at the jack with the pad out, or +31 dBm with it in | Find and remove the cause first. Then press RESET |
| RESET does nothing | MUTE is still asserted (RESET cannot reconnect during MUTE, by design), or the overload is still there and it trips again at once | Check the keying line; switch ATT in; look for the source |
| Lit with a dim POWER LED, or after a mains dip | Supply under about 9.5 V | Check the supply |

A power interruption clears a latched trip. If the overload is still present when power returns the unit trips and
latches again within a few milliseconds.

## Input limits

All are **engineering targets from simulation and data-sheet arithmetic. None has been tested.** Levels are at the
antenna jack from a 50 ohm source; a badly matched antenna can be up to 6 dB worse than its power suggests.
D26 and D27 are fitted in every E.3 unit.

| Condition | Limit | What happens there |
| --- | --- | --- |
| Clean reception, pad out | up to about +10 dBm total | Below compression |
| Clipping but no trip, pad out | +16 to +20 dBm | Heavy distortion on every output. Not harmful in simulation; switch ATT in |
| Trip level | about +21 dBm pad out, +31 dBm pad in | Antenna disconnected within about 2 ms (simulated; allow 6 ms) |
| **Largest signal the selected jack should ever see, pad out** | **+27 dBm (0.5 W)**: every part checked is inside its rating in simulation. **+30 dBm (1 W) is the outside target, unproven; nothing higher is claimed for any duration, however short** | At +30 dBm the simulation shows, for the milliseconds before the relay opens: clamp diode current 465 mA peak (450 mA repetitive) |
| With ATT in | 10 dB more: +37 dBm, and +40 dBm as the outside target | The pad takes 10 dB off what reaches the amplifier. The trip is then at +31 dBm |
| With MUTE asserted **before** the signal arrives | +40 dBm (10 W) at the jack | The antenna is already disconnected. Above that the gas tube on the jack may strike |
| The antenna jack that is **not** selected | +30 dBm (1 W) continuous | It is a 50 ohm, 2 W termination with no detection at all |
| Unit switched off, JP2 OFF | ANT A +40 dBm; ANT B +30 dBm | ANT A is open-circuited; ANT B is on its termination |
| Unit switched off, JP2 ON | **whatever the OUT 1 receiver can take** | The antenna goes straight to that receiver |

If D26 or D27 was lifted during commissioning (the record will say so), the limits above still apply: in simulation the
PXT2222A's 6 V reverse rating covers Q1 and Q2 without them up to +30 dBm. Refit them when you can.

## Cables and unused outputs

Unused outputs can be left open, and cables of any length can be left unterminated: in the model no combination of passive
loads on the nine connectors makes the unit oscillate, for any transistor the data sheet allows. That rests on the eight port
base stoppers being 220 ohm (R110 to R180). **Do not reduce them, and do not replace a PXT2222A with another type**, without
repeating commissioning steps 5.7a and 6.4b.

The unit has a small gain peak just above its passband, near 55 MHz (commissioning step 6.4b records how large). If a receiver
ever shows a steady carrier between 50 and 65 MHz that vanishes when the multicoupler is switched off, and that moves when a
cable is unplugged from another output, stop using the unit and repeat step 6.4b: that is the one place where this design has
little margin.

## Using MUTE with a transmitter in the station

MUTE disconnects this unit's antenna input while you transmit, so that your own signal, picked up by the receive
antenna, does not reach the amplifier. Wire the sequencer's (or the transmitter's) "ground on transmit" output to
the MUTE jack.

| Setting | Value | Why |
| --- | --- | --- |
| **MUTE asserted before RF** | **at least 20 ms** | The contacts are open about 2 ms after the mute edge in simulation (0.6 ms electrical, about 1 ms for the relay); 5 ms is the conservative bound; 20 ms gives four times that |
| **MUTE released after RF has stopped** | **at least 10 ms after the RF is gone**, including any amplifier's relay time | The unit itself waits about 10 ms more before reconnecting; treat that as margin |
| Hang time | as the sequencer allows | Longer is safer |

Measure both times on your own unit with your own sequencer before relying on them (commissioning steps 2.19, 2.20
and stage 7 step 5). If the receive antenna can pick up more than +40 dBm from your transmitter even with MUTE
asserted, this unit is not enough by itself: add a relay or a limiter ahead of it that is rated for that power.

If MUTE is released too early the overload trip acts as a backstop, and in LATCH the unit then stays disconnected
until RESET. It is not a substitute for correct sequencing.

## Power off

| JP2 | ANT A | OUT 1 | OUT 2 to OUT 8 |
| --- | --- | --- | --- |
| 2-3 OFF (default) | open circuit | grounded | dead |
| 1-2 ON | connected straight to OUT 1, unprotected | the antenna | dead |

During the few milliseconds of switching on or off, no relay state shorts or interconnects the antennas (E.2 design
document, section 5; the relay circuit is unchanged in E.3).

## What can go wrong that the unit cannot tell you

- A failed driver transistor or a welded relay contact can leave the antenna connected with no protection. The
  OVERLOAD LED would not light during an overload. A quick health check: short the MUTE jack. OVERLOAD must light
  and every receiver must go quiet. If either does not happen, do not use the unit.
- The unselected antenna jack has no protection beyond its 2 W termination.
- With JP2 on 1-2, nothing protects the OUT 1 receiver when the unit is off.
