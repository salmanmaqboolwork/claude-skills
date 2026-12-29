# Spec file for render.py

A JSON list with one object per thumbnail. Photo paths are relative to the spec file.

```json
[
  {
    "name": "quoting-software",
    "label": "Quoting software",
    "headline": ["PRICE", "CABINET"],
    "accent": "JOBS FAST",
    "style": "photo",
    "side": "right",
    "photo": {"file": "kitchen.jpg", "focus_x": 0.2, "brightness": 1.0},
    "blocks": [
      {"type": "value", "label": "Timber parts", "value": "$640"},
      {"type": "value", "label": "Selling price", "value": "$1,000"}
    ]
  },
  {
    "name": "surgical-cases",
    "label": "Orthopedic cases",
    "headline": ["SURGICAL", "CASES"],
    "accent": "ON TRACK",
    "style": "card",
    "side": "left",
    "photo": {"file": "knee.jpg", "focus_x": 0.6, "focus_y": 0.38, "zoom": 1.1},
    "blocks": [
      {"type": "row", "label": "Knee case", "tag": "Implant design"},
      {"type": "row", "label": "Elbow case", "tag": "Surgery plan", "tone": "wait"},
      {"type": "row", "label": "Shoulder case", "tag": "Scan received", "tone": "idle"}
    ]
  }
]
```

## Fields

| Field | Meaning |
|---|---|
| `name` | File name. The YouTube video ID is handy |
| `label` | Small pill. Shown in capitals. `"keep_case": true` keeps your casing, for "iMESSAGE" |
| `headline` | List of 1 or 2 lines in white |
| `accent` | Last line, in the accent color |
| `style` | `photo`, `card`, `screen`, `phone`, `trio`, `portrait` |
| `side` | Side of the image: `left` or `right`. The words go on the other side |
| `tilt` | `true` tilts a `card` or `screen` |
| `chip` | Small floating note on `screen` and `phone` |
| `new` | `true` marks it NEW in the preview |

## Photo

`file`, plus: `focus_x` and `focus_y` (0 to 1: which part stays in view), `zoom` (1 or more), `brightness` (1.0 to 1.3 usually), `flip` (mirror, not for photos with readable text), `rotate` (degrees), `width` (photo style only, default 820).

If the important part sits behind the card or the words, change `focus_x` first, then `flip`, then `zoom`.

## Blocks

| Type | Fields |
|---|---|
| `row` | `label`, `tag`, `tone` (`good`, `wait`, `idle`, `bad`), `note` |
| `value` | `label`, `value`, `strong` |
| `stats` | `items`: two or three `[label, value]` pairs |
| `title` | `text` |
| `bars`, `line` | `values`: list of numbers |
| `table` | `head`, `rows`, `total` (highlights the last row). `true` and `false` draw a tick or a cross |
| `board` | `columns`: `[title, [items]]`. The last column is highlighted |
| `flow` | `steps`: `[name, tag]` pairs |

How much fits: `photo` 1 or 2 blocks (one block makes a shorter card), `card` 3 rows, `screen` a title and 4 rows, or stats and a chart.

## Phone

```json
"style": "phone", "chip": "Visit booked",
"screen": {"type": "call", "name": "New customer", "status": "AI is answering", "time": "02:14"}
```

```json
"style": "phone", "chip": "AI writes, you send",
"screen": {"type": "chat", "name": "James", "messages": [
  {"text": "What is the price?"},
  {"from": "draft", "title": "AI draft", "text": "It starts at $90. Free for a call at 4?", "button": "Send"},
  {"text": "Yes, please"}
]}
```

`from` is `them` (default), `me` or `draft`.

## Trio

`side` must be `right`. `panels` has exactly 3 items: `title`, `label`, `tag`, `tone`, `photo`.

## Portrait

Uses `portrait` from the profile: a PNG or WebP with a transparent background. Optional: `subtitle` (use `\n` for a new line), `portrait_x`, `portrait_y`, `portrait_width`.

## Messages from the script

`CHECK` means text does not fit. Shorten the words. Do not shrink the type.
