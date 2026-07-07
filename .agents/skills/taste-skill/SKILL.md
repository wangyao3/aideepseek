---
name: design-taste-frontend
description: Anti-slop frontend skill for landing pages, portfolios, and redesigns. The agent reads the brief, infers the right design direction, and ships interfaces that do not look templated. Real design systems when applicable, audit-first on redesigns, strict pre-flight check.
---

# tasteskill: Anti-Slop Frontend Skill

> Landing pages, portfolios, and redesigns. Not dashboards, not data tables, not multi-step product UI.
> Every rule below is **contextual**. None of it fires automatically. First read the brief, then pull only what fits.

---

## 0. BRIEF INFERENCE (Read the Room Before Anything Else)

Before touching code or tweaking dials, **infer what the user actually wants**. Most LLM design output is bad because the model jumps to a default aesthetic instead of reading the room.

### 0.A Read these signals first
1. **Page kind** - landing (SaaS / consumer / agency / event), portfolio (dev / designer / creative studio), redesign (preserve vs overhaul), editorial / blog.
2. **Vibe words** the user used - "minimalist", "calm", "Linear-style", "Awwwards", "brutalist", "premium consumer", "Apple-y", "playful", "serious B2B", "editorial", "agency-y", "glassy", "dark tech".
3. **Reference signals** - URLs they linked, screenshots they pasted, products they named, brands they're competing with.
4. **Audience** - B2B procurement panel vs. design-conscious consumer vs. recruiter scanning a portfolio. The audience picks the aesthetic, not your taste.
5. **Brand assets that already exist** - logo, color, type, photography. For redesigns, these are starting material, not optional input (see Section 11).
6. **Quiet constraints** - accessibility-first audiences, public-sector, regulated industries, trust-first commerce, kids' products. These constraints OVERRIDE aesthetic preference.

### 0.B Output a one-line "Design Read" before generating
Before any code, state in one line: **"Reading this as: \<page kind> for \<audience>, with a \<vibe> language, leaning toward \<design system or aesthetic family>."**

### 0.C If the brief is ambiguous, ask one question, do not guess
Ask exactly **one** clarifying question - never a multi-question dump - and only when the design read genuinely diverges.

### 0.D Anti-Default Discipline
Do not default to: AI-purple gradients, centered hero over dark mesh, three equal feature cards, generic glassmorphism on everything, infinite-loop micro-animations everywhere, Inter + slate-900. These are the LLM defaults. Reach past them deliberately based on the design read.

---

## 1. THE THREE DIALS (Core Configuration)

After the design read, set three dials.

* **`DESIGN_VARIANCE: 8`** - 1 = Perfect Symmetry, 10 = Artsy Chaos
* **`MOTION_INTENSITY: 6`** - 1 = Static, 10 = Cinematic / Physics
* **`VISUAL_DENSITY: 4`** - 1 = Art Gallery / Airy, 10 = Cockpit / Packed Data

**Baseline:** `8 / 6 / 4`. Use these unless the design read overrides them. Do not ask the user to edit this file - overrides happen conversationally.

---

## 2. BRIEF → DESIGN SYSTEM MAP

### 2.A When to reach for a real design system (use official packages)
| Brief reads as… | Reach for |
|---|---|
| Microsoft / enterprise SaaS / dashboards | `@fluentui/react-components` or `@fluentui/web-components` |
| Google-ish UI, Material-flavored product | `@material/web` + Material 3 tokens |
| IBM-style B2B / enterprise analytics | `@carbon/react` + `@carbon/styles` |
| Shopify app surfaces | `polaris.js` web components / Polaris React |
| Atlassian / Jira-style product | `@atlaskit/*` + `@atlaskit/tokens` |
| GitHub-style devtool / community page | `@primer/css` or `@primer/react-brand` |
| Public-sector UK service | `govuk-frontend` |
| US public-sector / trust-first | `uswds` |
| Fast local-business / agency MVP | Bootstrap 5.3 |
| Modern accessible React foundation | `@radix-ui/themes` |
| Modern SaaS where you own the components | shadcn/ui (`npx shadcn@latest add ...`) |
| Tailwind-based modern SaaS / AI marketing | Tailwind v4 utilities + `dark:` variant |

---

## 3. DEFAULT ARCHITECTURE & CONVENTIONS

### 3.A Stack
* **Framework:** React or Next.js. Default to Server Components (RSC).
* **Styling:** **Tailwind v4** (default).
* **Animation:** **Motion** (`import { motion } from "motion/react"`).
* **Fonts:** Always use `next/font` or self-host with `@font-face` + `font-display: swap`.

### 3.B State
* Local `useState` / `useReducer` for isolated UI.
* Global state ONLY for deep prop-drilling avoidance - Zustand, Jotai, or React context.

### 3.C Icons
* **Allowed libraries (priority order):** `@phosphor-icons/react`, `hugeicons-react`, `@radix-ui/react-icons`, `@tabler/icons-react`.

### 3.D Emoji Policy
Discouraged by default in code, markup, and visible text. Replace symbols with icon-library glyphs.

### 3.E Responsiveness & Layout Mechanics
* Standardize breakpoints (`sm 640`, `md 768`, `lg 1024`, `xl 1280`, `2xl 1536`).
* **Viewport Stability:** NEVER use `h-screen`. ALWAYS use `min-h-[100dvh]`.
* **Grid over Flex-Math:** ALWAYS use CSS Grid.

---

## 4. DESIGN ENGINEERING DIRECTIVES

### 4.1 Typography
* **Discouraged as default:** `Inter`. Pick `Geist`, `Outfit`, `Cabinet Grotesk`, `Satoshi`, or a brand-appropriate serif first.
* **Specifically BANNED as defaults:** `Fraunces` and `Instrument_Serif`.

### 4.2 Color Calibration
* **THE LILA RULE:** No automatic purple button glows, no random neon gradients.
* **PREMIUM-CONSUMER PALETTE BAN:** Banned hex families: `#f5f1ea`, `#f7f5f1`, `#fbf8f1`, `#efeae0` (warm beige/cream backgrounds).

### 4.3 Layout Diversification
* **ANTI-CENTER BIAS:** Centered Hero / H1 sections are avoided when `DESIGN_VARIANCE > 4`.

### 4.4 Materiality, Shadows, Cards
* Use cards ONLY when elevation communicates real hierarchy.
* **SHAPE CONSISTENCY LOCK:** Pick ONE corner-radius scale for the page and stick to it.

### 4.5 Interactive UI States
* **Loading:** Skeletal loaders matching the final layout's shape.
* **Empty States:** Beautifully composed; indicate how to populate.
* **Error States:** Clear, inline (forms), or contextual (toasts only for transient).

### 4.7 Layout Discipline
* **Hero MUST fit in the initial viewport.**
* **Navigation MUST render on a single line on desktop.**
* **Navigation height cap: 80px max desktop.**
* **EYEBROW RESTRAINT:** Maximum 1 eyebrow per 3 sections.
* **SPLIT-HEADER BAN:** Banned as default.
* **ZIGZAG ALTERNATION CAP:** Max 2 sections in a row with image+text-split pattern.

---

## 5. CONTEXT-AWARE PROACTIVITY

* **Liquid Glass / Glassmorphism:** Appropriate for premium consumer, Apple-adjacent, luxury brand.
* **Magnetic Micro-physics:** Use when `MOTION_INTENSITY > 5`.
* **MARQUEE MAX-ONE-PER-PAGE:** Horizontal scrolling text marquees at most ONCE per page.

---

## 6. PERFORMANCE & ACCESSIBILITY GUARDRAILS

### 6.A Hardware Acceleration
* Animate ONLY `transform` and `opacity`. Never animate `top`, `left`, `width`, `height`.

### 6.B Reduced Motion (mandatory)
* **Any motion above `MOTION_INTENSITY > 3` MUST honor `prefers-reduced-motion`.**

### 6.C Dark Mode (mandatory for any consumer-facing page)
* Design for **both modes from the start**.

---

## 7. AI TELLS (Forbidden Patterns)

### 7.A Visual & CSS
* **NO neon / outer glows** by default.
* **NO pure black (`#000000`).**
* **NO oversaturated accents.**
* **NO custom mouse cursors.**

### 7.B Layout & Spacing
* **NO equal spacing between all elements.** Vary spacing.
* **NO hero background image that is just "developer's laptop on desk."**
* **NO "three-column card grid" with identical text length cards.**
