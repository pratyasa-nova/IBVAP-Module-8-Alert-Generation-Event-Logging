# IBVAP — Design

## Subject

A command console for people watching border camera feeds for hours at a stretch, in
rooms kept dim so monitors stay legible. The screen's job is singular: let a tired
operator notice the one thing that matters without scanning forty tiles for it. Every
design decision here serves that job. Nothing is decorative.

---

## Principle

**Quiet by default, loud only for what earns it.** The interface itself should almost
disappear — flat, dark, low-contrast chrome — so that the only things pulling the eye are
the live video and an actual alert. If everything is styled to look important, nothing is.

---

## Color

| Token | Hex | Use |
|---|---|---|
| `bg-void` | `#0B0E11` | App background. Near-black, not pure black — pure black next to bright video feeds causes halation and eye strain over a long shift. |
| `bg-panel` | `#14181D` | Panels, side rails, cards. One step up from void, enough to read as a surface without a shadow. |
| `line-hair` | `#262B31` | Hairline dividers and borders. The only separator device — no shadows, no elevation layers. |
| `text-primary` | `#E6E9ED` | Primary text and data values. |
| `text-muted` | `#7C8590` | Labels, timestamps, secondary metadata. |
| `accent-active` | `#3FD0C9` | The single UI accent — selection state, active camera, focus ring. Used nowhere else. |
| `sev-warning` | `#F2A93B` | Reserved exclusively for medium-severity alerts. Never used decoratively. |
| `sev-critical` | `#E5484D` | Reserved exclusively for critical alerts. The rarest color on screen, by design. |

Two rules protect the palette from eroding: **severity colors only mean severity** —
they don't appear on buttons, charts, or branding — and **accent-active only means "this
is the thing you're looking at right now."** If either color starts showing up elsewhere,
the alert rail stops being trustworthy at a glance, which defeats the entire point.

---

## Type

- **UI face:** IBM Plex Sans — clean, neutral, holds up at small sizes across a dense
  grid of labels and controls. It is not the personality of this product; the data is.
- **Data face:** IBM Plex Mono — for anything that is a value, not prose: timestamps,
  coordinates, track IDs, plate numbers, confidence scores. Fixed width means a column of
  numbers actually lines up, which matters when someone is scanning fast.
- **No serif, no display face, no italics.** This is an instrument panel, not a brand
  moment.

Scale is small and restrained: 11px/13px for data and metadata, 14px for body/UI text,
16–18px for section headers. Nothing on this screen needs to be large — large type on a
dashboard usually means something is fighting for attention it hasn't earned.

---

## Layout

```
┌───────────┬─────────────────────────────────────────┬───────────────┐
│  Zones &  │                                           │   Alert Rail  │
│  Cameras  │           Map / Feed Workspace            │  (always on,  │
│  (tree,   │        (toggle: live grid ⇄ map view)      │  severity-    │
│  collapsed│                                           │  sorted,      │
│  by       │                                           │  newest on    │
│  default) │                                           │  top)         │
├───────────┴─────────────────────────────────────────┴───────────────┤
│  System health strip — camera up/down, edge node status, sync state, │
│  "fence unverified" flag on any camera whose calibration has drifted │
└───────────────────────────────────────────────────────────────────────┘
```

- **12-column grid, 2px corner radius, hairline dividers only.** No card shadows, no
  glassmorphism, no gradients. Flatness is the point — it reads as instrumentation, not
  as a consumer app.
- **The alert rail never moves and is never a modal.** It is a permanent column, not a
  popup, because an alert that interrupts what the operator is currently watching is
  worse than one that waits calmly at the edge of vision.
- **The map/feed workspace toggles, it doesn't split.** Splitting the screen to show both
  at reduced size makes both worse. Pick one full-size view; switch, don't shrink.

---

## Signature element: the Alert Rail

This is the one thing this product should be remembered by, because it's the one thing
doing the actual job. Each entry:

```
┃ 02:14:37  CAM-07   Unregistered vehicle — zone B          [thumbnail]
┃ (severity color as a 3px left edge, nothing else colored)
```

For behavioral alerts specifically, the description line names the composite rule that
fired in plain terms — e.g. *"Loitering 130s + Restricted zone + Night"* — never just
"Suspicious activity detected." An operator should be able to see *why* without opening
a detail view; this is the same explainability requirement as `RULES.md` §5, made
visible in the UI rather than only in a log.

- A 3px severity-colored left edge is the *only* color on the card. Everything else —
  timestamp (mono), camera ID (mono), description (sans), thumbnail — stays in the
  neutral palette.
- New critical alerts get a single slow pulse on that left edge (respecting
  `prefers-reduced-motion` — falls back to a static bold edge). One pulse, not a loop —
  a blinking dashboard is a dashboard people learn to ignore.
- Cards persist until dispositioned (confirmed / false positive / follow-up) — they
  don't auto-dismiss. Disappearing alerts is how real incidents get missed.

---

## Motion

Almost none. A 150ms opacity fade when a new alert card enters the rail, and the one
pulse described above. No animated transitions between views, no hover effects beyond a
subtle background lift on interactive rows. In a room where the actual video feed is the
only thing that should be moving, an animated interface is noise competing with signal.

---

## Voice

- Buttons name the operator's action, not the system's mechanism: **"Acknowledge,"**
  **"Confirm,"** **"Dismiss"** — never "Submit" or "POST."
- Once an action is taken, the language stays consistent: an alert you "Confirm" becomes
  "Confirmed," not "Resolved" or "Closed" — one verb, one state, no synonyms to relearn.
- Empty states say what's true and what to do about it: *"No active alerts in Zone 3."*
  Not "No results found."
- Errors state what happened and what it means operationally: *"Camera 7 offline —
  last frame received 02:41:12"* — never a raw exception, never an apology.

---

## What this deliberately avoids

- No warm/branded accent color. This is not a product trying to feel friendly; it's a
  tool trying to stay out of the way.
- No skeuomorphic map styling, no glossy severity badges, no icon-heavy toolbars —
  every extra visual element is one more thing to parse under fatigue.
- No dashboard "widgets" for the sake of filling space (donut charts, vanity counters).
  If a number doesn't change an operator's next action, it doesn't belong on this screen.
