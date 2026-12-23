"""3.14.9: a review of 3.14.8 - what a window outside the schedule may change."""
from __future__ import annotations

from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
from zoneinfo import ZoneInfo

import pytest

from custom_components.inverter_charge_night import async_remove_entry
from custom_components.inverter_charge_night.communication import CommunicationState
from custom_components.inverter_charge_night.const import (
    CONF_ABSOLUTE_MAX_CHARGE_POWER_ENTITY,
    CONF_ABSOLUTE_MAX_CHARGE_POWER_W,
    CONF_BACKUP_MODE_ENTITY,
    CONF_BACKUP_MODE_STATES,
    CONF_CHARGE_POWER_ENTITY,
    CONF_PLANNER_MODE,
    CONF_RUNTIME_STATE,
    MODE_MORNING_DISCHARGE,
    PLANNER_MODE_BRIDGE,
)
from custom_components.inverter_charge_night.number import MinSOCOverrideNumber
from tests.test_adhoc_window import (
    AFTERNOON, BATTERY, CALL_LATER, COORDINATOR, GRID, MIN_SOC, ZONE_START,
    _make_coordinator, _open,
)

BERLIN = ZoneInfo("Europe/Berlin")
NIGHT = datetime(2026, 6, 1, 23, 30)
LIMIT = "number.charge_limit"


def _at(now: datetime):
    return patch(f"{COORDINATOR}.dt_util.now", return_value=now)


@pytest.fixture(autouse=True)
def _no_timers():
    with patch(CALL_LATER, return_value=MagicMock()):
        yield


def _device(hass: MagicMock) -> None:
    """An inverter that takes every write and reports it."""

    async def call(domain, service, data, **kwargs):
        state = hass.states.get(data.get("entity_id"))
        if state is None:
            return
        if "value" in data:
            state.state = str(data["value"])
        elif service in ("turn_on", "turn_off"):
            state.state = service.removeprefix("turn_")
        state.last_reported = state.last_updated = datetime.now(BERLIN)

    hass.services.async_call = AsyncMock(side_effect=call)


def _values(hass: MagicMock, entity_id: str) -> list[float]:
    return [
        call.args[2]["value"]
        for call in hass.services.async_call.await_args_list
        if call.args[1] == "set_value" and call.args[2]["entity_id"] == entity_id
    ]


def _switched_on(hass: MagicMock) -> bool:
    return any(call.args[1] == "turn_on" for call in hass.services.async_call.await_args_list)


# An ad-hoc window keeps the target it was given --------------------------------


@pytest.mark.asyncio
async def test_a_snow_night_does_not_turn_a_hold_into_a_full_charge(mock_hass):
    coordinator = _make_coordinator(mock_hass)
    coordinator.snow_nights = 2
    _device(mock_hass)

    await _open(coordinator, target=40.0)

    assert coordinator.current_target_soc() == 40.0
    assert _values(mock_hass, MIN_SOC) == [40.0]
    with _at(NIGHT):  # the night itself still charges full
        await coordinator._check_current_window()
    assert coordinator.current_target_soc() == 100.0


@pytest.mark.asyncio
async def test_the_night_plan_does_not_raise_a_hold(mock_hass):
    coordinator = _make_coordinator(mock_hass, {CONF_PLANNER_MODE: PLANNER_MODE_BRIDGE})
    _device(mock_hass)
    coordinator._house_load_profile = AsyncMock(return_value=[0.6] * 24)
    coordinator._plan_target = AsyncMock(return_value=SimpleNamespace(target_soc=90.0, reason="bridge"))
    await _open(coordinator, target=40.0)

    with _at(AFTERNOON + timedelta(minutes=15)):
        await coordinator._async_update_data()

    assert coordinator.current_target_soc() == 40.0
    assert max(_values(mock_hass, MIN_SOC)) == 40.0
    assert not _switched_on(mock_hass)


@pytest.mark.asyncio
async def test_an_override_for_the_night_waits_out_an_ad_hoc_window(mock_hass):
    coordinator = _make_coordinator(mock_hass)
    _device(mock_hass)
    with _at(AFTERNOON):
        number = MinSOCOverrideNumber(coordinator, coordinator.entry)
        number.async_write_ha_state = MagicMock()
        await number.async_set_native_value(80.0)

    await _open(coordinator, target=40.0)
    assert coordinator.current_target_soc() == 40.0
    # Moved by hand during the window, it is that window's
    with _at(AFTERNOON):
        await number.async_set_native_value(35.0)
    assert coordinator.current_target_soc() == 35.0

    with _at(ZONE_START):
        await coordinator._check_current_window()
    assert coordinator._adhoc_until is None
    assert coordinator.override_soc == 80.0

    with _at(NIGHT):
        await coordinator._check_current_window()
        assert coordinator.current_target_soc() == 80.0
        # ... and is used up with the night
        await coordinator._on_window_end(NIGHT)
    assert coordinator.override_soc is None


@pytest.mark.asyncio
async def test_a_late_reset_retry_does_not_swallow_the_override(mock_hass):
    coordinator = _make_coordinator(mock_hass)
    coordinator.override_soc = 80.0
    await _open(coordinator, target=40.0)
    coordinator._reset_ac_charge_limit = AsyncMock(return_value=False)
    _device(mock_hass)
    with _at(ZONE_START):
        await coordinator._on_window_end(ZONE_START)
        assert coordinator._pending_reset is True
        coordinator._reset_ac_charge_limit = AsyncMock(return_value=True)
        assert await coordinator._reset_settings() is True
    assert coordinator.override_soc == 80.0


@pytest.mark.asyncio
async def test_the_waiting_override_survives_a_restart(mock_hass):
    coordinator = _make_coordinator(mock_hass)
    coordinator.override_soc = 80.0
    await _open(coordinator, target=40.0)
    options = dict(coordinator.entry.options)
    assert options[CONF_RUNTIME_STATE]["override_deferred_soc"] == 80.0

    with _at(AFTERNOON + timedelta(minutes=5)):
        inside = _make_coordinator(mock_hass, options=options)
    assert (inside.override_soc, inside._override_deferred_soc) == (None, 80.0)
    with _at(ZONE_START + timedelta(hours=1)):
        after = _make_coordinator(mock_hass, options=options)
    assert after.override_soc == 80.0


@pytest.mark.asyncio
async def test_a_refused_window_gives_the_override_back(mock_hass):
    coordinator = _make_coordinator(mock_hass)
    coordinator.override_soc = 80.0
    coordinator.skip_next = True

    assert await _open(coordinator, target=40.0) is False

    assert coordinator.override_soc == 80.0
    stored = coordinator.entry.options[CONF_RUNTIME_STATE]
    assert stored["override_soc"] == 80.0 and stored["adhoc_until"] is None


@pytest.mark.asyncio
async def test_an_inactive_leftover_deadline_gives_the_override_back(mock_hass):
    coordinator = _make_coordinator(mock_hass)
    coordinator.override_soc = 80.0
    await _open(coordinator, target=40.0)
    coordinator.is_active = False
    with _at(AFTERNOON):
        await coordinator._on_window_end(AFTERNOON)
    assert coordinator._adhoc_until is None
    assert coordinator.override_soc == 80.0


# A window that was called off stays off ----------------------------------------


@pytest.mark.asyncio
async def test_switching_off_forgets_the_ad_hoc_window(mock_hass):
    coordinator = _make_coordinator(mock_hass)
    _device(mock_hass)
    await _open(coordinator, target=60.0, grid=True)
    with _at(AFTERNOON + timedelta(minutes=5)):
        await coordinator.async_disable()
        assert coordinator._adhoc_until is None
        coordinator.is_enabled = True
        mock_hass.services.async_call.reset_mock()
        await coordinator._check_current_window()

    assert coordinator.is_active is False
    assert not _switched_on(mock_hass)


@pytest.mark.asyncio
@pytest.mark.parametrize("active", [True, False])
async def test_a_mode_change_forgets_the_ad_hoc_window(mock_hass, active):
    coordinator = _make_coordinator(mock_hass)
    _device(mock_hass)
    await _open(coordinator, target=60.0, grid=True)
    coordinator.is_active = active  # False: restored after a restart, not resumed yet
    with _at(AFTERNOON + timedelta(minutes=5)):
        await coordinator.async_apply_operation_mode(MODE_MORNING_DISCHARGE)
        await coordinator._check_current_window()

    assert coordinator._adhoc_until is None
    assert coordinator.is_active is False
    assert coordinator.entry.options[CONF_RUNTIME_STATE]["adhoc_until"] is None


# reset_inverter, then a new request by hand ------------------------------------


@pytest.mark.asyncio
async def test_a_request_by_hand_runs_after_reset_inverter(mock_hass):
    """It was ended by the next window check, minutes after it was asked for."""
    coordinator = _make_coordinator(mock_hass)
    _device(mock_hass)
    with _at(NIGHT):
        await coordinator._check_current_window()
        assert coordinator.is_active is True
        await coordinator.async_reset_inverter()
        assert await coordinator.async_charge_to(60.0, timedelta(hours=1)) is True
        await coordinator._check_current_window()
        assert coordinator.is_active is True
        assert coordinator._adhoc_reason is not None

    with _at(NIGHT + timedelta(hours=1, minutes=1)):
        await coordinator._check_current_window()
        # Over; the night stays handed back until its end
        assert coordinator.is_active is False
        assert coordinator._hands_off_until is not None

    with _at(datetime(2026, 6, 2, 23, 30)):
        await coordinator._check_current_window()
    assert coordinator.is_active is True


@pytest.mark.asyncio
async def test_the_rescue_stays_away_after_reset_inverter(mock_hass):
    coordinator = _make_coordinator(mock_hass)
    _device(mock_hass)
    await _open(coordinator)
    coordinator._hands_off_until = ZONE_START
    with _at(AFTERNOON):
        await coordinator._check_current_window()
    assert coordinator.is_active is False


# Which value belongs to the user ------------------------------------------------


def _with_limit(hass, reading, **attributes):
    coordinator = _make_coordinator(hass, {CONF_CHARGE_POWER_ENTITY: LIMIT})
    hass.states.async_set(LIMIT, reading, {
        "unit_of_measurement": "W", "min": 0.0, "max": 12540.0, **attributes,
    })
    _device(hass)
    return coordinator


@pytest.mark.asyncio
@pytest.mark.parametrize("reading,commanded,expires,original", [
    ("51", 9000.0, True, 9000.0),       # at rest: the command is what was set
    ("4200", 9000.0, True, 9000.0),     # lowered by the BMS
    ("22063", 9000.0, True, 22063.0),   # the command has lapsed
    ("0", 0.0, True, 0.0),              # a stop somebody ordered
    ("51", None, True, 12540.0),        # at rest without a command: no limit
    ("51", None, False, 51.0),          # another inverter's persistent setting
    ("4200", None, True, 4200.0),
])
async def test_the_captured_limit_is_the_one_that_was_set(
    mock_hass, reading, commanded, expires, original,
):
    attributes = {} if commanded is None else {"last_commanded_value": commanded}
    coordinator = _with_limit(mock_hass, reading, **attributes)
    coordinator._charge_limit_expires = MagicMock(return_value=expires)

    assert await coordinator._set_ac_charge_limit_w(3000) is True

    assert coordinator._original_ac_charge_power == original


@pytest.mark.asyncio
@pytest.mark.parametrize("outcome,commanded,restored", [
    ("limited", 9000.0, True),
    ("limited", 5000.0, False),    # another command came after the restore
    ("limited", None, False),
    ("confirmed", 9000.0, False),
])
async def test_a_restore_the_bms_undercuts_is_a_restore(mock_hass, outcome, commanded, restored):
    coordinator = _with_limit(mock_hass, "3000")
    coordinator._original_ac_charge_power = 9000.0

    async def kore(domain, service, data, **kwargs):
        if service == "set_value":
            mock_hass.states.async_set(LIMIT, "4200", {
                "unit_of_measurement": "W", "min": 0.0, "max": 12540.0,
                "last_commanded_value": commanded, "last_command_outcome": outcome,
            })

    mock_hass.services.async_call = AsyncMock(side_effect=kore)
    assert await coordinator._reset_ac_charge_limit() is restored
    assert (coordinator._original_ac_charge_power is None) is restored


@pytest.mark.asyncio
@pytest.mark.parametrize("attributes,written", [
    ({"max": 25}, 11.0),          # no unit, but the maximum can only be kilowatts
    ({"max": 25000}, 11000.0),
    ({"max": 25, "unit_of_measurement": "kW"}, 11.0),
    ({}, 11000.0),
])
async def test_the_absolute_limit_uses_the_scale_of_the_entity(mock_hass, attributes, written):
    coordinator = _make_coordinator(mock_hass, {
        CONF_ABSOLUTE_MAX_CHARGE_POWER_ENTITY: LIMIT, CONF_ABSOLUTE_MAX_CHARGE_POWER_W: 11000,
    })
    mock_hass.states.async_set(LIMIT, "20", attributes)
    _device(mock_hass)
    await coordinator._apply_absolute_charge_power_limit()
    assert _values(mock_hass, LIMIT) == [written]


# The sunrise of the day the next window ends ------------------------------------


@pytest.mark.parametrize("now,rising,window_end,sunrise", [
    # 06:00, the window over, the sun not up yet: the next one ends tomorrow
    ((23, 6), (23, 8), (24, 5), (24, 8)),
    ((23, 14), (24, 8), (24, 5), (24, 8)),   # as before
    ((24, 2), (24, 8), (24, 5), (24, 8)),    # inside the window
    ((23, 9), (24, 8), (23, 10), (23, 8)),   # a window ending after sunrise
])
def test_the_sunrise_belongs_to_the_window_end(mock_hass, now, rising, window_end, sunrise):
    coordinator = _make_coordinator(mock_hass)

    def moment(day_hour):
        return datetime(2026, 12, *day_hour, tzinfo=BERLIN)

    mock_hass.states.async_set("sun.sun", "below_horizon", {
        "next_rising": moment(rising).isoformat(),
        "next_setting": moment((now[0], 16)).isoformat(),
    })
    assert coordinator._sun_times(moment(now), moment(window_end))[0] == moment(sunrise)


# Notices ------------------------------------------------------------------------

GRACE = timedelta(seconds=60)
T0 = datetime(2026, 12, 23, 3, 10, 7, tzinfo=BERLIN)


def test_the_nightly_hiccup_is_counted_and_not_announced():
    state = CommunicationState()
    assert state.observe(["grid_meter"], T0, True, grace=GRACE) is False
    assert state.observe(["battery_soc"], T0 + timedelta(seconds=12), True, grace=GRACE) is False
    assert state.observe([], T0 + timedelta(seconds=21), grace=GRACE) is False
    assert state.incidents == 1
    assert [item["faults"] for item in state.history] == [["grid_meter"], ["battery_soc"], []]


def test_an_outage_that_lasts_is_announced_once_and_so_is_its_end():
    state = CommunicationState()
    assert state.observe(["grid_switch"], T0, False, grace=GRACE) is False
    assert state.observe(["grid_switch"], T0 + timedelta(seconds=45), False, grace=GRACE) is False
    assert state.observe(["grid_switch"], T0 + timedelta(seconds=60), False, grace=GRACE) is True
    assert state.observe(["grid_switch"], T0 + timedelta(seconds=75), False, grace=GRACE) is False
    # A change of what is missing updates the notice that is there
    assert state.observe(["modbus"], T0 + timedelta(seconds=90), False, grace=GRACE) is True
    assert state.observe([], T0 + timedelta(seconds=105), grace=GRACE) is True
    # The next one is measured on its own
    assert state.observe(["modbus"], T0 + timedelta(hours=1), False, grace=GRACE) is False


@pytest.mark.parametrize("notified,told", [(True, True), (False, False), (None, True)])
def test_a_restart_remembers_whether_the_outage_was_announced(notified, told):
    state = CommunicationState()
    state.observe(["modbus"], T0, False)
    saved = state.snapshot()
    if notified is None:
        del saved["notified"]  # written before 3.14.9, which announced at once
    else:
        saved["notified"] = notified
    restored = CommunicationState(saved)
    assert restored.observe([], T0 + timedelta(seconds=20), grace=GRACE) is told


@pytest.mark.asyncio
async def test_a_short_outage_is_kept_without_a_notice(mock_hass):
    coordinator = _make_coordinator(mock_hass)
    coordinator.enable_communication_monitoring()
    with patch("homeassistant.components.persistent_notification.async_create") as notify:
        with _at(T0):
            mock_hass.states.async_set(BATTERY, "unavailable")
            assert coordinator._update_communication_health() == ["battery_soc"]
        with _at(T0 + timedelta(seconds=15)):
            mock_hass.states.async_set(BATTERY, "40", {"unit_of_measurement": "%"})
            coordinator._communication_faults = MagicMock(return_value=[])
            assert coordinator._update_communication_health() == []
        notify.assert_not_called()
        stored = coordinator.entry.options[CONF_RUNTIME_STATE]["communication"]
        assert stored["incidents"] == 1 and stored["faults"] == []
        # An unconfirmed write does not pass by itself: said at once
        coordinator._reset_abandoned = True
        with _at(T0 + timedelta(minutes=5)):
            coordinator._update_communication_health()
        notify.assert_called_once()


# Nothing is left behind ----------------------------------------------------------


@pytest.mark.asyncio
async def test_a_removed_entry_takes_every_notice_with_it(mock_hass):
    entry = MagicMock(entry_id="entry_1")
    store = MagicMock(async_remove=AsyncMock())
    package = "custom_components.inverter_charge_night"
    with patch(f"{package}.ir.async_delete_issue") as issues, patch(
        f"{package}.persistent_notification.async_dismiss"
    ) as dismissed, patch(f"{package}.Store", return_value=store):
        await async_remove_entry(mock_hass, entry)

    assert {call.args[2] for call in issues.call_args_list} == {
        f"{name}_entry_1" for name in (
            "reset_incomplete", "charge_limit_not_held", "battery_not_charging",
            "efficiency_sensors", "discharge_block_without_backup", "pv_yield_shortfall",
            "active_range_expired",
        )
    }
    assert {call.args[1] for call in dismissed.call_args_list} == {
        "inverter_charge_night_entry_1_communication", "icn_pv_yield_entry_1",
    }


# The island contact blinks ------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("comes_back", [True, False])
async def test_a_blank_island_contact_ends_the_window_only_when_it_lasts(mock_hass, comes_back):
    contact = "sensor.inverter_state"
    mock_hass.states.async_set(contact, "FeedIn")
    coordinator = _make_coordinator(mock_hass, {
        CONF_BACKUP_MODE_ENTITY: contact, CONF_BACKUP_MODE_STATES: "ESB",
    })
    _device(mock_hass)
    with _at(NIGHT), patch(f"{COORDINATOR}.async_track_state_change_event") as track, patch(
        CALL_LATER
    ) as later:
        coordinator._setup_backup_mode_listener()
        changed = track.call_args.args[2]
        await coordinator._check_current_window()
        assert coordinator.is_active is True

        mock_hass.states.async_set(contact, "unavailable")
        await changed(MagicMock())
        assert coordinator.is_active is True
        assert coordinator._is_backup_active() is True  # nothing is written meanwhile
        coordinator.async_request_refresh.assert_awaited()
        delay, still_unreadable = later.call_args.args[1:]
        assert delay == timedelta(seconds=60)

        if comes_back:
            mock_hass.states.async_set(contact, "FeedIn")
            await changed(MagicMock())
            later.return_value.assert_called_once()  # the timer is cancelled
        else:
            await still_unreadable(NIGHT)
        assert coordinator.is_active is comes_back

        # Backup itself ends it at once
        coordinator.is_active = True
        mock_hass.states.async_set(contact, "ESB")
        await changed(MagicMock())
        assert coordinator.is_active is False
