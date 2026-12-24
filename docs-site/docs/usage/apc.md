# Akai APC mini MK2

import {ApcDiagram} from '@site/src/components/SurfaceVisuals';

**Select a session on the right. Act on it with the top row of RGB pads.**
The two rightmost grid columns show each session's state and identity color.

[Try the APC layout in your browser](pathname:///play/?surface=apc) without
hardware. Choose **Sandbox**, select **Scene 2**, then press the green pad at
the top left to approve Reviewer's simulated request.

:::warning Experimental
Available in **0.2.2 or newer**. The MK2 profile has automated tests but still
needs a physical hardware test. The original APC mini and APC Key are not supported.
:::

## Connect

1. Connect the MK2 over USB. Close Ableton Live and other MIDI apps for the first test.
2. Use **Session View** on MIDI channel **1** (the default), not Drum or Note mode.
3. In Desktop, open **Settings > Devices > MIDI controllers** and select
   **Akai APC mini MK2**. Experimental profiles are not auto-selected.
4. Choose the **Control** input and output (the first pair, called Port 0 in
   Akai's manual), **not Notes**. With chats disconnected, run the
   [hardware test](../technical-details/device-testing.md) before using live approvals.
5. Select **Connect**. To see the same layout on screen, select **APC mini**
   above the pad. That switch alone does not connect hardware.

## Read the Pad

<ApcDiagram />

Read the request in Codex before pressing a lit action. The third pad is an
indicator, not a button: amber means there are more sessions than visible slots.
Use Desktop or Codex for numbered questions.

**Demo** uses this layout. **Show** uses all 64 pads for animation and the
buttons below and to the right as single-color lights. The nine faders and
Shift have no Pad-Lattice actions.

## Try It from the CLI

Disconnect Desktop's MIDI connection first. This example uses simulated sessions:

```bash
pad-lattice demo --profile akai/apc/mini-mk2
```

See Akai's [user guide](https://cdn.inmusicbrands.com/akai/apc-mini-mkii/APC%20mini%20mk2%20-%20User%20Guide%20-%20v1.7.pdf)
and [MIDI protocol](https://cdn.inmusicbrands.com/akai/attachments/APC%20mini%20mk2%20-%20Communication%20Protocol%20-%20v1.0.pdf)
for hardware details.
