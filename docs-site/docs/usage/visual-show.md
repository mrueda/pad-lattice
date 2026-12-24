# Visual Show

**Can 64 lights tell a story?** Show is the creative side of Pad-Lattice.
The same grid that draws a question mark when Codex needs you becomes a
tiny screen for a short film made of light.

In **A Spark Becomes a Constellation**, a single light finds a companion.
A storm separates them. Watch how one light calls out and the others answer.
The story lasts about 43 seconds, with an optional soundtrack.

![Eight scenes showing one spark becoming an idea, finding a friend, surviving a storm, calling a community, and forming the Pad-Lattice constellation](/img/visual-show-storyboard.svg)

**Demo teaches the controls. Show is just for watching.** No agents are
running in the story, and none of the lights ask you to press a button.
To watch without hardware, open the [public pad](pathname:///play/), choose
**Show**, then **Start Show**.

## Play in Desktop

1. Disconnect real conversations.
2. Choose **Demo & Show > Show**.
3. Enable **Sound** for the music.

A connected MIDI controller and paired browsers follow the performance.
Use **Back to live pad** to stop. Only the administrator can start or stop
playback; connecting a real agent ends the show.

Switch between **Grid**, **APC mini**, and Stream Deck layouts while it plays. The 8-, 15-,
and 32-key views condense the grid into an animation; the physical Stream Deck plugin
does not currently play Show.

## Outer Rails During Show

The top and right buttons become part of the animation, **not controls**:

- Usually they show progress through the story.
- During the search, they follow the moving light's row and column.
- In the storm, they form a red border.
- In the finale, colors travel around the grid.

They do not simply copy the grid's colors. The Launchpad Pro Mk1's left and
bottom buttons stay unused. On the [APC mini MK2](./apc.md), the buttons
**below** the grid take the place of the top lights. Both button strips
are single-color; the grid uses full RGB.

## Play from the CLI

```bash
pad-lattice show --surface midi --audio
pad-lattice show --surface web
pad-lattice show --surface both --audio
```

MIDI playback starts immediately and opens the device directly; stop any daemon
using that device first. Web modes wait for **Start Show** on the local
administrator page. Browser sound is enabled separately on each device.

Use `--tempo 0.8` for slower playback or `--tempo 1.2` for faster playback.
Press `Ctrl-C` to stop.

## How It Is Made

The story and score are written once in Python, then compiled into shared
animation and audio files for physical and virtual playback. There is no
separate browser composition.

See the [experience asset compiler](../technical-details/developer-guide.md#experience-asset-compiler)
for the source files, schemas, and build commands, or
[Audio Feedback](./audio-feedback.md) for sound setup.
