# Miro AI Alt

A free AI alternative to Miro that runs as a Claude artifact: an infinite board laid out like Miro's, with shapes, connectors that stay attached, sticky notes, frames, pen, align and group, opens `.excalidraw` files, Mermaid and images and exports PNG, SVG, PDF, Excalidraw or Mermaid, everything stored on your computer, with Claude built in (describe a flowchart, sequence diagram, org chart or timeline and it draws editable shapes, or ask it to explain the board).

Ask Claude also reads files you give it: click the paperclip or drop files on the Ask Claude panel (text, PDF, Word, Excel, PowerPoint and images).

**Use it:** https://claude.ai/artifact/247Vg3t1VFBMQMKgkhbN95

- `index.html`: the app (single file).
- `FEATURES.md`: every control of the original, how each is implemented (code / AI / local / not possible), and the test matrix.
- `i18n/`: English and Chinese strings.
- `build/`: no sources; the two patch scripts that added attach files and the make-a-copy prompt to the previous `index.html` (see `build/README.md`). Paths written as `$STORE_REPO` are placeholders.

## Install

1. Open the link above in Claude for Mac or Windows.
2. Click **Share** at the top right and create a copy. Ask Claude only works in your own copy: in the shared original, Claude is switched off by the platform.
3. In your copy, choose **Install as app**.

Part of [Claude AppStore](https://github.com/fengyiqicoder/claude-appstore).

Unofficial. Not affiliated with, endorsed by or connected to RealtimeBoard, Inc. dba Miro. "Miro" is a trademark of its owner and is used only to say what this app is an alternative to. No original artwork is used.
