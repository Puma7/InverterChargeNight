# Changelog

All notable changes to the **Inverter Charge Night** integration will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.14.9] - 2026-12-23

A review of the whole integration, before a night finds it.

### Fixed

- **A hold outside the schedule buys nothing.** `block_discharge`, `charge_to` and the high-price
  rescue open a window with its own target. Snow nights and an override set for the night replaced
  that target, and the Bridge planner raised it on the next poll, so a hold at 40 % could charge
  the battery from the grid. The window now keeps the target it was given. An override set
  beforehand waits for the night instead of being used up; one set during the window still moves it.
- **A window that was called off stays off.** Switching the integration off or changing the
  operation mode during such a window left its deadline behind. Switched on again before it, the
  integration resumed the window, grid charging included.
- **`charge_to` and `block_discharge` work after `reset_inverter`.** The next window check ended
  them, because the inverter was still handed back. The scheduled window and the high-price rescue
  still stay away until then.
- **The captured charge limit is the one that was set.** A Kostal's register reads the limit in
  effect: about 50 W at rest, and less than the command near full or in the cold. Captured like
  that, it was written back at the window end. KOSTAL KORE's record of the last command now
  decides; without one, a reading only a resting battery gives means no limit. A restore KOSTAL
  KORE accepted while the BMS allows less counts as restored instead of being repeated.
- **No notice for the nightly restart at 03:10.** A communication fault is announced once it has
  lasted a minute, and its end only if it was announced. Grid charging is still stopped at once,
  and every incident stays in the history. An unconfirmed restore is still announced right away.
- **The Kostal state as island detection survives 03:10.** The sensor going blank for some seconds
  ended the running window and started it again. The window now ends when the state is still
  unreadable after a minute; grid charging stops at once as before.
- **The plan shown before sunrise uses the right day.** Between the window end and sunrise the
  preview took today's sunrise for a window ending tomorrow and saw nothing to bridge.
- **The absolute charge power without a unit.** An entity that reports no unit and a maximum below
  1000 counts kilowatts, as for the AC charge limit. It was written in watts.
- **A removed entry takes all its notices with it**, the repair issues for island detection, PV
  yield and date range and the two notifications included.

## [3.14.8] - 2026-11-15

A review of what 3.14.6 and 3.14.7 added, before a night finds it.

### Fixed

- **A short squeeze of the house connection no longer becomes the night's hold.** When the
  battery was found not to charge just after the connection limit had cut the charge limit for a
  wallbox (for example to 300 W), that cut was held for the rest of the stall. After the Kostal
  started, the 300 W also slowed the recovery check by hours. The hold is now what the plan asked
  for; the connection limit still applies on top of it.
- **A failed raise after the nudge keeps the stall.** If the write back up to the floor failed (a
  Modbus timeout), ICN took the nudge's low min SOC for the floor. It then ended the stall as "no
  longer has to charge", deleted the notice and raised the power again. The floor now stays the
  floor, and the verification puts it back on the inverter at once instead of at the next poll.
- **No efficiency trial while the battery does not charge.** A trial, or the search's result
  written at up to the maximum power, would have undone the hold. The search waits with
  `battery_not_charging` and records a trial that already finished.
- **A restart after the window end drops the hold.** When Home Assistant was down at the window
  end, the reset at startup now ends the stall too, keeping the notice for the morning.
- **A fog day judged at sunset stays a fog day.** A dark day with a mean of 7 °C or more at sunset
  could still arm the full charge when a clear, cold evening pulled the day's mean below 7 °C,
  possibly inside an already running window. Only a day that had no mean at sunset is confirmed
  later.
- **The day so far is stored every hour.** Today's temperature samples reached storage only when a
  day was finished or something else stored the state. A restart in the afternoon lost the warm
  midday hours and made the day look colder. The hour is measured by the clock, so a longer update
  interval loses no more, and a temperature outage stores nothing.
- **The log names the armed day's figures after midnight.** A window starting after midnight, or a
  restart inside one, logged `None of None kWh`. The armed day's figures are kept with the
  decision. Figures in the log and the notices are rounded to one decimal.
- **A nudge that broke off puts the floor back at once.** A low min SOC write that reached the
  inverter but timed out, or a nudge cancelled between its two writes, left the low value until the
  next verification. The verification now runs right away and writes only if the inverter shows a
  difference.
- **The plan no longer lands on top of a trial that just started.** The plan decided to write its
  limit, then waited for the write lock; a trial that started meanwhile at 13 kW got the plan's
  9 kW written over it, was discarded and ended the search for the window. The plan now checks
  again once it holds the lock, and leaves a trial's limit standing.
- **Stored state that cannot be read is ignored.** A stored number too large for a float no longer
  stops the PV yield check from loading. A full charge armed by 3.14.7 keeps the armed day's
  figures for the log after midnight.
- The repair text for a battery that does not charge no longer claims a nudge that may not have
  been written.
- The laboratory workflow passes `KOSTAL_REPO_PATH` to the steps that run as root explicitly.
  The current GitHub runners ignore `sudo -E`, so the Kostal check looked for the wrong checkout.

## [3.14.7] - 2026-11-08

The night of 7/8 November 2026: a foggy 7 November delivered a tenth of its forecast. The automatic
full charge armed, and the log called it "Snow mode". At 23:01 the min SOC went to 100 % under a
9000 W limit, but the Kostal did not charge: the battery sat at 17 % until the nightly internal
error at 03:10. Meanwhile the plan raised the limit step by step to 12540 W. Once the Kostal
started it charged at about 12 kW, its controller reached 85 °C, and by the window end at 04:58 it
was at 69 %.

### Changed

- **A dark day of fog is no snow.** A day now counts as dark at 10 % of its morning forecast or
  less (2 of 20 kWh; 15 % before). The next night charges to the maximum only when snow is
  plausible: the day's mean outdoor temperature was below 7 °C, or the day before was dark too.
  The temperature comes from the weather entity or the outdoor temperature sensor of the weather
  factor; without one, only the second dark day in a row arms it. A dark day that waits for a
  second one shows `low_yield_unconfirmed` in the `pv_yield` attributes, and `trigger` says
  `cold` or `second_day`.

### Fixed

- **The log names the dark day, not snow.** With no snow nights set, the window start logs
  `Very low PV yield on 2026-11-07 (2.1 of 20.6 kWh, a cold day): charging to 100%` instead of
  `Snow mode: charging to 100% (0 night(s) remaining)`.
- **A battery that does not charge is not driven harder.** The min SOC stands above the battery
  and a charge limit is written, but the SOC has not risen in 20 minutes: less than a quarter of
  what the limit should have added, and that at least 2 %. ICN then:
  - logs a warning (`The battery does not charge`) and raises a repair notice;
  - holds the charge limit where it stood, instead of raising it to the maximum against a
    battery that does not take it;
  - once per window, takes the min SOC down to the battery and raises it again, in case that
    starts the Kostal. Whether it does is not known; the log will show it.

  When the battery charges again, the hold and the notice go, and the plan raises the power if
  the deadline needs it. The next window starts without the notice. The status sensor and the
  diagnostics show `battery_not_charging`.
- Review of #53 (Sourcery and Codex):
  - Each limit counts only for the time it stood, so a limit the deadline raises does not make a
    charging battery look stuck.
  - A falling SOC is no progress and does not restart the clock.
  - After a stall, recovery is judged on the latest interval, not against the whole idle time.
  - A stale SOC reading (older than 10 minutes) and a paused 0 W limit are not judged.
  - A restart inside the window keeps the stall, its hold and its spent nudge.
  - Reaching the target, a lowered floor or an inactive window ends the stall.
  - A hold-only ad-hoc window is never watched or nudged.
  - The nudge writes a min SOC at a step the entity takes.
  - No limit is written once the window ended during the nudge's 12 seconds.
  - An outdoor temperature sensor alone is a temperature source.
  - Today's temperature samples survive a restart.
  - A dark day without a mean at sunset is confirmed when a later poll finds it cold.
  - A full charge armed by 3.14.6 on one dark day is judged again by the new rule.
  - Reaching the target ends the stall wherever it is noticed, not only in the planner. The
    window end drops the hold and keeps the notice for the morning; switching the integration
    off or removing the entry removes it.
  - The stall clock counts real seconds, so the skipped spring hour is no charging time.
- Tests: Home Assistant 2026.11 made `DeviceInfo` a dataclass with a mapping view, and a test
  merged it with `|` like a dict. It compares the two as dicts now.

## [3.14.6] - 2026-11-04

The night of 3/4 November 2026: at 23:01 the plan bought 64.1 %, at 00:16 87.4 %, and the battery
went into a sunny day far too full.

### Fixed

- **The weather factor needs a heating model that makes physical sense.** At 00:16 the weather
  factor switched on: 5.7 °C forecast against a fortnight of 8.4 °C, 5.1 kWh more per kelvin,
  47.5 % more load. The model behind it rested on 11 days with R² 0.56 and a base load of about
  -4.7 kWh a day - a house that draws less than nothing above the heating limit, so the days were
  not explained by heating and the slope was too steep. The factor now applies only to a model
  with a base load of at least 0 and every whole day of the fortnight (13, was 10). Otherwise it
  stays 1 and the night plans what the fortnight drew.
- **The bridge plan's log line names the weather factor.** Nothing in the log said why the target
  rose; while the factor scales the load the line now ends with `load x1.48 for 5.7 °C`. The
  `weather` attribute and the diagnostics also show the model's base load (`base_kwh_per_day`).
  The note comes from the plan's own weather result, not from one a projection wrote meanwhile.
- **The day the clocks change counts as a whole day.** It has 23 or 25 hours, and a whole day
  was 24. With 13 days required, the factor would have stayed off for two weeks after every
  change of the clocks, as it does right now after 25 October.

### Added

- **The weather factor's cap is the house's own.** It was fixed at 1.5. A ground-source heat pump
  in a well-insulated house draws far less extra on a frosty day than direct electric heating, so
  the new option *Highest weather factor* offers four presets: 1.2 (well insulated, ground-source
  heat pump), 1.3 (well insulated, air-source heat pump), 1.5 (average insulation, the default
  and the old value) and 2.0 (poor insulation or direct electric heating such as instantaneous
  water heaters and radiant heaters). Any number between 1.0 and 3.0 can be typed instead. The
  `weather` attribute shows the cap as `factor_max`.

## [3.14.5] - 2026-11-02

The night of 1/2 November 2026: the window charged at the 9000 W the efficiency search found and
reached its target at 00:25. Nothing else stood out - except that the 03:10 ERROR of 3.14.4 was
still there.

### Fixed

- **The nightly 03:10 refusal is a warning, for KOSTAL KORE's own error too.** 3.14.4 logged a
  `HomeAssistantError` as a warning, but KOSTAL KORE raises its own `ModbusWriteError`, a plain
  `Exception`, so the ERROR with its traceback stayed. An exception a custom integration defines
  itself (a type under `custom_components`) now counts as the device's refusal too, logged as a
  WARNING with its type and without a traceback. A standard library exception (a bug, including
  ones like `socket.gaierror`), a rejected value (`ServiceValidationError`) and invalid service
  data keep the ERROR with traceback.

## [3.14.4] - 2026-10-31

The night of 30/31 October 2026, the first on 3.14.3: the efficiency trials waited for the
battery and measured. The search finished in one night, 2.00 % loss at 9000 W, and 9000 W charged
the rest of the window. The morning restore logged at INFO only.

### Fixed

- **The Kostal's nightly internal error is a warning, not an error with a traceback.** At about
  03:10 every night the inverter reports *Server device failure* for about 15 seconds. The grid
  meter goes stale, the protection writes 0 W into the fault, and KOSTAL KORE gives up after its
  retries. The next write, 3 seconds later, succeeds. Since 20 October that left an ERROR with a
  50-line traceback in every night's log. A write the integration reports as refused by the device
  is now a WARNING without a traceback. A rejected value and any unexpected exception stay ERRORs
  with their traceback.

## [3.14.3] - 2026-10-30

The night of 29/30 October 2026: the keepalive held the charge limit all night, from 23:01 to
04:57. Two efficiency trials were thrown away for the Kostal's slow answer to a raised min SOC.

### Fixed

- **An efficiency trial is measured from when the battery charges.** At 00:08 the min SOC went up
  to 61 % and 7000 W were written; register 1038 read the battery's 51 W at rest until 00:10:49,
  and the settling ended at 00:10:27 - the trial was discarded as a start not taken. At 23:01
  5000 W read back, but the battery drew nothing for seven minutes - discarded as idle. A trial
  now waits after its settling until the limit reads back and the battery takes at least a
  quarter of the power, up to 15 minutes from its start. A limit KOSTAL KORE recorded under a
  battery at rest is no failed start, and once a trial measures, the battery reaching its floor
  ends only the trial, not the search for the window. A readback that falls back to the battery's
  rest value inside the wait, under the trial's command, keeps the trial waiting, and at the end of
  the wait the periodic verification judges the start like the sampler. A battery that takes less
  than the trial's power under its standing command counts a failed attempt for that power, so the
  same power is not tried again and again. With grid import minus house consumption as the AC
  side, a negative difference - the battery feeding the house - is no draw. A stale power reading
  never starts the measurement and is never taken for a battery at rest: it is a lost trial. A
  trial starts only when the window leaves time for the whole wait and the measurement. A battery
  that takes the trial's whole power while the limit never reads back is a start not taken, not a
  power it cannot take.
- **A trial discarded between polls hands the limit back to the plan at once.** The 7000 W stood
  13 minutes after the trial was discarded, until the next 15-minute poll. This holds whether the
  power sampler, the 15-second check or the verification of the limit ends the trial.
- **The morning's first restore of the charge limit is no error.** 3.14.2 meant to log it at
  info, but the min SOC restore marks the reset pending just before, so it still read ERROR. And
  capping the captured 22047 W to the entity's 12540 W maximum - the inverter's own "unlimited",
  every morning - is info, not a warning.

## [3.14.2] - 2026-10-29

The night of 28/29 October 2026, the first in which the efficiency search measured: 6.69 % loss
at 1000 W, 2.97 % at 3000 W, the 5000 W trial ended by the target. Three things around it went
wrong.

### Fixed

- **The charge limit lapsed for hours (house connection protection).** The Kostal's register
  1038 reads what the battery is allowed right now, about 50 W once it stands at its floor. The
  keepalive took that for somebody else's lower limit and stopped at 00:26; the 5000 W written was
  not held until 03:10. A lower reading is now judged by KOSTAL KORE's `last_commanded_value`
  (3.0.16 or later): a lower command (a 0 W stop, evcc) is left alone, even before 1038 is read
  again; the integration's own command still standing, or a lower one that still reads as lapsed
  a minute after it was first seen, means the limit in force is written again. Without that record (older KORE, after a Modbus reconnect) a
  lower reading of at least 300 W counts as another limit only while the battery draws at least
  300 W, close to it; without a battery power sensor, any such reading counts as one. KOSTAL KORE does
  not repeat a write to 1038 at all - its keepalive covers the G3 registers 1280/1282 - so the
  writer has to (KostalKore#92).
- **The first efficiency trial read a loss of 193 %.** The sign of the battery power was fixed
  from a single reading, taken before the battery charged. It is now judged on the first reading
  of at least a quarter of the trial's power, what was summed before turns with it, and the sign
  is kept for the next nights. A second such trial in a night would have ended the search with a
  false repair.
- **Every morning "communication interrupted", a quarter of an hour later "recovered".** The
  restored charge limit's reading arrives with the Kostal's slow registers, half a minute later;
  the retry a minute later confirms it. The window end's first retry is now routine (logged at
  info, no notification); a retry that fails again, or grid charging that is not off, is reported
  as before. A retry that succeeds reports the recovery at once.

## [3.14.1] - 2026-10-26

What the night of 25/26 October 2026 logged about itself. That night was as planned: 68 % in the
battery against a 35.7 % target, nothing to charge, the min SOC held at 35 % and given back at
the window end, two writes in all. Four of its lines were wrong or far too many. Behaviour is
unchanged.

### Fixed

- **The min SOC listener** compares the inverter's value with the floor at the step the inverter
  takes, as the verification does. The 35 % written for a 35.7 % target no longer reads as a
  deviation, and no verification runs for it.
- **"The battery cannot draw from the grid - not writing"** is logged once, and again only after
  it changed or a new window began. It stood 6905 times in six hours, twice for every poll.
- **"Battery SOC already at or above target"** no longer says "at startup": the check also runs
  after a target was raised in the middle of the window.
- **"Target reached, but the house connection limit stays in force until the window ends"**: it
  said the limit "stays on the inverter", although none had been written that night. The limit
  is still watched until the window ends.

## [3.14.0] - 2026-10-25

ICN learns from the house's own data (plan 018). The PV forecast does not know the roof, the
battery's nameplate is what it had when new, and both efficiencies were estimates typed into a
form. Each of these is now read from what the house measured, bounded, and applied only once
enough data stands behind it. Until then, and with the new switch off, the settings apply as
before.

### Added
- **The PV forecast, corrected by season.**
  - ICN keeps a diary: the evening's forecast for tomorrow, the morning's for today, and the PV
    meter's yield, for three years. At the first start it fills in what the recorder still knows.
  - For the planned day it uses the days within 45 days of the calendar date, in every year.
    Older years count half as much, so ageing panels come in by themselves.
  - From 14 such days it learns a **factor** (kWh against kWh) and a **band**. Each edge is
    one-sided: four days in five the sun delivered at least the lower edge, four days in five at
    most the upper one. The band is never narrower than 5 % either way.
  - The night plans with the corrected forecast. The less-sun side takes the lower edge, the room
    for the sun the upper one (new `error_margin_high_pct` in the planner).
  - The high-price rescue and the evening outlook take the morning forecast's factor, still
    without a band. The curtailment outlook takes its factor and lower edge.
- **Usable capacity, charge and discharge efficiency from the energy balance.**
  - Once a day ICN reads the recorder's five-minute means and finds stretches of steady charging
    or discharging: at least 300 W, 30 minutes and 10 % SOC.
  - The battery energy against the SOC change gives the capacity. With no PV, house consumption
    and grid import against the battery energy give both efficiencies.
  - The battery power's sign is read from the data. Implausible samples are dropped.
  - A value applies from three samples, recent ones weighted more. The capacity is bounded to
    60–105 % of the nameplate, the efficiencies to 0.75–0.99.
- **The charge efficiency the efficiency search measured** now reaches the planner, the charge
  power and the trial planning. Before, the setting's 0.90 stayed in force. Where a SOC band has
  its own optimum, its loss is taken along with its power.
- **Switch *Use learned values*,** on by default. Off, everything is still collected.
- **Sensors *PV forecast correction*** (factor, band, days, error before and after) **and *Usable
  battery capacity*** (with both efficiencies and what the plan uses). Both are also in the
  diagnostics.
- The learned data lives in its own store and is deleted with the entry. It records which
  entities each kind of value came from: a new forecast entity, PV meter or battery sensor starts
  that kind afresh and keeps the rest. A new nameplate capacity starts the capacity afresh. Runs
  from before a battery change are not read back from the recorder's statistics.
- A day the PV meter's statistics cover for fewer than 20 hours is not taken as a yield. It stays
  open and is read again later.
- Unloading writes the store and closes it, so no delayed save of the old coordinator lands over a
  reload's new one or recreates a removed entry's file.

### Lab
- `check_real_ha` calls the forecast backfill, the yield read and the battery balance against the
  real recorder. It also checks that the store is written and deleted with the entry.

### Docs
- New page *What ICN learns by itself* (DE/EN). The configuration, how-it-works and entities pages
  point to it.

## [3.13.0] - 2026-10-25

The efficiency search measures what it is meant to measure (plan 017). On 24/25 October 2026 it
ran fourteen trials at 1000 W and discarded every one with a loss of 200 %: the AC side was
KostalKore's *Grid to Battery Power*, which is the battery's DC power split by source, and the
battery side counts charging as negative. The search never got to a second power.

### Added
- **House consumption (power)** on the efficiency search page. Together with grid import it gives
  what the charger takes on the AC side: grid import minus house consumption. Example from that
  night: 1575 W from the grid, 495 W in the house, 1000 W in the battery, 7.4 % loss. Either this
  pair or a sensor of its own; the setup asks for one and refuses both. KostalKore's *Home Power*
  is suggested.
- **A repair issue when the sensors cannot be right.** Two trials with an impossible loss in a
  window end the search for that window (`sensors_implausible`) and name the AC side, the battery
  side and the ratio they read, instead of writing a new trial every twenty minutes all night.

### Fixed
- **A sensor that counts charging as negative** is turned for the measurement and the log says so
  once. The help texts claimed "the sign is handled"; it was not.
- **A loss below 0.5 % is refused** like one below zero: no AC/DC charger loses less, so both
  sensors measure the same thing.
- **The setup no longer suggests or accepts KostalKore *Grid to Battery Power*** as the AC side,
  and its help texts no longer recommend it.
- **The house connection limit credits the charger's own draw** from grid import minus house
  consumption too; without an AC sensor all import counted as foreign load.
- **The forced charge is remembered.** Once switching grid charging on lifted the charge limit and
  the window then reached its target under the raised min SOC, later windows leave the switch off
  from the start, for 30 days or until the switch or the limit entity changes. Before, every night
  switched it on again, and for the seconds until that was noticed the Kostal could draw at its
  own 21.4 kW limit. A window that did not reach its target that way remembers nothing, and
  neither does one whose switch never read off: then the forced charge itself may have charged.
  An "off" counts only when the switch reported it after it was asked to go off; KostalKore
  publishes the switch with its next settings poll, so right after a turn_on Home Assistant may
  still hold the "off" from before.
  A switch that reads on again later in the window starts the count anew, whether or not a
  stop could still be sent, and a charge with the sun up at any point from there to the window
  end proves nothing: the panels may have done it.
- **A grid import read only for the efficiency search does not stop charging when it is lost.**
  It only counts as a communication fault while it protects the house connection (a budget is
  set); otherwise a lost reading costs a trial. Switching the house connection limit off keeps
  the meter when house consumption is set and removes only the budget, and the setup overview
  shows the limit as on only with a budget. Such a meter does not require the charge-power
  entity either, so charging control can still be switched off after both.
- **The house connection limit credits the derived draw only up to the battery power plus
  25 %.** Grid import minus house consumption counts as the battery's own draw for no more than
  that, and not at all without a fresh battery power. The two meters report at different
  moments: a house load that has just risen showed in the grid import first and read as charger
  draw, which let the battery keep power the house needed. A house consumption update now
  re-evaluates the limit like a grid import update.
- **Diagnostics show the AC side the efficiency search reads**, including the derived one, and
  which of the house consumption and grid import entities are set.
- **No write-back of the rounded floor.** Charged to a min SOC rounded up to the next step, the
  verification wrote it one step down once the target was met, every night. It now keeps that
  step.
- Two log lines still said "evening rescue".

### Lab
- The simulator publishes `Grid2Bat_P` on the DC side, like the real inverter; it used to be the
  AC side, which is why the lab never showed the problem. The KostalKore campaign measures grid
  import minus `Home_P` and still finds the 8 kW optimum.

### Docs
- Efficiency search, configuration, Kostal with KOSTAL KORE and safety (DE/EN): where the AC side
  comes from, which KostalKore entities to leave empty, the forced-charge memory, and what KORE
  reads back from register 1038.

## [3.12.0] - 2026-10-24

The evening rescue becomes the **high-price rescue** and holds only what the period needs
(plan 016). It stays opt-in: nothing changes for anyone who has not switched it on.

### Changed
- **It holds what the high-price period needs, not the whole battery.** The minimum SOC goes to
  the period's need, or to the battery's level when that is lower. The floor that follows the sun
  stops at the need. Above it the battery keeps serving the house, instead of the house running
  on day-tariff grid power while the battery carries its surplus past the period into the cheap
  night. The minimum SOC is never set above the battery's level, which some inverters answer
  with a grid charge.
- **The need is reckoned tightly.** The outlook (and with it the *Evening outlook* sensor) uses
  the period's average load without the allowance (`high_price_margin_pct`) and the full forecast
  without the error margin. Both stay in the night plan, where a surplus is used up during the
  day. Falling a little short costs the difference between two day tariffs for the last minutes
  of the period; holding too much costs the night window.
- **It buys only when that pays.** Stage two needs a price entity, and the period's mean price
  has to beat the price before it divided by charge × discharge efficiency, plus 2 ct. Without a
  price entity, or with a few cents between the tariffs, it only holds.
- **It is judged afresh on every poll.** It lets go once the outlook shows the battery making it
  with 0.5 kWh to spare, and engages again on a later shortfall. In the band between the two
  nothing is written. A smaller need takes the held floor down with it. The stage used to only
  ever rise within a day, so a sunny afternoon left the battery blocked until the period.
- **A moved floor reaches the inverter at once.** When a running rescue lowers its hold or calls
  off a purchase, the new minimum SOC is written in the same poll. Before, the update returned
  early with the target already met, and the old floor stayed until the next verification.
- **An empty battery still buys when that pays.** Only holding is skipped at the minimum SOC.
- **A hold switches grid charging off.** An ad-hoc window that only holds now stops a grid
  charge left on, for example by a purchase the rescue has called off. Before, it only refrained
  from switching it on. A switch that is already off is not written.
- **A rescue running across the update gets its cap** on the first poll, also when the outlook
  has nothing missing.
- **A reset by hand stays a reset.** After `reset_inverter` ends a running rescue, the rescue
  does not open again before the period starts. Actions asked for by hand still work.
- **A window opened by an action** (`block_discharge`, `charge_to`) is no longer taken over by
  the rescue.
- **Renamed:** *High-price rescue (hold and charge)* / *Hochpreisrettung (festhalten und
  nachladen)*. Existing installations keep their entity ids; the internal key `evening_rescue`
  and the persisted state are unchanged.

### Docs
- `docs/en|de/extras.md` describe the new rules with an example; configuration, entities,
  safety and the example dashboards follow the new name. Plan 016 records the reasoning.

## [3.11.1] - 2026-10-24

Documentation in English and German, a refreshed logo, translated sensor attributes, and one
fix for the modelled day.

### Docs
- **A short README in English and German** (`README.md`, `README.de.md`) instead of 1480 lines:
  what the integration does, highlights, quick start, and an index of the documentation.
- **The documentation lives in `docs/en/` and `docs/de/`**, page by page: installation, how it
  works, every setting with its default, safety, efficiency search, exceptions and extras,
  entities and actions, dashboard, troubleshooting and FAQ, Kostal with KOSTAL KORE, morning
  discharge, development. Every statement was checked against the code; several that the old
  README got wrong are corrected:
  - In Headroom mode the planned charge power is only shown, not written, unless a house
    connection limit or an efficiency result exists.
  - An unreadable grid import sensor pauses charging (0 W); it does not fall back to the
    minimum charge power.
  - The grid charge switch is not captured and restored; it is switched off at the window end.
  - The forecast entity is chosen by the day the window ends.
  - The evening reserve, the safety buffer and the weather factor belong to the Bridge planner,
    and `plan_target_soc` always runs the Bridge planner.
- **Diagrams** (`docs/images/`, light and dark, English and German): a night and the following
  day, the parts of the target, how the parts fit together. Drawn by
  `scripts/docs_graphics/make_diagrams.py`.
- **Screenshots** of the real Home Assistant interface in both languages, taken in the lab.
- **An example dashboard** (`docs/examples/dashboard.yaml`, German `dashboard.de.yaml`) with
  cards that ship with Home Assistant.
- The old pages `docs/kostal-kore.md`, `docs/morning-discharge.md`, `docs/setup-and-efficiency.md`
  and `docs/overnight-debugging.md` point to their new places.

### Changed
- **Logo and icon redrawn** as clean vectors, with a variant for the dark theme and a logo with
  wordmark (`brand/`: `icon`, `dark_icon`, `logo`, `dark_logo`, each also `@2x`). Drawn by
  `scripts/docs_graphics/make_brand.py`.
- The help text of *Operation Mode* names the documentation page *Morning discharge* instead of
  the old file path. Home Assistant does not allow URLs in translations (hassfest).
- `quality_scale.yaml` points to the new pages and counts the documented actions
  (`docs-actions`: done).

### Fixed
- **The sunset of the planned day, not today's.** `sun.sun`'s `next_setting` is today's sunset
  until it has passed, so a plan made before sunset for a night window (a window starting at
  17:00, or `plan_target_soc` in the afternoon) took a sunset before its own window end. The
  modelled day then saw no sun and bridged until that sunset, and the upper bound counted no
  daytime load. Found in the lab while taking the screenshots: crossover 17:53 today instead of
  08:18 tomorrow. The sunset is now moved onto the solar day of the sunrise the plan uses. A
  window starting after sunset, such as 23:00–05:00, was not affected.
- German: the description of the action *Kommunikationsdiagnose* was still English, and its
  inverter field spoke of resetting (also in English).
- English: *Operation mode* and its state *Night charge* in sentence case like every other name.

### Added
- **Translated attributes.** The attributes of *Target SOC*, *Next high-price period*, *Evening
  outlook*, *Planned charge power*, *Charge power left by the house connection* and *Efficiency
  search* have names in English and German, and the values of `plan_reason`, `operation_mode`,
  `adhoc_reason` and `discharge_block` are translated too. The attribute keys themselves, which
  templates use, do not change.

## [3.11.0] - 2026-10-24

The night target no longer has to sit on the edge of the bare need (plan 015). On 23/24 October
it was 44 % on 35.8 kWh, and the next morning the evening outlook was already 0.85 kWh short.
Every new setting leaves the target exactly as before at its default. They live on the new
options page "Safety buffer, safety level and weather".

### Added
- **Safety buffer** (`safety_buffer_kwh`, default 0). The target carries it above the lower
  bound, but only into room the upper bound leaves, so it can never make tomorrow's PV spill.
  A conflict carries none, and without a forecast it rides on the lower bound. It is bought
  once and carried, because each night plans from the battery as it finds it. The buffer
  applied and whether the upper bound cut it short are logged and shown as `buffer_soc` and
  `buffer_capped`.
- **Safety level of the planned consumption** (`load_safety_level`: `mean` as before, `p75`,
  `p90`). Each hour of the learned profile takes the upper quantile of its 14 days, never
  below its mean, and the mean below seven days. Only the lower bound and the evening's
  cautious surplus use it. The room for the PV stays on the mean.
- **Modelled day** (`bridge_model`: `fixed_delay` as before, `modelled` opt-in). Tomorrow runs
  in five-minute steps from the window end to the end of the high-price period. The need load
  against the cautious forecast curve gives the lower bound, and the mean load against the
  generous curve gives the upper bound. The crossover is when the PV first carries the need,
  and a day it never does is bridged to its end. With the daily PV meter, the PV curve per
  clock hour is learned from the last fortnight; otherwise it is a clear-sky bell. The
  modelled crossover goes to the plan, the log and the sensor.
- **Weather** (`weather_entity`, `outdoor_temperature_entity`, `heating_limit_c`, all
  optional). A heating-degree model `daily kWh = a + b × max(0, limit − T)` is fitted over the
  whole days behind the profile and scales the need for the planned day's forecast mean,
  between −15 % and +50 %.
  - It applies only with ten days, three kelvin of spread, a positive slope and R² ≥ 0.3, so
    without electric heating nothing changes.
  - The forecast comes from `weather.get_forecasts`: the daily forecast, the hourly one as a
    fallback, °F converted, cached for 30 minutes.
  - Temperatures come from the sensor's statistics, or from a diary of the weather entity
    kept by the polls.
  - Status, slope and factor are shown in the sensor attribute and the diagnostics as
    `weather`.

### Changed
- The planning menu no longer lists "disable poor PV yield detection" a second time; it stays
  under "disable features". Menus stay within seven entries.

### Docs
- `plans/015-planer-puffer-lernen-wetter.md`: the master plan.

## [3.10.11] - 2026-10-22

### Added
- **When the house connection cannot be protected, the min SOC comes down** (Pascal: safety
  first). A raised min SOC makes a Kostal charge from the grid at whatever limit it holds - 22 kW
  of its own. Two wallboxes at 33 kW plus that would run well over a 63 A connection for hours.
  When the connection needs a lower charge limit (`_grid_limited`) and the inverter's limit reads
  above it or cannot be read, after a failed write, a failed rewrite or a limit the inverter does
  not hold, the min SOC goes down to the current SOC, rounded down (never below the user's
  minimum), for the rest of the window. The current SOC rather than the original 8 %: the battery
  stops charging and does not discharge either. The floor is capped there for the window, a
  restart included; grid charging is not switched on again; the window end restores the original
  min SOC; the next window starts over. Logged as an error, and shown as
  `min_soc_released_for_connection` on the status sensor and in the diagnostics.
- Review of #41 (Codex):
  - An unreadable charge limit while the connection needs throttling counts as failed throttling.
  - With the SOC unknown or below the user's minimum, the fallback is the user's minimum. It is
    no longer the captured original, which can lie well above the battery.
  - A poll that was already writing its raised floor when the release came is put right once it
    is done.
  - Replacing the min SOC or charge-limit control clears the release.
- **A min SOC restore waits out KostalKore's refresh cooldown.** KostalKore publishes a write
  through a debouncer with a 10-second cooldown. When the floor had been taken down seconds
  before the window ended, the restore to 8 % was published only after that cooldown, and the
  reset counted as failed. CI `check_grid` caught it: island mode came 100 ms after the release.
  When the feedback does not match yet, the restore now waits for it, as long as the charge-limit
  confirmation does (12 s).

## [3.10.10] - 2026-10-22

### Fixed
- **No efficiency trial without room for its minimum energy.** The check before a trial counted
  the settling and the five minutes, but not the 0.3 kWh a trial has to measure. On 21/22 October
  0.29 kWh were left to the 21.8 % target, a trial at 1000 W started and could never finish. A
  trial now starts only when the charge left covers the settling plus the larger of five
  minutes and 0.3 kWh.
- **A trial on a battery that does not charge ends after its minimum duration.** The same night
  the Kostal did not charge at all under a min SOC 1 % above the battery: 0 W for half an hour at
  a 1000 W limit. Drawing less than a quarter of the setpoint after five minutes ends the trial
  without a failed attempt against that power (`battery_not_charging`), and no further trial
  runs in this window.
- **No trials written over a limit the inverter lowered itself.** From 23:31 the Kostal held its
  charge limit at 51 W, and the search wrote 1000 W to register 1038 every 15 minutes until
  05:00: 22 writes, each ignored, each an ERROR in the log. A trial discarded because the inverter
  lowered the limit now ends the search for the window (`inverter_lowered_limit`), and so do two
  trial starts the inverter did not take (`charge_limit_not_taken`). One failed start is tried
  again: at 23:01 a start right after ManualCharge went off failed once and the next went through.
- Review of #40: a trial that started late but charges now is not taken for idle, whatever its
  average so far; only failed starts in a row count; the stop for the window survives a restart
  inside it; and a trial starts only when the window has time for its minimum energy, not just
  for its five minutes (18 minutes after settling at 1 kW) (Codex and CodeRabbit on #40).
- Review of #41: the failed-start count survives a reload inside the window, and the 15-second
  check asks for a refresh once an idle trial reaches its five minutes, so it ends then and not
  at the next 15-minute poll (Codex on #41).
- A limit the inverter lowers during a measurement stops the search for the window even when the
  power sampler notices it before the verification does. Before, the sampler discarded the trial
  without stopping the search (CodeRabbit on #40).
- Two trials lost to stale, missing or interrupted power readings end the search for the
  window (`power_telemetry_lost`), counted across a reload. Before, a sensor that reports 0 W
  only when it changes made every poll write a new trial (CodeRabbit on #40).
- Only a trial whose limit was confirmed and then fell stops the search as
  `inverter_lowered_limit`. A trial never confirmed after its settling, for instance because a slow
  register still showed the previous, lower trial, counts as a start the inverter did not take.
  Only a confirmed limit clears that count, so an accepted write that never reads back cannot
  restart the trials every poll (CI on #41).
- Second Codex review of #40:
  - A power sensor or energy counter that is missing when the settling ends counts toward
    `power_telemetry_lost`. Before, every poll wrote a new trial for as long as it was gone
    (also CodeRabbit on #41).
  - The time check budgets the lowest draw a trial still counts with (80 % of the setpoint):
    22.5 minutes after settling at 1 kW, not 18.
  - A start cancelled because the window ended or the entry unloads while the write waited is
    no longer counted as a start the inverter refused.
  - Replacing the charge limit or a power/energy entity in the options lifts the window's stop
    and its counts, which the old entity earned.
- Third Codex review of #40:
  - Replacing a measurement entity also ends a running trial. Its listener, meter baseline and
    SOC band belong to the old entities, and it would have filed a corrupt sample under the
    new signature.
  - With energy meters a trial runs its full 20 minutes, and the checks before it now budget that
    time and the charge it takes. Before, a 10 kW trial could start eight minutes before the end.
  - Energy meters that reset or drop out during a measurement count toward
    `power_telemetry_lost` like the power readings.
- Fourth Codex review of #40:
  - One idle trial no longer ends the window. Its power is left out for the rest of the window
    and the search tries the next one; a second idle trial ends it (`battery_not_charging`).
    An inverter or BMS with a minimum charge rate that idles at 1 kW but charges at 3 kW kept
    the search stuck on 1 kW night after night. The idle count survives a reload.
  - Extending a running ad-hoc window moves its stop, counts and left-out powers to the new
    end. They are keyed to the window end, so an extension started the futile trials over.

### Docs
- `docs/kostal-kore.md`: a min SOC only 1 % above the battery did not make the Kostal charge.
- `docs/kostalkore-wishlist.md`: the nightly 03:10 inverter fault published as 0 % SoC, 0 Hz and
  0 V, and the negative-home-power warnings (Puma7/KostalKore#85).

## [3.10.9] - 2026-10-21

### Changed
- **The efficiency search measures over the min SOC.** On the field Kostal `Battery:ManualCharge`
  is a forced charge and 3.10.8 keeps it off for the window; the search waited for the switch and
  never measured (`grid_charge_not_confirmed` all night). Where the switch is suspended and the
  raised min SOC lies above the battery level, the inverter charges from the grid by itself under
  the written limit - the trial's power, kept alive every 20 s - and that is now a measurement.
- **Coarse to fine instead of golden section** (Pascal's design). A coarse pass upwards, 2 kW
  apart, until the loss has risen twice in a row, each time against the point before (a loss that
  falls again starts the count over); then the gap between the best power and its nearest
  measured neighbour is halved on either side, down to 250 W. Neighbours within the measured
  uncertainty of the best end it early. A side next to the best that could not be measured
  keeps the search open for another night (Codex on #39). Golden section narrowed on two noisy
  samples and assumed a clean minimum; the coarse pass sees the curve first. Trials above the
  control's maximum are not asked for.
- **A trial measures until its loss is known.** Besides the five minutes and 0.3 kWh, the loss is
  taken per minute and the trial ends once the standard error of those is below 0.15 percentage
  points, or after 20 minutes. The error is stored with each result (`uncertainty_by_power_pct`).
  A trial measured with energy meters runs the 20 minutes and stores no error: the per-minute
  losses come from the power sensors and say nothing about the meters' resolution (CodeRabbit
  on #39).
- **A trial starts only when the window has enough charge and time left to finish it**
  (`not_enough_charge_left`). One the target still ends past the minimum is kept, with the
  uncertainty it reached; the window end no longer cuts one short (CodeRabbit on #39).

### Lab
- **New lab campaign: efficiency over the floor.** Real HA, real KORE, the emulated Kostal with
  the forced charge and the float readback: the switch goes on once and off again at once, the
  search runs over the min SOC with twelve trials, and finds the fixture's 8 kW optimum.

## [3.10.8] - 2026-10-21

### Fixed
- **Grid charging is no longer switched on and off every 15 minutes all night.** The night of
  20/21 October, from the field log: each poll switched `Battery:ManualCharge` on, and a
  second later switched it off again - 28 relay switchings, each with a grid draw of up to
  12 kW for a few seconds. Three causes worked together:
  - KORE compares its readback exactly, and the Kostal answers a written 1000 W with 997.9 to
    999.9 W. Every write counted as failed, and a failed protective write pauses grid
    charging. A write KORE calls unconfirmed now counts as held when the next reading has
    moved to within 100 W of it. KORE republishes the old value with a new timestamp on every
    fast poll, so only a changed value is evidence; the reading may take a few seconds
    (`LIMIT_FEEDBACK_WAIT_S`).
  - On the Kostal, `Battery:ManualCharge` is a forced charge: within a second of switching it
    on the charge limit read 22.3 kW, a limit written while it is on is ignored, and the min SOC
    register read one point higher for a minute or two (the 44/45 % steps every 15 minutes in
    the history - the integration wrote the min SOC three times that night). The limit
    is now written again right after switching on - KORE reads that one back directly - and
    rechecked `SWITCH_ON_RECHECK_S` later. If switching on lifted it, grid charging goes off at
    once, stays off for the rest of the window (a restart inside it included), and the
    planned limit is written back. The raised min SOC keeps charging the battery, under that
    limit, as it did through the whole of that night. Right after the switch-on KORE may still
    show the switch as off - it publishes it with its next settings poll - so the switch-off
    there does not rely on that state (found in the lab), nor does the recheck 45 s later
    (Codex on #38); the switch-off is sent once, not again by a check that read the state from
    before the write. A suspended switch is off for the efficiency search too, whatever KORE still
    shows - after dark the lab saw it start a trial on that stale "on". A planned limit written
    back after the switch-off, or by the verification, that fails holds a higher floor back, and
    none is written back once the window has ended (Codex on #38). A suspension restored after a
    restart stops a switch that does not read off again; one belonging to a switch or limit the
    options replace mid-window does not carry over to the new ones (both Codex on #38). The switch-off does not depend on the
    optional house connection limit either: without it, the switch was suspended but left on,
    and the forced charge ran on to the target (Codex and CodeRabbit on #38). Only evidence of a
    forced charge suspends the switch - a reading above the limit, or a failed rewrite right after
    switching on; a write lost to a Modbus timeout no longer costs an inverter that needs the
    switch its night (CodeRabbit on #39). The reading has to be above anything written, not only
    the new limit: a failed lowering write leaves the earlier, higher limit in it (Codex on #39).
  - The min SOC was raised before the charge limit was written, so the Kostal charged at its
    own 22 kW for the seconds in between (the spike at 23:01). A floor above the battery
    level now goes on only after the planned limit, and not at all in a poll where that limit
    could not be written; the next poll tries again (Codex on #38). A plan that writes nothing on
    purpose, or a limit already reported as not held, does not hold the floor back. The min SOC
    verification between polls holds it back the same way (Codex on #38). A plan that has nothing
    new to write reads the limit first: one the inverter dropped or someone raised is written
    again before the floor rises (Codex on #38).
- **The charge limit is kept alive while the battery can draw from the grid.** The Kostal hands
  battery control back to its own management unless the Modbus values are written again within
  its timeout (30-60 s): 1000 W written and confirmed at 23:01:05, about 8 kW charging at 23:12,
  and nobody else wrote the register in between. KORE and evcc write it cyclically; the window
  now does too, every `CHARGE_LIMIT_KEEPALIVE_S` (20 s - a third of the shortest timeout is left
  for the write itself; 30 s let the limit lapse for a moment every cycle, Codex on #38), while it holds a limit it wrote and the
  battery is not provably idle. The keepalive captures, records and pauses nothing - the
  verification and its bounded rewrites still judge what the inverter holds - and it stops with
  the window: after the window end nothing reaches the inverter. Before, the limit was rewritten every 15 minutes
  only by accident, because every write counted as failed; with the readback fixed above it
  would have been written twice a night and lapsed for the rest of it. A limit someone else has
  lowered (the user, evcc) is left alone, as the verification does (CodeRabbit on #38). A
  keepalive that is not delivered while the inverter no longer reads the limit runs the
  verification at once, not up to 15 minutes later (Codex on #39); so does a lapse the reading
  still shows 75 s after the keepalive first saw it, although the writes were acknowledged
  (Codex on #38). Only a control whose value lapses is kept alive - KostalKore's; a setting that
  persists is not written every 20 s all night (Codex on #38).

### Changed
- **The evening rescue acts only when switched on, holding included** (Pascal's decision of
  21 October). That morning the min SOC sat at 35 % and went back up every time it was set by
  hand - most likely the rescue holding the battery for the 16:30 period: an integration for the
  night changing the inverter in the middle of the day. `switch.…_evening_rescue_charge` is now "Evening rescue (hold and
  charge)", off by default; switching it off ends a running rescue at once, and a rescue window
  persisted from before the update ends at the next poll.
- **The forecast error margin takes the safe side for the evening.** It still widens the room
  kept free for tomorrow's sun, but the evening the battery has to carry now counts on the
  forecast *less* the margin. On 20 October the evening was credited 12.0 kWh of sun for a
  10.9 kWh forecast, and the night bought too little for it. The afternoon outlook that drives
  the evening rescue counts the rest of today's sun the same way (Codex on #38).

### Lab
- **New lab campaign: forced charge.** The night through real HA, real KORE and the emulated
  Kostal with all three quirks - float readback, a forced charge behind `ManualCharge` and a
  limit that lapses unless written again - and the efficiency search on, as in the field: the
  switch goes on at most once and off in the same poll, the limit precedes the floor and is
  kept alive, the battery charges no faster than the planned limit allows, no repair issue,
  and nothing reaches the inverter after the window end. Without the keepalive the same night
  draws 4.4 instead of at most 3.0 kWh.

## [3.10.7] - 2026-10-20

### Fixed
- **On reaching the target, the charge limits are handed back only after grid charging is
  confirmed off.** Without a house connection limit, `_stop_grid_charging` restored the AC
  charge limit (and the absolute charge power) even when `switch.turn_off` failed or the
  switch never reported off. Since 3.10.6 a captured ceiling above the entity maximum is
  restored as that maximum instead of being refused, so a failed stop could have raised the
  protective 0 W to the full ceiling while grid charging went on. Now the limits and their
  captures stay until the switch reports off; the window-end reset applies the same rule.
  Raised by CodeRabbit on #35, which #36 superseded. An unconfirmed stop is retried from the
  regular poll: a switch that reports off by then is confirmed without another command and
  the limits go back; one that still reports on gets `turn_off` at most twice more in the
  window, never on every SOC update (Codex and CodeRabbit on #37). The retry runs before the
  SOC is looked at, so a SOC that is unknown or back below the target neither skips it nor
  sends further stops past the bound. While a stop is pending, every `turn_off` counts against
  that bound, whichever path asks for it - the communication outage guard, which refreshes
  every 15 seconds, sent one on each refresh before (22 in five minutes in the regression test).
  A raised target (bridge plan, override, snow nights, ad-hoc) drops the pending stop of the
  old one, so the next poll charges towards the new target instead of first switching grid
  charging off once more (Codex on #37).
- **A protective charge limit above what the control accepts is written as its maximum.**
  After the Kostal falls back to its own 22 kW, a connection limit of, say, 18820 W was
  written as is - above the 12540 W the KORE control accepts. Home Assistant refused it and
  grid charging stayed paused. The control's maximum is lower and protects at least as well.
  Found by the new morning-silence lab campaign. The clamp sits at the single place a setpoint
  reaches the inverter, in W, so a unitless control inferred as kW is covered too; the value
  written is what the planner, the connection limit, the guard, the activation and the
  efficiency limiter record as standing there - the planner plans no more than the control
  takes, so its "already written" comparison and the sensor hold the real value;
  and the efficiency finder does not test a power above the control's maximum (Codex on #37).
  A unitless control above 1000 still has no known scale and is not written beyond its maximum.
- The lab campaign observes a native charge ceiling above KORE's accepted maximum through
  the real KORE services and checks the bounded, confirmed restore (from #35).
- **New lab campaign: nothing reaches the inverter after the window end.** Three nights
  through real HA, real KORE and the emulated Kostal - charging 50 % to 60 %, draining 50 %
  to 20 % on a 10 % original floor, holding 50 % - each with the field's quirks (a native
  ceiling above the KORE maximum, a Kostal that drops written limits back to it, a Modbus
  silence at 03:15 and again at 06:00). Every REST and Modbus command the emulated inverter
  receives is recorded: at 05:00 the min SOC goes back once, and from then until 13:00 it
  receives nothing at all. A unit test runs the same morning with the field configuration,
  house connection limit included.

## [3.10.6] - 2026-10-20

### Fixed
- **A reset that could never succeed rewrote the inverter every 15 minutes, for hours.**
  Field log, 20 October: the night window captured the AC charge limit as the device
  reported it, 22063 W, through a KORE control that accepts at most 12540 W. Home
  Assistant refused every restore, the reset counted as failed, and the retry ladder
  retried every 15 minutes without end - persisted, so across restarts too. Each attempt
  wrote the min SOC to the inverter again first, although it already read its original
  value. The mechanism is old; this night was the first to capture such a value.
  - A value about to be restored is limited to the entity's `min`/`max`. For a power
    limit the maximum stands for "unlimited". The value already persisted in the field
    is restored as 12540 W on the first reset after the update.
  - Every setting is finished on its own, while the reset as a whole stays on record as pending
    until all of it is confirmed - a crash in between still leaves the grid switch owed. A confirmed min SOC restore is not written
    again by a later retry, and a setting that already shows its original value on a
    fresh reading is only confirmed, not rewritten.
  - The ladder is bounded: 1, 2 and 4 minutes, then twice 15 minutes apart. After that
    nothing is written automatically; a repair issue names the entities still to check.
    The next window, the `reset_inverter` action or a successful reset takes over. The
    "settings still on the inverter" check, which the backup listener runs on every
    state change, respects that as well.
  - A pending reset no longer requests a refresh and persists the state every 15 seconds,
    neither directly nor through the health monitor's `write_unconfirmed` fault.
  - Deferring the reset during backup mode writes nothing and spends no attempt, so a long
    power cut does not give the restore up. An attempt counts when it runs, and the count is
    persisted: a restart neither hands out a fresh ladder nor loses an attempt still waiting.
  - With a reset already pending, the "settings still on the inverter" check - which the
    backup listener runs on every state change - leaves it to the bounded ladder instead of
    starting another full reset each time.
  - A restored AC charge limit, and likewise the absolute charge power, is confirmed by a fresh
    reading before its capture is dropped. Restored to the entity maximum, any reading at or
    above it counts for both - the device may go on reporting its own larger maximum. Clamped
    up to the entity minimum, that minimum is what has to read back. A legacy discharge limit
    restored as the entity maximum accepts a larger native reading the same way.
  - An AC charge limit that a fresh reading already shows at its original value is confirmed,
    not written again - a Kostal drops the window's limit by itself, and a late feedback can
    show that an earlier attempt landed. The absolute charge power is confirmed the same way.
  - Giving up is visible: `reset_abandoned` on the target sensor and in the diagnostics, next
    to `pending_reset`. Removing the entry removes its repair issue.
- **Why the limit was written that night at all, and why every 15 minutes.** The night log
  shows it: at 03:10 the inverter answered Modbus with "server device failure" for a few
  seconds, and the grid meter, min SOC and battery SOC were briefly untrusted. The target had
  been reached at 23:01 (68 % on a 21 % floor) and grid charging was off - nothing could draw
  from the connection. Still the communication guard wrote 0 W on every refresh while a fault
  lasted (twelve writes in three minutes), the house connection limit wrote 0 W "after the
  target was reached", and because the Kostal reported its own 22 kW again after each write,
  the verification wrote 0 W anew every 15 minutes until the window ended. The value captured
  before the first write was the 22063 W the reset then could not restore. Both mechanisms
  date back to 3.10.2; this was the first night with such a hiccup.
  - No protective charge limit is written while the battery cannot draw from the grid: target
    reached, grid charging off, and the battery at least 5 points above both the planned floor
    and the min SOC the inverter holds. Both count only if their entities reported within the
    last five minutes, which also bridges the seconds the same hiccup blanks them; a value that
    stopped updating or was never seen, like anything else unknown, keeps the limit.
  - The communication guard writes its 0 W once per outage, not on every refresh.
  - A limit the inverter does not hold is rewritten at most twice per window - a reading that
    matches for a while does not refill that, and a restart inside the window keeps what was
    spent (the window is named by its own deadline, an ad-hoc `charge_to` included). Only a
    rewrite actually issued counts. Then no
    writer at all - planner, connection limit, guard or efficiency finder - writes the charge
    limit again in that window, and the
    integration stops, files the repair issue "the inverter does not hold the charge limit" and
    leaves grid charging off, whose activation needs the limit to read back. The next window
    starts over. `charge_limit_not_held` shows it on the target sensor and in the diagnostics.
- **Every window holds the battery through the min SOC only.** The evening rescue and
  `block_discharge` no longer turn a discharge block switch on or write a discharge
  limit of zero. The two entities are only used to give back a value an older version
  captured, once at the window start and otherwise at the window end - no longer on
  every verification.

## [3.10.5] - 2026-10-19

### Fixed
- Scheduled night charging now sets only the planned target min SOC. Existing energy
  above it may supply the house; no discharge-block switch, zero discharge limit or
  floor at the initial battery SOC is applied. The original min SOC is restored at
  the end. Explicit reservations and evening rescue retain their holding behavior.
- Confirm fresh switch/limit feedback before discarding captured discharge restores.
  Delayed, missing, stale or ignored feedback retains the original for retry, including
  at the window end; a newer capture is not cleared by an older restore.
- Release captured legacy night restrictions on resume without losing originals on
  failure or overriding independent discharge locks. Document the distinction in
  setup descriptions, diagnostics guidance and the backup-detection warning.

## [3.10.4] - 2026-10-19

### Added
- Include live minimum-SoC and grid-charge feedback, the captured original floor
  and pending-reset state in diagnostics. Unavailable feedback is null, not a
  misleading zero or off value. Configuration and measurement history are retained.

## [3.10.3] - 2026-10-19

### Fixed
- Await minimum-SoC and grid-charge service results before reporting success or
  enabling charging. A rejected charging floor pauses grid charging and preserves
  the original settings for reset. Related discharge floor/stop calls also await
  their service result.
- Respect the number's advertised step and bounds for night-charge floors.
  Round upwards only while charging is needed and downwards while holding;
  preserve semantic discharge-block decisions and morning-discharge targets.
  Keep the calculated charge target separate and restore the original unchanged.
- Expose efficiency waiting reasons and a redacted control snapshot with planned,
  commanded and observed power values. Log a changed waiting reason once.
- Serialize charge-limit writes and reset, and update the accepted command when
  an efficiency setpoint arrives. Verification cannot restore an older plan
  during a new write or after control ownership changes while it pauses charging.

- Serialize charging, discharge and raised-floor Min-SoC writes with reset.
  An in-flight floor command must finish before the original value is restored;
  an ended or unloading window cannot issue a queued floor command.

## [3.10.2] - 2026-10-18

### Fixed
- Keep an efficiency trial alive while its initial HA charge-limit feedback
  catches up within the existing settling interval. Reject unresolved feedback
  at the deadline and discard subsequent downward drift immediately. Excess
  power and house-connection protection remain immediate.
  Measurement start independently confirms matching setpoint feedback, and
  finalization rejects unconfirmed results even with a long verifier interval.
  Read unitless kW controls with the same scale as writes, including protective
  activation and restoration. Finalize valid trials before restoring their
  setpoint at window end.
- Wait for observed control feedback in every KORE laboratory setup without
  draining unrelated HA background work; package the helper for Container use.
- Give parallel evcc laboratories distinct EEBUS/OCPP ports while preserving
  their certificates and pairing data, avoiding configured device/proxy ports.
  Initialize the proxy campaign's physical
  grid-import fixture explicitly instead of relying on startup timing.

## [3.10.1] - 2026-10-18

### Fixed
- Wait for the min-SOC restore and confirm its feedback before forgetting the original floor. An evening reserve opened immediately after night charging can no longer capture the previous night target as its permanent restore value. Unconfirmed restores retain the original value and use the existing retry mechanism.
- Report an unconfirmed discharge release as a pending reset instead of claiming that no hold existed. The coupled laboratory check verifies the delayed feedback and the subsequent reset retry before checking physical discharge.
- Verify a running efficiency trial and its charge activation against the current test power instead of an older planner setpoint. Connection-budget checks still interrupt the trial and reduce charging when headroom is exhausted or the meter is unreadable.
- Close simulator Modbus clients before awaiting server shutdown, preventing connected or partial-request clients from blocking the laboratory's clean shutdown.
- Require fresh min-SOC restore feedback, refresh an unchanged cached original, and stop/serialize floor verification before unload restoration. Discard efficiency trials after downward setpoint drift and distinguish an unrelated pending reset from a released hold.
- Wait for observed KORE control entities in the coupled lab and explicitly require its deliberately delayed release to report a pending reset.

### Added
- Expose the ad-hoc window reason, release time, original min-SOC and pending reset on the target SOC sensor, making an automatic evening reserve distinguishable from a failed night-window reset.

## [3.10.0] - 2026-10-17

### Changed
- Replace the forced four-page setup with an overview, two short basic pages and separate optional feature pages, shared by setup, options and reconfigure.
- Explain every input, gross battery capacity, time zone and the difference between control entities and measured power. Include concrete KostalKore entity examples in German and English.
- Suggest unambiguous KostalKore bindings using entity registry identities, preserving renamed entity IDs and avoiding guesses across multiple inverters.

### Added
- Persist confirmed steps as private Home Assistant setup drafts for 30 days. Close, reopen and resume without creating an active partial entry; apply only after review.
- Direct navigation back to the overview, individual feature configuration and explicit disable actions. Efficiency and house-limit pages show their prerequisites as required fields.

### Fixed
- Preserve runtime state and settings changed while a reconfigure draft is open, including resumed drafts. Explicit feature enable/disable actions still take effect when runtime switches change concurrently.
- Reject malformed draft metadata before offering resume, keeping a damaged record from interrupting an otherwise valid setup.
- Make the coupled inverter lab campaign independent of the real night-window clock: ad-hoc charge tests run outside the scheduled window.

## [3.9.0] - 2026-10-17

### Changed
- Prefer the measured efficient charging power, bounded by remaining house connection capacity. Increase power only when the remaining charging window requires it; stop at target SOC.
- Efficiency measurements reject interrupted/stale power data, daytime solar contamination and setpoints the inverter does not follow. Transient failures defer a measurement without permanently excluding unmeasured powers. Changing measurement bindings invalidates cached losses.
- Load and price integration use real elapsed time across daylight saving transitions.

### Added
- Optional severe PV shortfall detection: compare a morning full-day forecast with fresh daily PV energy after sunset. With at least 5 kWh expected and at most 15% delivered, charge to the configured maximum SOC during the next regular night. Expose the observation and a Home Assistant repair warning; do not claim to identify snow as the cause.

## [3.8.1] - 2026-09-22

A review of 3.8.0. Nine findings; six held up and are fixed, one only partly, one is a known
approximation now documented instead of changed, one is a cleanup folded into the fixes. Every fix
fails its own test when reverted.

### Fixed

- **The options and reconfigure flows validated values they were about to discard.** A field the
  user cleared was still checked at its old value, because validation ran on the stored entry
  merged with the form and the cleared field was only removed on saving. Clearing the price entity
  while keeping the feed-in price passed the new rule on the entity being removed. Older than this
  release, too: clearing the night price passed "all three prices or none" on the old night price
  and saved two of the three. Validation now sees exactly what is saved.
- **`conflict_prices_source` reported whichever calculation ran last.** Four paths build the
  planner's input — the real plan, the curtailment outlook on every poll, the evening-reserve floor
  and the read-only `plan_target_soc` action — and all of them set it. The source is now returned
  rather than stored, and only the real plan records it. The read-only action no longer changes
  anything.
- **It also named a source when no conflict had been decided.** It now describes the prices behind
  the last conflict decision, and is empty when there was none.
- **During an ad-hoc window the price pair described two different windows.** The night price is
  always the configured window's, but the bridge then starts at the ad-hoc deadline. The fixed
  prices decide in that case — also when the ad-hoc deadline happens to equal the configured end,
  which the first version of this fix let through (found by Codex).
- **The help texts named one reason for falling back to the fixed prices; there are three.** Before
  the next day's prices are out, during an ad-hoc window, and always in the morning-discharge mode.

### Changed

- The window's mean price is computed once per plan and shared by the conflict branch and the
  evening-reserve gate, so the two can no longer disagree.

### Known approximation, documented rather than changed

- The day price is the mean over the whole bridge, while the energy left uncovered is the end of
  the bridge. Pricing that tail needs the size of the conflict, which only the planner knows.
  Written up in `plans/012`.

### Fixed — a review of the whole repository

The review above only looked at the last merge. A second one read the whole package. Ten
findings: eight held up and are fixed, one only where it is safe to fix, one did not hold up.
Every fix fails its own test when reverted.

- **The evening rescue neither held nor bought.** Stage one's hold is reached the moment it
  starts, so the min SOC that does the holding was not written until the periodic verification
  came round, up to an hour later. Stage two raised the target but left `target_reached` set, so
  every later poll skipped control and the grid switch never went on. The 3.7.1 fix for this
  stage only moved the target. The hold is now written at once where the min SOC is the lever (a
  block over the min SOC, or a hold with the block switched off).
- **The configured window inherited a running ad-hoc window.** The start trigger bypassed the
  check that lets the configured window win, so the night took over the ad-hoc target, its
  deadline and its grid-charge setting, and was ended at that deadline. The configured window now
  takes over.
- **Replacing an inverter entity in the options mid-window left the old one at the night's
  settings.** The window ran on with the new entities and restored those at its end; the old min
  SOC kept the night's floor and the old grid switch stayed on. Such a change now ends the window
  on the entities it wrote to, and it starts again on the new ones. The window check stands down
  while that happens: the refresh at the end of the teardown would otherwise start the window
  again on the old entities before the swap (found by Codex, where this fix met the next one).
- **Switching the integration back on inside the window did nothing until the next night.** It
  now picks the window up again, as switching skip next off already did.
- **A window starting in the hour the clocks skip in spring did not start at all.** Home
  Assistant moves such a trigger to the next day. The polling update now starts a window whose
  start trigger was missed, as it already ended one whose end trigger was.
- **An efficiency test whose setpoint did not reach the inverter was recorded anyway**, under a
  power it was never taken at. It is not started now.

### Changed

- **The evening outlook needs a forecast entity for today.** Without one it read the tomorrow
  entity, which in the afternoon is tomorrow, and the rescue acted on the wrong day's sun. It now
  stays empty instead, like the curtailment outlook.
- **`charge_to`, `block_discharge` and the evening rescue are refused in the morning-discharge
  mode.** The window machinery drives the battery down there: a charge counted as reached at
  once, wrote nothing and reported success.

### Did not hold up

- The evening shortfall credits the day's surplus at `1 / discharge efficiency` instead of the
  charge efficiency. That is right for a DC-coupled hybrid inverter, where the PV reaches the
  battery without the AC conversion the charge efficiency describes. The reasoning is now next to
  the formula.

## [3.8.0] - 2026-09-22

### Added

- **The price entity now decides the planner's conflict too.** When the bridge and the PV
  headroom cannot both be satisfied, the planner weighs the day price against the night price.
  After 3.6.0 those still came from the three fixed fields, even with a price entity that knew
  what tonight and tomorrow morning actually cost. Now the night price is the window's own mean
  and the day price the mean over the bridge — the stretch from the window end to the PV
  crossover that the house would otherwise buy at.
- **Taken as a pair or not at all.** The decision turns on the difference between the two, and a
  difference between an entity's night and a hand-entered day is partly a difference between two
  ways of writing a price down. When the entity cannot cover both stretches, both come from the
  fixed fields. `sensor.…_price_signal` shows which source the last plan used, in
  `conflict_prices_source`.

The feed-in price stays a fixed field, because no price source publishes one; without it nothing
changes. **With a price entity, the feed-in price on its own is now a complete setup** — the form
used to demand all three fixed prices, so the path this release adds could not be configured
without inventing a night and a day price first. A lone night or day price is still refused: the
planner only ever uses the fixed pair together, so one of them alone would never take effect. In the morning-discharge mode the bridge is empty every day — the sun is up before the
window ends — so that mode always uses the fixed fields, which is the right answer when there is
nothing to bridge.

### Not in this release, deliberately

- **`set_charge_power_limit`.** Planned for this release and not built, because checking it
  against the code showed both ways of building it fail. As an ad-hoc window it would also raise
  the min SOC floor and so block discharging — a side effect nobody asked for. As a cap inside a
  running window it writes nothing at all in the default `headroom` planner mode without a house
  connection limit, and an action that silently does nothing is the worst kind. The version that
  works needs an ad-hoc window that caps power without setting a floor, which is the same building
  block curtailment stage two needs — so the two get planned together.
- **`force_discharge_to`**, for the same reason in a larger form: direction is entry
  configuration, not a window property, and about a dozen code paths branch on it.

## [3.7.1] - 2026-09-20

A review of code that shipped unreviewed. PR #5 was looked at once, at 13:00:14, and the earliest
of the twelve commits that followed it into `main` is from 13:03:15 — so 1582 lines of product
code went out with nobody having read them. Seven defects; each fix fails its own test when
reverted on its own.

### Fixed

- **The evening rescue could never reach stage 2.** Extending a running ad-hoc window set the new
  target and recalculated, but the recalculation decides between three cases in order and the
  first is "restarted during an active window, keep the persisted target". A single poll of
  stage 1 captures the inverter's min SOC, which makes that branch match — so stage 2's higher
  target was discarded and the grid top-up the feature exists for never happened. The same
  defeated a second `charge_to`, and a `charge_to` after a `block_discharge`.
- **A restart during an ad-hoc window poisoned every window after it.** `is_active` is not
  persisted, so the deadline came back but the window did not; the window-end path then
  early-returned and never cleared it. A timestamp left behind in the past answers every later
  question about when the current window ends, and the expiry check fires on entering a
  configured window — so the next night charge was ended one poll after it started.
- **Entering the feed-in cap aborted the config flow.** The key landed among the entity ids to
  validate, where every entry reaches `hass.states.get`, and Home Assistant lowercases what it is
  given — so `9000.0` reached `float.lower()`. It was also listed twice.
- **The price gate was inert for any night window.** Today and tomorrow arrive as two separate
  attributes on Nordpool, EPEX Spot and ENTSO-e; the parser stopped at the first, so the series
  ended at midnight and every stretch crossing it was refused. Matching attributes are now merged,
  and only ones that agree on the value key and the unit.
- **And it priced the wrong night.** At 02:00 inside a 23:00–05:00 window the window began
  *yesterday*, but the bounds came from "when does the next one start" and pointed at tonight —
  usually unpublished, so refused, so the reserve was held whatever the prices said. The bounds
  now come from the window's end, which is the same window the planner is given.
- **`model_vs_measured_pct` divided kW by kWh.** It is now `model_vs_envelope_pct`, and the
  envelope is named for what it is: each hour's highest value in 14 days, summed — an upper bound
  no real day can beat. A model above 100 % of it is claiming an overflow the inverter has never
  come close to.
- **`evening_reserve_dropped` named a decision no price had made.** It was inferred from a
  zero reserve, and a period whose load profile is zero gives exactly that. It now asks the gate.

### Hardened

- The persisted ad-hoc deadline is compared timezone-aware on restore. Not reachable through the
  actions, which all add a duration to an aware now — but an unguarded comparison there raises
  inside the constructor, and the integration then does not load at all.

## [3.7.0] - 2026-09-20

### Added

- **A permanent feed-in cap is now visible, and what it costs is a number.** A 60 % or 70 % EEG
  limit at the grid connection point is not something the grid operator switches on: it is always
  in force and only *bites* around midday, when production exceeds it. So there is no window to
  learn or configure — the hours it bites in follow from the forecast, the sun times and the load
  profile, and on a dull day the answer is correctly "it never bites".
  `sensor.…_curtailment_outlook` reports what today's cap throws away because the battery was
  already full.
- **The PV power curve, as the exact derivative of the energy curve.** 3.4.0 added the clear-sky
  bell as an *energy* fraction; a cap is about *power*, so the same model had to be readable the
  other way round. A property test integrates one and compares it to the other on every run: if
  they ever drift apart, a display built on one would contradict a decision built on the other,
  and nothing else in the suite would notice.
- **A reality check, not just a model.** With a feed-in power sensor configured, the hourly maxima
  of the last 14 days are read from the recorder and shown beside the modelled overflow as
  `model_vs_measured_pct`. This is the number the whole release exists to produce.

### Fixed

- **The absolute charge power limit could overwrite the user's own setting, permanently.** Nothing
  to do with curtailment — it was already reachable through the night window. Reaching the charge
  target restores the limit *while the window is still open*; the service call is not blocking,
  and an inverter whose limit register falls back on its own can still be reading our value
  moments later. The next charge pass then captured that as "the user's setting", and the window
  end put our own number back as if it were theirs. The mid-window restore now keeps remembering
  the captured value, and a capture that reads back exactly what we last wrote refuses to take it.

### Notes

**Nothing is throttled from any of this.** Stage two of plan 014 — capping the morning charge so
the battery still has room at midday — is deliberately not in this release. The model and the
observation currently disagree: at 100 kWh across a summer day the modelled peak is about 9.8 kW,
so a 60 % cap on anything above ~16 kWp would never bite, and yet it demonstrably does. Until that
is settled, throttling would fire on an unknown share of days that did not need it, and such a day
costs twice — the battery is short in the evening, and the evening rescue buys it back from the
grid.

Both new settings are optional and the feature is off without them. It also stays off unless a
PV forecast entity for **today** is configured: the forecast selection otherwise falls back to
tomorrow's entity, which for a morning decision is quietly the wrong day.

## [3.6.0] - 2026-09-20

### Added

- **A price entity can be read, and the integration does not need to know which one it is.**
  Tibber, aWATTar, EPEX Spot, Nordpool, ENTSO-e and anything shaped like them all publish
  tomorrow's hourly prices under their own attribute name with their own keys. Rather than a
  table of those names — which could not be checked against the real integrations and would
  quietly match nothing where it was wrong — the series is recognised by its **shape**: a list of
  items carrying a timestamp and a number, in order, evenly spaced, with values that could be a
  price. `sensor.…_price_signal` reports what was matched, which unit was resolved and which
  surcharge was applied, so a wrong pick is visible rather than silent.
- **Surcharge fields**, and they are load-bearing. An exchange price is not a consumer price:
  Tibber publishes the full price, the others usually publish the market alone. 6 ct and 32 ct
  are both plausible numbers, and the evening reserve decision comes out the *other way round* on
  the wrong one. A second field covers the reduced §14a grid fee inside the cheap window.
- **Nothing is ever guessed.** No unit from the entity, the attribute name or the setting means
  the price entity is refused and the fixed prices decide — a guess there is a factor of a
  hundred, or a thousand for EUR/MWh. Cents the size of euros, an exchange price with no
  surcharge configured, a stale series, a gap in the middle: all refused, all falling back to
  exactly the behaviour of an installation with no price entity. A test asserts that contract
  once per way it can go wrong.

- **The evening reserve became a decision instead of an assumption.** It used to hold energy back
  whenever two times were configured, whatever the evening actually cost. A kilowatt-hour put
  aside in the window passes through the inverter twice, so holding it costs `window price ÷
  efficiency`; an evening clearly cheaper than that (by more than 2 ct/kWh, so marginal
  differences move nothing) is an evening to buy rather than to save for. One gate, and because
  the morning-discharge floor reads the same reserve, it frees that too. Unknown prices hold the
  reserve exactly as before.

Without a price entity configured, none of this changes anything: the reserve is held as it was
in 3.2.0.

## [3.5.0] - 2026-09-20

### Added

- **The evening rescue acts now, not just reports.** When the outlook says the battery will not
  carry the high-price period, the discharge is blocked automatically — the house runs from the
  sun, and from the grid at the day tariff when the sun is not enough, rather than from a battery
  needed in three hours at the peak tariff. With the new
  `switch.…_evening_rescue_charge` on, the rest is bought from the grid in the last two hours
  before the period, when the forecast hardly turns any more. At the period's start the block is
  released and the inverter goes back to what it was. The switch is off by default: watch the
  outlook sensor for a season before letting it spend money.
- **Three more actions, now that the ad-hoc window exists to carry them.** `charge_to` charges
  to a level from the grid for a while; `block_discharge` holds what is in the battery without
  buying; `allow_discharge` ends either early. All three run as ad-hoc windows, so the house
  connection limit, the capture of your inverter's settings and the restore afterwards apply
  exactly as they do at night. This completes stage 1 of the masterplan, whose remaining actions
  had been waiting for precisely this lifecycle.
- **The ad-hoc window.** Both stages run as a window like any other — same capture of the
  inverter's settings, same restore, same retry ladder, same backup interlock, same house
  connection limit, same verification — whose start comes from a call rather than from the clock.
  A configured window always wins over it. The deadline is persisted, because a restart in the
  middle of a rescue must still release the block when the expensive hours start.

### Fixed

- **Holding locked out the buying that should follow it.** Stage one opens a window, and an
  active window switched the outlook off entirely — so from the next poll on there was no
  shortfall to see and stage two could never fire. The rescue's own window is now the one
  exception to that rule. Caught by writing the test through the real update path; the ones
  that call the rescue directly with an outlook in hand would never have noticed.
- **The outlook projected across the night charge.** After the day's period had begun, the next
  one is tomorrow's, while the sun times and the forecast were still today's: 23 hours of house
  load against a sliver of sun, a projected level of zero and an invented shortfall every evening
  and all night. And between the two sits the night charge, whose whole job is to buy for that
  evening. The outlook is now only made while it can still be acted on. Found by Codex on the
  pull request.

## [3.4.0] - 2026-09-20

### Added

- **`sensor.…_evening_outlook` — will the battery still carry the expensive hours tonight?**
  The night plan buys for the evening in advance. This answers the question the day *after* a
  forecast that was too good — snow on the panels with nobody having set the snow nights — while
  there is still time to do something about it. The state is the shortfall in kWh, normally 0, so
  a notification can hang off it. Attributes carry the whole projection: what the period needs,
  what the battery is heading for, what the sun is still expected to deliver and what the house
  will draw before then.
- The sun's remaining share of the day is modelled as a clear-sky bell (`sin(pi*x)` across the
  solar day) rather than linearly. At four in the afternoon a linear model still promises half
  the day's yield; that is the one error that matters here, because it would let the battery walk
  into the evening short while the projection says it is fine.

The outlook is only made while it can still be acted on: not while a charge window runs (that
window plans for the evening itself) and not once the day's period has begun, because the next
one lies on the far side of a night charge the projection knows nothing about. Without that
bound it integrated 23 hours of house load against a sliver of today's sun and invented a
shortfall every evening — found by Codex on the pull request.

This release is the read-only half and is useful on its own: it tells you, in the afternoon,
that tonight will be short. It changes nothing about what the integration writes. The
interventions — blocking the discharge during the day, topping up from the grid before the period
starts, with the top-up behind its own switch — follow in 3.5.0, designed in
[`plans/013`](plans/013-abendrettung-und-adhoc-fenster.md).

## [3.3.1] - 2026-09-20

### Fixed

- **The planner bought too little, every night, in the same direction.** The house load profile
  and the forecast are measured on the house side of the inverter; energy coming *out* of the
  battery is not. The bridge energy and the evening reserve were converted one to one all the
  same, as if discharging were free. To deliver 4 kWh to the house on a winter evening the
  battery has to hold roughly 4.2. New setting **Discharge efficiency** (step 4, default 0.95)
  with the arithmetic behind it; targets rise by about a point on a typical bridge. Raised by
  Pascal, who named exactly this ("bei den Entladeverlusten könnte man zu knapp agieren")
  — the code confirmed it: `charge_efficiency` was carried into the planner and then never used
  by it at all.

### Changed

- The energies in the plan (`bridge_kwh`, `evening_shortfall_kwh`, and the matching sensor
  attributes) are now stated as what the **battery** has to hold rather than what the house will
  draw. `evening_reserve_kwh` stays the house draw, so the pair reads as "the evening will take
  1.5 kWh; the battery has to gain 1.58 tonight to deliver it".

## [3.3.0] - 2026-09-20

### Added

- **The efficiency search measures per state of charge.** Losses depend on how full the battery
  is, not only on the charge power, but every measurement was filed as if it did not. Each one now
  goes under the 20-point band it was taken in, and the charge power plan asks for the band the
  battery is actually in. A band only overrules the battery-wide optimum once it has been searched
  rather than sampled (three distinct powers), so an installation that measured before this keeps
  its result until the bands fill in. A measurement running across more than two bands is a blend
  and is kept battery-wide only.
- `sensor.…_efficiency_search` gained `loss_by_band_pct` — what was measured where, how many
  powers each band has seen, and which bands are in use — plus `band_width_pct`.

### Fixed

- **The measurement never recorded the state of charge it ran at.** The backlog entry for this
  work assumed it did. It does not: the state of charge is now captured when the measurement
  starts and when it finishes, which is what makes the bands possible at all.

## [3.2.0] - 2026-09-20

A tariff season now behaves like a season. The optional date range was absolute-only, and the
one shape a §14a season usually has — winter, crossing the new year — did not work at all.

### Fixed

- **A date range crossing the new year no longer disables the restriction.** `2026-11-01` to
  `2027-03-31` was logged as invalid and then *ignored entirely*, so the window ran all year —
  the opposite of what was configured. Such a range is now read the way a time window crossing
  midnight has always been read: inside when today is on or after the start **or** on or before
  the end.

### Added

- **A high-price period, and the reserve that comes with it.** Many §14a tariffs do not only
  have a cheap window but also a peak period — commonly 18:00–21:00, the hours a household draws
  most and the sun delivers nothing — where a kilowatt-hour costs *more* than the normal day
  tariff. Set **High-price period, start / end** in step 2 and the planner works out what the
  house will draw in those hours, from the same load profile the Bridge planner uses, and makes
  sure it is in the battery by then. It buys only what tomorrow's sun will not cover: the
  evening's load minus the day's surplus, never below zero. A dull winter day therefore raises
  the night target by the whole evening; a summer day changes nothing. Without a usable forecast
  the surplus is not counted — a surplus nobody can see is one nobody may plan on.
- **Morning discharge stops at the evening reserve.** The experimental mode empties the battery
  into the 05:00–08:00 peak; with a high-price period configured it now keeps back what that
  evening will need — minus what today's sun is forecast to deliver, so a summer day is
  untouched. Selling in the morning what has to be bought back at the evening's peak tariff is
  the one trade that mode must not make.
- **Allowance on the evening's consumption** (step 2, default 0 %): the load profile is an
  average of the last days, and an evening with the oven on lies above it.
- **`sensor.…_next_high_price_window`**: when the next peak period starts, how long it lasts,
  the reserve put aside for it and how much of that the current window is buying. The target SOC
  sensor gained `evening_reserve_kwh` and `evening_shortfall_kwh` alongside it.
- **Repeat the date range every year** (step 4, on by default). Only day and month of the two
  dates count, so the season comes back every year; a price sheet holds until further notice.
  Switched off, the years count and the range expires as before. A range crossing the new year
  is always read as a season, because absolutely it could not contain a single day.
- **A repair issue when an absolute range has expired.** Until now the integration simply stopped
  one morning and nothing said why. It names the end date and the three ways out.

### Changed

- **A missing forecast no longer cuts the planner's target back to 50 %.** The guard that stops
  the headroom formula charging to the maximum when it read no forecast was applied to the
  bridge plan as well. Headroom charges to the maximum *because* it read no forecast — that is
  what the guard is for — while the planner derives its target from the house load and has its
  own fallback. On a cold night with a long bridge, a forecast entity that happened to be
  unavailable therefore dropped a target that had just been worked out properly.
- **A missing forecast no longer undercuts the bridge.** The safe fallback (50 %) was used as
  the target outright, even when the house load after the window needed more than that — so the
  rest was bought by day at the day tariff. The fallback now decides how much to buy *on top of*
  what is needed, not instead of it: the target is the higher of the two. What the house will
  draw after the window does not depend on the forecast.
- Entries written before 3.2.0 that have a date set **keep the absolute meaning**: a range
  nobody re-entered must not come back next winter on its own. The migration records that
  choice, and the log line says where to change it. Entries without dates get the new default.

## [3.1.0] - 2026-09-20

The integration can be talked to. Until now the only way in from an automation was to toggle
its entities; it registered no actions at all.

### Added

- **`inverter_charge_night.plan_target_soc`** — a response action. It runs the planner on the
  current inputs and answers with the target, the reason, both bounds and the energies they came
  from, **without writing anything to the inverter**. An automation can now decide whether
  tonight is worth charging at all.
- **`inverter_charge_night.reset_inverter`** — hands the inverter back: minimum SOC, charge
  limits and switches return to the values captured before the window. Inside a running window
  it ends that window and stays off the inverter until the window's end time, because a bare
  reset would not survive the second it was written in — the min SOC watchdog puts the window's
  floor straight back. The next window runs as usual, and switching the integration off and on
  again takes control back immediately. Backup mode refuses the call.
- Both actions are registered from `async_setup`, so they exist even while no entry is loaded,
  and both report a bad or unloaded entry, a failed plan and a refused reset as translated
  errors an automation can catch. `action-setup` and `action-exceptions` in `quality_scale.yaml`
  moved from `exempt` to `done`.
- Diagnostics gained `hands_off_until`, which answers "why is it not charging tonight" after a
  `reset_inverter` call.

### Fixed

- The end-to-end smoke test against a real Home Assistant now also calls both actions. It caught
  two things a unit test would not have: the exception strings were written as plain text rather
  than as `{"message": ...}` objects, so Home Assistant would have shown the raw translation key
  to the user, and a reset inside a window was undone within milliseconds by the integration's
  own watchdog.

## [3.0.2] - 2026-09-20

Follow-ups from a review of 3.0.1. One of them is a safety fix, and one setting changes.

### Added

- `sensor.…_planned_charge_power` gained an `applied` attribute. The plan is computed in every
  mode, but it is only written to the inverter in bridge mode or behind a house connection
  limit, and only with an AC charge limit entity configured. The attribute says which of the
  two it is, so a plan that reaches nothing is not read as a command.

### Changed

- **The two inverter entities lost their `kostal_` prefix.** `kostal_min_soc_entity` and
  `kostal_grid_charge_switch` are now `min_soc_entity` and `grid_charge_switch`; the labels, help
  texts and log messages say "inverter" instead of "Kostal". Nothing in this integration was ever
  Kostal-specific. **Existing entries are migrated on startup** and keep working untouched —
  verified against a real Home Assistant. Anything of your own that reads the config keys (a
  template, a script) has to follow.
- **Morning discharge is declared experimental** and its purpose is stated properly. It is not
  "make room for the sun": on a summer day whose forecast covers the house anyway, it empties the
  battery into the 05:00–08:00 household peak, for the spread on a dynamic tariff and to take
  that load off the grid at its tightest hour. New page:
  [docs/morning-discharge.md](docs/morning-discharge.md).
- **Morning discharge now requires the force discharge switch.** It is the only thing that
  actually discharges the battery; without it the mode raised the min SOC floor, turned grid
  charging off and then waited for a discharge that could never start. The field said
  "optional" while the grid charge switch, which that mode only ever turns off, was demanded.
  Existing entries keep working until the settings are saved again, which is where the
  requirement is now enforced.
- **`best_charge_power` and `efficiency_search` are disabled by default.** Both report on the
  efficiency search, which is off unless it is switched on, and the second carries the whole
  measurement series in its attributes. Existing installations are unaffected — the entities
  are already registered there; new ones enable them from the device page if they run a search.

### Fixed

- **Morning discharge could start against an unknown floor.** If reading and capturing the
  inverter's min SOC failed, the error was logged and the forced discharge was switched on
  anyway — with no idea where the battery's floor was, which is how a discharge runs past the
  user minimum. The failed *write* of the floor already blocked the discharge for exactly that
  reason; the failed *read* now does too.
- **hassfest** rejected the manifest a second time once the recorder dependency was declared:
  its keys have to be `domain`, `name`, then alphabetical. A test now checks the order.
- **mypy and pyright were pinned to Python 3.13** in their config files. Both parse Home
  Assistant's own sources, and 2026.9 uses an unparenthesised `except` expression — 3.14-only
  syntax — so mypy stopped on `homeassistant/core.py` before reaching this package. CI passes
  the matrix version to both now.
- `validate_date_optional` and `_normalize_date_value` spell the empty check out instead of
  using `value in (None, "")`, which only mypy 2.x narrows. On the older mypy that
  `requirements-dev.txt` still allows, both reported `str | None` reaching
  `date.fromisoformat`.

### Internal

- The brand icons are rebuilt to the image specification in the home-assistant/brands README:
  square, trimmed to the subject, 256 and 512 pixels. The duplicate `logo.png` files are gone,
  because that README says to add only the icon when the same image serves as both. No pull
  request against that repository: it marks `custom_integrations/` a legacy folder and states
  that since Home Assistant 2026.3.0 custom components carry their brand icons themselves.
- All 54 quality-scale rules are now done (39) or exempt (15), with nothing open.
- Coverage 95 % → 96 % (ratchet raised), with the new tests on the paths where a failure costs
  something: a reset that cannot report its own failure, a house connection limit that assumes
  a write landed, every service call in the discharge path, and a verification that could leave
  its own lock held.

## [3.0.1] - 2026-09-19

A maintenance release: no new settings, no changed behaviour on the inverter.

### Changed

- The coordinator moved from `__init__.py` into `coordinator.py`. `__init__.py` is now the
  setup, update and unload shim it is supposed to be. The moved code is unchanged line for
  line; only the import paths differ, which matters for anyone importing from this package
  (templates and custom code should use `custom_components.inverter_charge_night.coordinator`).
- "Required entity … is not yet available" is now a translated message rather than English
  text, so it reads the same as the repair issue shown next to it.
- As a consequence of the move, the control loop logs under
  `custom_components.inverter_charge_night.coordinator`. A `logger:` setting for
  `custom_components.inverter_charge_night` still covers it; a filter matching the logger name
  exactly does not.

### Fixed

- **CI never ran the tests.** `actions/setup-python` was told to cache pip but this repository
  has no `requirements.txt` or `pyproject.toml`, so the job failed at the cache step before
  installing anything. It now caches against `requirements-dev.txt`.
- **hassfest**: the integration reads the recorder (for the house load profile) without
  declaring it. `recorder` is now listed in `after_dependencies`, where an optional
  integration belongs.

### Internal

- Brand assets (`brand/icon.png`, `brand/logo.png` and their @2x variants) so HACS does not
  have to fall back to the Home Assistant brands repository.
- All 54 rules of Home Assistant's integration quality scale are met or documented as not
  applicable; `quality_scale.yaml` carries the reason for each one.
- 627 tests, 95 % coverage over the whole package (100 % on the config flow), enforced in CI.

## [3.0.0] - 2026-09-19

The release that makes this integration inverter-agnostic, safe around a house connection,
and honest about what it measures. **Read "Changed" before updating**: two defaults change
behaviour on an existing installation.

### Added

- **House connection limit** - with a grid import sensor and the main fuse size (or a maximum
  continuous power) configured, the battery charge power is held so that the total grid import
  stays inside a continuous-load budget. Meant for the cheap-tariff window, where wallboxes,
  heat pump and battery run for hours at once and the meter terminals are the weak point. New
  sensor `grid_charge_headroom` shows what is left for the battery. The limit applies in both
  planner modes, never engages outside a window, and every failure path charges *less*.
- **Discharge block with a fallback that always works** - the battery no longer discharges into
  the house during the window. The integration uses the inverter's block switch if there is one,
  otherwise a discharge power limit, otherwise it raises the min SOC to the charge level the
  window started at and restores it at the window end. The last way needs no vendor feature at
  all. New `discharge_block_switch` and `discharge_block_mode` settings, new `inverter_floor_soc`
  and `discharge_block` attributes on `calculated_soc`.
- **Snow override** - `number.inverter_charge_night_snow_nights` charges the next N nights to the
  maximum SOC, for when snow on the modules makes the PV forecast wrong.
- **Efficiency search sensor** (`sensor.…_efficiency_search`) - what the search is doing, the
  whole series of measured losses, the search range, and why the last measurement was discarded.
- **Optional energy meters for the efficiency search** (`charge_energy_sent_entity`,
  `charge_energy_received_entity`) - two kWh meters measure the charging loss exactly.
- **Planner v2** (bridge mode): the target SOC bridges from the window end until PV covers the
  house load, and leaves headroom for the next day's forecast.
- Config wizard with explanations and a reconfigure flow, repair issues on a broken setup, state
  that survives a restart, and a CI matrix testing the minimum and the current Home Assistant
  plus an end-to-end test against a real HA core.

- **German translation** (`translations/de.json`) — the wizard, every field description, the
  entity names and the error messages, checked against `strings.json` by a test so it cannot
  fall behind.

### Fixed — electrical safety review

A review pass over the whole change set, asking only where the integration could draw more
current than the connection carries or leave a setting on the inverter. Twelve findings, all
fixed; regression tests in `tests/test_electrical_safety.py`.

- **A restart past the window end left grid charging on and the raised min SOC stranded** —
  Home Assistant updating overnight meant the battery was bought full from the grid in
  daylight, every day, until somebody noticed. Settings still captured outside a window are now
  restored at the next window check.
- **A `nan` sensor reading disabled stop conditions** — it parses as a float and then makes
  every comparison false, so "target reached" could never happen and grid charging never
  stopped. A `nan` could also be captured as the inverter's original min SOC and written back
  at the window end. Non-finite values are now treated like "unavailable" everywhere.
- **A failed protective write was believed to have happened**, which suppressed every retry for
  the rest of the window.
- **Writing watts to a charge limit entity without a unit**: a kW entity receives 5000 instead
  of 5 and clamps to its maximum, turning a protective limit into full power. The entity's own
  maximum now decides the scale, and an impossible value is not written at all.
- **The house connection limit stopped reacting** between polls when the planner had produced
  no setpoint (unreadable battery SOC, almost no window left).
- 400 V was only corrected as a line-to-line voltage on three phases; on one phase it inflated
  the budget by 74 %. Any voltage outside 100–300 V now falls back to the documented default.
- Our own charge power can no longer be credited as more than the whole measured grid import.
- The limit no longer writes to the inverter while backup/island mode owns it.
- A target from a window that is long over is no longer reused for tonight.
- A window ended by the polling safety net now counts as a completed night (snow nights).
- The AC charge limit is read back on every verification run: an inverter integration can accept
  a write and drop it, and a protective limit that is believed but not in force is the failure
  this feature must not have.
- Feeding into the grid is no longer read as a negative house load, which would have widened the
  house connection budget.

### Changed

- **The efficiency search now measures what it claims to measure.** It waits out the ramp to a
  new setpoint, integrates the charge power between sensor readings instead of once per poll,
  and can use two kWh meters instead of the power sensors. A measurement is only recorded when
  the inverter really charged at the power under test, long enough, with enough energy, and
  with a loss a charger can physically have — a loss at or below zero used to be clamped to
  zero, which made a pair of sensors on the same side of the charger win the search for good.
  It also takes several measurements per window instead of one per night, so the search
  usually finishes inside a single window.
- **Entity names.** The operation mode select and the skip switch had no translated name, so
  Home Assistant showed them — next to the main switch — as three entries all called "Inverter
  Charge Night". They are now Automation, Efficiency search, Skip the next window, Target SOC
  override, Window active and Target SOC.
- The efficiency finder is subordinate to the house connection limit: it does not start a test
  the connection cannot carry, and a running test is abandoned when the house load rises.
- The min SOC written to the inverter and the charge target are now two separate values. With
  the min SOC discharge block in use the inverter shows the higher floor during the window; it
  is restored at the window end.
- Minimum supported Home Assistant version raised to 2025.2.0 (`runtime_data`, reconfigure flow).

## [2.0.0] - 2026-02-28

### Added

- **Morning Discharge mode** — new operation mode that discharges the battery before sunrise, feeding energy to the grid at high-price morning hours and making room for solar production during the day.
- **Operation Mode selector** (`select.inverter_charge_night_operation_mode`) — switch between `Night Charge` and `Morning Discharge` at runtime. Switching modes while active safely resets the inverter first.
- **Skip Next switch** (`switch.inverter_charge_night_skip_next`) — 24-hour override that skips the next window cycle. Auto-expires after 24 hours. Useful when e.g. charging an EV and you want to keep full battery.
- **PV Forecast Today entity** (`pv_forecast_today_entity`) — optional config field for today's PV forecast (e.g. `sensor.solcast_forecast_today`). Used automatically when the window runs after midnight.
- **Force Discharge switch** (`force_discharge_switch`) — optional config field for a switch entity that forces battery discharge to grid (e.g. via Kostal Modbus). Turned on during active discharge, turned off when target SOC is reached or window ends.
- **Time-based forecast selection** — the integration automatically picks the correct forecast entity based on time of day:
  - Before noon (00:00–11:59): today's forecast (solar production happens today)
  - After noon (12:00–23:59): tomorrow's forecast (planning for next solar day)
  - Falls back to whichever entity is configured if only one is set.
- **`_stop_force_discharge()` method** — safely turns off the force discharge switch when target SOC is reached.
- **`_control_discharge()` method** — new inverter control flow for discharge mode: sets min SOC as floor, ensures grid charge is off, activates force discharge switch.
- `operation_mode` and `skip_next` exposed as sensor attributes and in diagnostics.
- 41 new tests covering all new functionality (154 total, 100% coverage).

### Changed

- **`_async_update_data`** now dispatches to `_control_kostal` (charge) or `_control_discharge` (discharge) based on operation mode.
- **`_is_target_reached`** helper handles both directions: `current >= target` for charge, `current <= target` for discharge.
- **Battery SOC listener** is now mode-aware for target-reached detection.
- **`_reset_settings`** also turns off the force discharge switch during cleanup.
- **`_on_window_start` / `_on_window_end`** include mode-aware logging.
- **`_check_current_window`** checks `skip_next` flag before evaluating window state.
- Config flow and options flow now include `operation_mode`, `pv_forecast_today_entity`, and `force_discharge_switch` fields.
- `strings.json` updated with labels and descriptions for all new entities and config fields.
- Platform list now includes `Platform.SELECT`.

### Fixed

- All mypy and pyright strict-mode errors resolved.

## [1.0.3] - 2025-01-01

### Changed

- Audit hardening for production readiness.
- Improved type annotations for platinum compliance.

## [1.0.2] - 2025-01-01

### Changed

- Hardened nightly trigger reliability.

## [1.0.0] - 2025-01-01

### Added

- Initial release.
- SOC calculation based on PV forecast with configurable error margin.
- Kostal inverter control (min SOC and grid charge switch).
- Time-based activation with configurable window (supports overnight ranges).
- Automatic reset at end time with original value restoration.
- Manual SOC override via number entity.
- Auto Efficient Charge Finder with golden-section search.
- Backup/island mode detection.
- Optional active date range restriction.
- Periodic verification of inverter min SOC.
- Battery SOC listener for immediate target-reached detection.
- Restart recovery (preserves target SOC across HA restarts).
- Comprehensive error handling and safety mechanisms.
- Rate limiting to prevent excessive service calls / EEPROM wear.
- Support for multiple Solcast forecast data formats.
- Diagnostics support.
- UI-based configuration via config flow.
