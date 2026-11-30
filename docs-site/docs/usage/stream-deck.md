# Elgato Stream Deck

import {StreamDeckDiagram, StreamDeckModelDiagram} from '@site/src/components/SurfaceVisuals';

**Two ways to use these layouts:** choose **Stream Deck**, **XL**, or **Neo**
above the desktop pad, or install the plugin for a physical Elgato controller.
The on-screen layouts need no hardware or plugin.

:::info Hardware testing

The **15-key Stream Deck** has been tested with Elgato on macOS and Pad-Lattice
controlling multiple Codex sessions in an Ubuntu Parallels VM. **XL and Neo remain experimental**
and need physical testing. The plugin is installed from GitHub, not the Elgato
Marketplace. Use Pad-Lattice **0.2.0 or newer**.

:::

**One Session key represents one Codex conversation (an agent).** Its name and
color strip identify the session; the glyph shows its current state, even when
it is not selected. Press the key to select it. The white border marks which
session the separate **Approve**, **Reject**, and **Stop** keys will control.

[Try the layout in your browser](pathname:///play/?surface=stream-deck) with
simulated sessions. This browser preview is not hardware validation.

<StreamDeckDiagram />

![Stream Deck-style desktop layout: Review is selected and its name appears on the Approve and Reject keys](/img/desktop-stream-deck.png)

*Desktop screenshot with simulated chats, not a photograph of tested hardware.*

In this example, **top keys select sessions; bottom keys act on the selected
session**. Review's magenta strip identifies it; the amber exclamation means it
needs approval. Select **Review**, read its request in Codex, then press
**Approve** or **Reject** with **Review** shown beneath the action name.

The included **Pad-Lattice - 15 keys** profile uses this arrangement: eight
session keys, then Approve, Reject, and Stop on the bottom row. It is editable
and does not replace or automatically switch away from your current profile.

### Stream Deck XL

The XL profile has all eight sessions on the first row and the three actions
below. Empty keys can be used for other plugins.

<StreamDeckModelDiagram model="xl" />

[Try the XL layout](pathname:///play/?surface=stream-deck-xl).

### Stream Deck Neo

Neo uses two pages: sessions 1–5 on the first and 6–8 on the second. Approve,
Reject, and Stop stay on both pages and always name the selected session. Use
Neo's page controls to change pages.

<StreamDeckModelDiagram model="neo" />

[Try the Neo layout](pathname:///play/?surface=stream-deck-neo).
The desktop and playground Neo views mark an off-page attention count beside
the page arrow. This indicator is not part of the physical Neo profile.

![Neo desktop layout with Review selected and one chat needing attention on the next page](/img/desktop-stream-deck-neo.png)

*The page arrow's count points to a waiting chat; changing pages does not approve anything.*

## Connect

**Run Pad-Lattice on the computer where Codex runs.** Elgato's app runs on the
computer with the Stream Deck plugged in. These can be different computers.

The release's **SHA256SUMS** also covers the plugin; see
[optional download verification](./install.md#optional-verify-your-download).

1. Download `pad-lattice-0.2.1.streamDeckPlugin` from the
   [v0.2.1 release assets](https://github.com/mrueda/pad-lattice/releases/tag/v0.2.1). Open it on the
   computer running **Elgato Stream Deck 7.1+** to install it.
2. Open Pad-Lattice and connect your Codex conversations.
3. In Elgato's profile menu, choose the **Pad-Lattice** profile for your model, or add a
   **Pad-Lattice > Session** key to your own layout.
4. In **Pad-Lattice**, open **Settings > Devices > Stream Deck > Pair device**.
   Keep the window showing the address and PIN open.
5. Switch to the **Elgato Stream Deck app**. With your mouse, **single-click an
   assigned Pad-Lattice key in the on-screen grid**. Do not press a key on the
   physical controller for this step.
6. The selected key's settings appear **below the grid**, in the lower part of
   the Elgato window. Find **Address**, **One-use PIN**, and the **Pair** button.
7. Copy the address and PIN from Pad-Lattice into those fields, then click
   **Pair**. **Pair once for the whole plugin**, not once per key.

:::tip Both apps on the same Mac?
Use the localhost address displayed by Pad-Lattice. Leave network access off;
you do not need IP addresses, VM settings, or port forwarding.
:::

The starter layout assigns session numbers already. For a custom layout, set a
different **Session slot** on each Session key and add the three action keys.

The plugin requires **macOS 13 or later** or **Windows 10 or later**, with
**Elgato Stream Deck 7.1 or later**. The plugin does not target Linux, but the
Pad-Lattice bridge can run on a supported Linux or macOS computer. On the same computer,
use the displayed localhost address; no network sharing is needed. If the bridge
is in a VM, use the steps below.

### Stream Deck on Mac, Codex in Ubuntu VM

Keep **Elgato on the Mac** and **Pad-Lattice alongside Codex in Ubuntu**.
Do not pair with a second Pad-Lattice instance on the Mac: it cannot discover
the VM's conversations.

1. In Ubuntu Terminal, run `hostname -I` and note the VM's address, such as
   `10.211.55.4`.
2. In Ubuntu's Pad-Lattice, open **Settings > Devices > Stream Deck** and expand
   **Other computer or VM**. For a direct Mac-to-VM connection, leave
   **VM shared network unchecked**. This checkbox configures a forwarded address;
   it does not change Parallels' network mode.
3. Set **Computer IPv4 address** to the VM address and **Pairing port** to `8001`.
   Click **Enable network access** (or **Apply network settings**).
4. On the Mac, open **System Settings > Privacy & Security > Local Network**
   and allow **Stream Deck**. If you change this permission, fully quit and reopen
   Elgato's app. Terminal or browser access does not grant permission to Elgato.
5. Test `http://10.211.55.4:8001` in the Mac's browser, using your actual VM address.
   Once it opens, click **Pair device** in Ubuntu's Pad-Lattice for a fresh PIN.
6. In Elgato, click an assigned on-screen key. In its settings **below the grid**,
   enter that VM address and PIN, then click **Pair**.
7. In Ubuntu's Pad-Lattice main view, expand **Codex conversations**, refresh if
   needed, and click **Connect** beside a conversation. Its session key should
   now show its name and state.

No port forwarding is needed when the Mac can reach the VM directly. For phones
or computers that cannot reach the VM, follow the
[Parallels port-forwarding setup](./connect-browsers.md#running-inside-parallels-desktop).
Use a trusted private network only; never expose the pairing port to the internet.

### If Pairing Fails

- **Cannot reach Pad-Lattice:** check Stream Deck's macOS **Local Network**
  permission, the address, and whether Pad-Lattice is still running in the VM.
- **PIN rejected:** create a fresh code in the same Pad-Lattice instance you are
  connecting to. Codes work once and expire after five minutes.
- **Paired but no sessions:** connect a conversation in Pad-Lattice's main view.
- **Testing from Mac Terminal:** use a GET request, not `curl -I` (HEAD is not supported):

  ```bash
  curl --noproxy '*' -sS -D - --max-time 5 http://10.211.55.4:8001/ -o /dev/null
  ```

  Replace the address with your VM's. `HTTP/1.1 200 OK` confirms HTTP access from
  Terminal, not Elgato's permission or successful pairing.

Developers can [build the installer from source](https://github.com/mrueda/pad-lattice/tree/main/integrations/stream-deck).
Development builds also include it in the **Build desktop installers** artifacts.

## What to Expect

- **Dim action:** unavailable for the selected session. It does nothing.
- **Selection changed before a press arrived:** the action is rejected. Check
  the updated selection and press again; approvals are never retried automatically.
- **Connection lost:** keys lose their live state and controls are disabled.
- **Plugin or Pad-Lattice restarted:** generate a new PIN and pair again.
- **Pairing fails:** check the address and generate a fresh code. The plugin
  shows an error instead of repeatedly retrying the same PIN.
- **Revoke access:** removes the selected device in Desktop's paired-device list.
- **Revoke paired devices:** removes all paired devices from the pairing window.

Read the actual request in Codex before approving. Physical keys do not display
prompts or replace the conversation. **Demo and Show work in the desktop and
public browser layouts, not in the physical plugin.** Dials and touch strips
are not supported. Desktop can also show supported numbered Codex questions;
the hardware plugin currently offers Approve, Reject, and Stop.

A compact alphabet for smaller LED grids remains a future design exploration;
Stream Deck uses the existing full-resolution glyphs.
