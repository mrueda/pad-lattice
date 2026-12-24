"""Akai APC mini MK2: RGB pads, single-color buttons and range-based Show SysEx."""

from __future__ import annotations

import json
import re
from functools import cache
from importlib import resources

from pad_lattice import __version__
from pad_lattice.devices.base import (
    ActionPressed, SessionSelected, ShowFrame, SurfaceEvent, SurfaceView,
)
from pad_lattice.devices.midi_grid import MidiGridSurface
from pad_lattice.devices.profiles import MidiAddress, MidiCommand
from pad_lattice.events import AgentState
from pad_lattice.visual_protocol import VisualFrame


@cache
def _glyphs() -> dict[str, list[str]]:
    source = resources.files("pad_lattice.devices").joinpath("compact_glyphs.json")
    return json.loads(source.read_text(encoding="utf-8"))


class ApcMiniMk2Surface(MidiGridSurface):
    """Port 0, Session View. See Akai Communications Protocol v1.0, pp. 2-16."""

    _shift = False
    _view: SurfaceView | None = None

    def _sysex(self, command: int, payload: list[int]) -> None:
        # Mido supplies F0/F7. Both byte count and RGB components use MSB/LSB.
        data = (0x47, 0x7F, 0x4F, command, *divmod(len(payload), 128), *payload)
        self._send_command(MidiCommand("sysex", data=data))

    def initialize(self) -> None:
        version = [min(127, int(n)) for n in re.findall(r"\d+", __version__)[:3]]
        self._sysex(0x60, [0, *version])
        super().initialize()

    def clear(self, *, force: bool = False) -> None:
        self._view = None
        super().clear(force=force)

    def render(self, view: SurfaceView) -> None:
        if self._view is None:
            # Discard presses queued during the startup greeting or Show.
            self.poll_events()
        super().render(view)
        self._view = view

    def _render_state_and_selectors(self, view: SurfaceView, frame: VisualFrame) -> None:
        state = view.selected_state or AgentState.IDLE
        token = f"state:{state.value}:primary" if view.selected_state else "idle"
        color = self.profile.color(token)
        off = self.profile.color("off")
        moving = state == AgentState.RUNNING and view.activity_motion
        region = self.profile.state_region
        for y, row in enumerate(_glyphs()[state.value]):
            for x, pixel in enumerate(row):
                active = moving and x == 2 * (view.frame % 3)
                ink = self.profile.color("activity") if active else color
                self._set_grid_pad(region.x + x, region.y + y, ink if pixel == "#" else off)

        for slot, address in enumerate(self.profile.selectors):
            accent = frame.selectors[slot]
            self._set_grid_pad(5, slot, off)  # Clear the spacer after Show.
            self._set_grid_pad(7, slot, self._resolve_color(accent))
            self._set_address(address, int(accent.endswith(":selected")))

    def poll_events(self) -> list[SurfaceEvent]:
        # Channel 6 controls LED brightness, but pad presses arrive on channel 0.
        events: list[SurfaceEvent] = []
        view = self._view
        for msg in self.input_port.iter_pending():
            if msg.type not in ("note_on", "note_off") or msg.channel != 0:
                continue
            pressed = msg.type == "note_on" and msg.velocity > 0
            if msg.note == 122:
                self._shift = pressed
                continue
            if not pressed or self._shift or view is None:
                continue
            slot = self._selectors_by_address.get(MidiAddress("note", msg.note))
            if slot is not None and any(session.slot == slot for session in view.sessions):
                events.append(SessionSelected(slot, view.control_revision))
                continue
            action = self._actions_by_address.get(MidiAddress("note", msg.note, self.profile.grid_channel))
            # Never act on a newly selected session before its controls have lit.
            if not events and action in view.available_actions:
                events.append(ActionPressed(action, view.control_revision))
        return events

    def _send_show_frame(self, frame: ShowFrame) -> None:
        self._view = None
        if not self._showing:
            self._address_values.clear()
        # The two single-color rails accept only off/steady here (2 would blink).
        for rail, colors in ((self.profile.show_top, frame.top), (self.profile.show_right, frame.right)):
            for address, color in zip(rail, colors):
                self._set_address(address, int(any(color.rgb)))

        # Each range holds a start/end pad and three 14-bit components. Keep
        # each complete MIDI packet at or below 128 bytes (15 ranges).
        payload: list[int] = []
        for y, row in enumerate(frame.grid):
            for x, color in enumerate(row):
                note = self.profile.grid[y][x]
                if self._show_rgb_values.get(note) == color.rgb:
                    continue
                self._show_rgb_values[note] = color.rgb
                payload.extend((note, note))
                for component in color.rgb:
                    payload.extend(divmod(component, 128))
                if len(payload) == 15 * 8:
                    self._sysex(0x24, payload)
                    payload.clear()
        if payload:
            self._sysex(0x24, payload)
