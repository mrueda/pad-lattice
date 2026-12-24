import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import mido

from pad_lattice.devices.apc_mini_mk2 import ApcMiniMk2Surface
from pad_lattice.devices.base import (
    ActionPressed, SessionIndicator, SessionSelected, ShowColor, ShowFrame, SurfaceView,
)
from pad_lattice.devices.factory import open_resolved_surface, resolve_device
from pad_lattice.devices.profiles import ProfileCatalog, ProfileError, parse_profile
from pad_lattice.devices.test_run import ProfileTestRun
from pad_lattice.events import AgentState, ControlAction
from test_midi_grid import FakePort


PROFILE = "akai/apc/mini-mk2"
CONTROL = "APC mini mk2:APC mini mk2 Control 20:0"
NOTES = "APC mini mk2:APC mini mk2 Notes 20:1"


def press(note, *, channel=0, velocity=127):
    return mido.Message("note_on", note=note, channel=channel, velocity=velocity)


def approval_view():
    return SurfaceView(
        AgentState.WAITING_FOR_APPROVAL, control_revision=39, overflow_count=1,
        sessions=(
            SessionIndicator(0, AgentState.RUNNING, accent="cyan"),
            SessionIndicator(1, AgentState.WAITING_FOR_APPROVAL, selected=True, accent="magenta"),
        ),
        available_actions=frozenset({ControlAction.APPROVE, ControlAction.REJECT}),
    )


class ApcMiniMk2ProfileTest(TestCase):
    def setUp(self):
        self.catalog = ProfileCatalog.load(include_user=False)

    def test_explicit_mk2_control_port_only(self):
        self.assertEqual(self.catalog.get(PROFILE).status, "experimental")
        for port in (CONTROL, "APC mini mk2 Control", "APC mini mk2 MIDI 1 36:0",
                     "APC mini mk2", "AKAI APCminiMKII", "APC mini mk2 (Port 1)",
                     "APC mini mk2 (Control)", "APC mini mk2 0"):
            with self.subTest(port=port):
                names = ["APC mini", "APC Key 25 mk2", "APC mini mk2 MIDI 2 36:1",
                         "APC mini mk3", NOTES, "MIDIIN2 (APC mini mk2)",
                         "APC mini mk2 (Port 2)", "APC mini mk2 Control 36:1", port]
                self.assertEqual(self.catalog.detect(names, names, include_experimental=False), ())
                device = resolve_device(profile_id=PROFILE, input_names=names, output_names=names,
                                        catalog=self.catalog)
                self.assertEqual((device.input_name, device.output_name), (port, port))
        with self.assertRaisesRegex(ProfileError, "experimental"):
            resolve_device(input_names=[CONTROL], output_names=[CONTROL], catalog=self.catalog)
        with self.assertRaisesRegex(ProfileError, "multiple"):
            resolve_device(profile_id=PROFILE, input_names=[CONTROL, CONTROL.replace("20", "21")],
                           output_names=[CONTROL], catalog=self.catalog)

    def test_explicit_override_cannot_open_notes_port(self):
        for pair in ((NOTES, CONTROL), (CONTROL, NOTES)):
            device = resolve_device(profile_id=PROFILE, input_name=pair[0], output_name=pair[1],
                                    catalog=self.catalog)
            with patch("mido.open_output") as open_port, self.assertRaisesRegex(ProfileError, "Control"):
                open_resolved_surface(device, startup_greeting=None, scroll_delay=0)
            open_port.assert_not_called()

    def test_driver_rejects_misconfigured_leds(self):
        path = Path(self.catalog.get(PROFILE).source)
        for key, value in (("channel", 7), ("kind", "cc")):
            data = json.loads(path.read_text())
            data["grid"][key] = value
            with self.assertRaises(ProfileError):
                parse_profile(data)
        data = json.loads(path.read_text())
        data["surface"]["actions"]["approve"]["number"] = 63
        with self.assertRaisesRegex(ProfileError, "duplicate MIDI address"):
            parse_profile(data)
        data = json.loads(path.read_text())
        data["driver"] = "midi.palette-grid"
        with self.assertRaisesRegex(ProfileError, "7x8"):
            parse_profile(data)


class ApcMiniMk2Test(TestCase):
    def setUp(self):
        self.output, self.input = FakePort(), FakePort()
        device = resolve_device(profile_id=PROFILE, input_name=CONTROL, output_name=CONTROL,
                                catalog=ProfileCatalog.load(include_user=False))
        with patch("mido.open_output", return_value=self.output), patch("mido.open_input", return_value=self.input):
            self.pad = open_resolved_surface(device, startup_greeting=None, scroll_delay=0)
        self.assertIsInstance(self.pad, ApcMiniMk2Surface)
        self.addCleanup(self.pad.close)

    def lights(self):
        notes = [m for m in self.output.messages if m.type == "note_on"]
        for m in notes:
            self.assertEqual(m.channel, 6 if m.note < 64 else 0)
            if m.note >= 64:
                self.assertIn(m.velocity, (0, 1))
        return {m.note: m.velocity for m in notes}

    def test_initialization_and_clear(self):
        with patch("pad_lattice.devices.apc_mini_mk2.__version__", "0.2.2"):
            self.pad.initialize()
        self.assertEqual(self.output.messages[0].bytes(),
                         [240, 71, 127, 79, 96, 0, 4, 0, 0, 2, 2, 247])
        notes = set(range(64)) | set(range(100, 108)) | set(range(112, 120))
        self.assertEqual(self.lights(), dict.fromkeys(notes, 0))
        self.pad.render(approval_view())
        self.pad.close()
        self.assertEqual(self.lights(), dict.fromkeys(notes, 0))
        self.assertTrue(self.input.closed and self.output.closed)

    def test_status_identity_selection_and_actions_are_separate(self):
        self.pad.render(approval_view())
        lights = self.lights()
        self.assertEqual([lights[i] for i in range(56, 64)], [21, 5, 96, 0, 0, 0, 92, 38])
        self.assertEqual([lights[i] for i in (54, 55, 112, 113)], [126, 53, 0, 1])
        self.assertEqual({i for i in range(56) if lights[i] == 96}, {50, 42, 34, 26, 18, 2})
        self.output.messages.clear()
        self.pad.render(approval_view())
        self.assertEqual(self.output.messages, [])

    def test_distinct_compact_glyphs_and_activity(self):
        shapes = set()
        for state in AgentState:
            self.pad.render(SurfaceView(state))
            lit = frozenset(n for n, value in self.lights().items() if value)
            self.assertTrue(lit)
            self.assertTrue(all(n < 56 and n % 8 < 5 for n in lit))
            shapes.add(lit)
        self.assertEqual(len(shapes), len(AgentState))
        self.pad.render(SurfaceView(AgentState.RUNNING, frame=2, activity_motion=True))
        self.assertEqual({n for n, v in self.lights().items() if v == 36}, {20, 28})

    def test_ignore_unlit_or_unrelated_input_and_scope_actions_to_the_visible_revision(self):
        self.pad.render(approval_view())
        self.input.pending.extend([
            press(56, velocity=0), mido.Message("note_off", note=56), press(56, channel=9),
            press(56, channel=6), press(58), press(59), press(60), press(63), press(100), press(119),
            mido.Message("control_change", control=56, value=127), press(122), press(56), press(112),
        ])
        self.assertEqual(self.pad.poll_events(), [])
        self.input.pending.extend([press(56), press(122, velocity=0), press(112), press(56)])
        self.assertEqual(self.pad.poll_events(), [SessionSelected(0, 39)])
        self.pad.render(approval_view())
        self.input.pending.extend([press(56), press(56)])
        self.assertEqual(self.pad.poll_events(), [ActionPressed(ControlAction.APPROVE, 39)])

    def test_presses_before_controls_are_visible_cannot_approve_a_live_request(self):
        off = ShowColor("off", (0, 0, 0))
        frame = ShowFrame(((off,) * 8,) * 8, (off,) * 8, (off,) * 8)
        self.pad.initialize()
        for mode in ("startup", "show"):
            with self.subTest(mode=mode):
                if mode == "show":
                    self.pad.render_show_frame(frame)
                self.input.pending.extend([press(56), press(112)])
                self.pad.render(approval_view())
                self.assertEqual(self.pad.poll_events(), [])
                self.input.pending.append(press(56))
                self.assertEqual(self.pad.poll_events(), [ActionPressed(ControlAction.APPROVE, 39)])

    def test_hardware_test_routes_all_four_actions_and_eight_scenes(self):
        run = ProfileTestRun(self.pad, self.pad.profile)
        run.start()
        while run.step.group == "visual":
            run.answer(run.step.id, True)
        for note in (56, 57, 60, 59, *range(112, 120)):
            self.assertNotEqual(self.lights()[note], 0)
            self.input.pending.append(press(note))
            run.tick()
        self.assertEqual(run.status, "completed")
        self.assertTrue(all(all(group.values()) for group in run.checks.values()))

    def test_show_uses_8_bit_rgb_and_steady_rails_without_issuing_actions(self):
        self.pad.render(approval_view())
        self.output.messages.clear()
        lit = ShowColor("accent:cyan:selected", (255, 128, 1))
        off = ShowColor("off", (0, 0, 0))
        frame = ShowFrame(tuple((lit,) * 8 for _ in range(8)), (lit, off) * 4, (off, lit) * 4)
        self.pad.render_show_frame(frame)
        self.input.pending.extend([press(56), press(113)])
        self.assertEqual(self.pad.poll_events(), [])
        messages = [m for m in self.output.messages if m.type == "sysex"]
        self.assertEqual(len(messages), 5)
        pads = []
        for message in messages:
            self.assertLessEqual(len(message.bytes()), 128)
            self.assertEqual(message.data[:4], (71, 127, 79, 36))
            self.assertEqual(128 * message.data[4] + message.data[5], len(message.data) - 6)
            for i in range(6, len(message.data), 8):
                pad = message.data[i]
                pads.append(pad)
                self.assertEqual(message.data[i:i+8], (pad, pad, 1, 127, 1, 0, 0, 1))
        self.assertEqual(sorted(pads), list(range(64)))
        lights = self.lights()
        self.assertEqual([lights[n] for n in (100, 101, 112, 113)], [1, 0, 0, 1])
        self.output.messages.clear()
        self.pad.render_show_frame(frame)
        self.assertEqual(self.output.messages, [])
        self.pad.render(SurfaceView(None))
        lights.update(self.lights())
        self.assertEqual(len(lights), 80)
        self.assertEqual({n for n, v in lights.items() if v}, {25, 26, 27})
