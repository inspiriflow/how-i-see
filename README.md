<div align="center">

<img src="assets/hero.jpg" alt="Five Instagram carousel slides: How the internet sees AI agents, then Grok Bot, Claude Duet, ChatGPT Dot and Muse, each a line-art caricature with a one-line punchline" width="100%">

### Turn any topic into a "how the internet sees it" Instagram carousel.

**how-i-see** is a Claude skill that researches what the internet actually says about each subject under a topic, scripts one meme slide per subject for your approval, then draws and renders a ready-to-post 1080×1350 carousel with Codex CLI.

[![Claude Skill](https://img.shields.io/badge/Claude-Skill-D97757)](#-quick-start)
[![Codex CLI](https://img.shields.io/badge/Codex%20CLI-image%20generation-black)](#-requirements)
[![Instagram 4:5](https://img.shields.io/badge/Instagram-1080%C3%971350-E4405F)](#-how-it-works)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/inspiriflow/how-i-see?style=social)](https://github.com/inspiriflow/how-i-see)

[Demo](#-demo) · [Quick start](#-quick-start) · [How it works](#-how-it-works) · [Styles](#-styles) · [Requirements](#-requirements)

</div>

---

## 👀 What is how-i-see

"How the internet sees X" posts work because each slide is one subject, one drawing and one joke that people recognise. Making one means reading threads, finding the take, drafting punchlines and drawing every slide by hand.

how-i-see does that as an agent. Give it a topic, say *"launch channels"* or *"AI agents"*, and it finds the subjects under it, reads what people are saying, and comes back with a script before it draws anything.

| You provide | Example |
|---|---|
| 💬 **A topic** | "AI agents, including Grok Bot, Claude Duet, ChatGPT Dot and Muse" |
| 🎨 **A style** | Clean line caricature, Wojak meme, or a mix |
| 🌐 **Languages** | English, Traditional Chinese, or both as two sets |

You get back a folder of JPGs, one per slide, in posting order.

## ✨ Why how-i-see

- **Grounded in what people say.** Research runs through [last30days](https://github.com/mvanhorn/last30days-skill) across Reddit, YouTube, Hacker News and the web. Every punchline traces back to an excerpt, with a source link.
- **You approve the script first.** Excerpts, the dominant take, the punchline and the drawing for each slide are shown before a single image is generated.
- **Real logos, real text.** Slides are composed in HTML: the product logo and name in the header, the caption set in real type. The AI only draws the picture, so text is never garbled.
- **Instagram-native.** 1080×1350 (4:5) JPGs, one cover plus up to nine subject slides.
- **Two languages, one drawing.** The art is shared and only the header and caption change, so an English and a Traditional Chinese set cost the same generation time.
- **Kind to real people.** Punchlines mock the work or the hype, never looks, identity, health or alleged wrongdoing.

## 🎬 Demo

> Topic: *AI agents, including Grok Bot, Claude Duet, ChatGPT Dot and Muse*. Style: clean line. Languages: English and Traditional Chinese.

| English | 繁體中文 |
|---|---|
| <img src="assets/examples/en/02.jpg" alt="Grok Bot slide" width="100%"> | <img src="assets/examples/zh-TW/02.jpg" alt="Grok Bot 投影片" width="100%"> |
| <img src="assets/examples/en/03.jpg" alt="Claude Duet slide" width="100%"> | <img src="assets/examples/zh-TW/03.jpg" alt="Claude Duet 投影片" width="100%"> |
| <img src="assets/examples/en/04.jpg" alt="ChatGPT Dot slide" width="100%"> | <img src="assets/examples/zh-TW/04.jpg" alt="ChatGPT Dot 投影片" width="100%"> |

The full sets are in [`assets/examples/`](assets/examples).

## 🧭 How it works

```
Topic (+ style, languages)
        │
        ▼
1. Research        → last30days: what each subject gets praised and mocked for
2. Script  ⏸       → per slide: excerpts + links, the take, punchline, drawing  (you approve)
3. Logos           → saved from each subject's own site or profile
4. Draw            → Codex CLI image generation, one image per slide
5. Compose         → headless Chrome lays out logo, name, art and caption at 1080×1350
6. Review  ⏸       → Claude opens every slide, redraws bad ones, then sends them to you
        │
        ▼
~/Pictures/how-i-see/<date>-<topic>/out/<language>/01.jpg … 
```

Each slide is one subject:

```
┌──────────────────────┐
│     [logo]  Name     │  ← real logo + name, set in HTML
│                      │
│     the drawing      │  ← Codex-generated, style-matched
│                      │
│  One-line punchline. │  ← real type, any language
└──────────────────────┘
```

## 🎨 Styles

| Style | Look | Best for |
|---|---|---|
| `line` | Clean hand-drawn line caricature: black outlines, white skin, flat grey clothes, pastel doodles | Products, people, anything cute |
| `wojak` | Wojak meme drawings | Platforms and ideas ("how Reddit sees you") |
| mix | Wojak for platforms and ideas, line for named people | Topics with both |

The skill asks which style and which language every run.

## 🚀 Quick start

**Claude Code**

```bash
git clone https://github.com/inspiriflow/how-i-see.git
cp -r how-i-see/how-i-see ~/.claude/skills/
```

Then run `/how-i-see` with a topic:

```
/how-i-see ai agents including grok bot, claude duet, chatgpt dot and muse
in both traditional mandarin and english
clean line style
```

The slides land in `~/Pictures/how-i-see/<date>-<topic>/`. Nothing is ever posted for you.

## 📋 Requirements

- macOS (uses `sips` and Google Chrome)
- Google Chrome, for the headless layout step
- [Codex CLI](https://github.com/openai/codex) signed in with ChatGPT, with image generation enabled
- Python 3.9+, standard library only
- The [last30days](https://github.com/mvanhorn/last30days-skill) Claude plugin

Set `HOW_I_SEE_CODEX_MODEL` to use a different Codex model (default `gpt-6-luna`).

## 🧩 Working with the output

| To change | Do |
|---|---|
| One drawing | Delete `<work>/art/03.png` and rerun `render.py`. Only that slide is redrawn |
| A caption or name | Edit `<work>/slides.json` and rerun. No redraw |
| Add a language | Add it to `langs` and every `name` / `caption`, then rerun |

Run the renderer on its own:

```bash
python3 how-i-see/scripts/render.py ~/Pictures/how-i-see/<date>-<topic>
```

## 🏗️ Project structure

```
how-i-see/
├── SKILL.md              # The skill: the six-step workflow and its rules
├── scripts/
│   └── render.py         # Draws art via Codex, composes slides via Chrome, exports JPGs
└── references/
    ├── style-line.jpg    # Style reference for the line caricature
    └── style-wojak.jpg   # Style reference for the Wojak drawings
assets/                   # Hero image and example carousels
```

## ⚠️ Before you post

Logos and likenesses are the trademarks and images of their owners, and the drawings are AI-generated caricatures, not official characters. Check each slide before posting, and keep to each platform's rules.

## 🤝 Contributing

Issues and pull requests are welcome, especially new styles, languages and layouts.

## ⚖️ License

[MIT](LICENSE) © Alex Lou
