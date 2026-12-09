# Experiments Studio — design system
Source inspiration (public pages inspected): https://www.scrolltide.co/ — cinematic landing pages and motion; https://www.scrolltide.co/components — component patterns; https://www.scrolltide.co/shaders — GPU backgrounds and offscreen pause; https://navbar.gallery/ — desktop/mobile navigation; https://www.cta.gallery/ — clear action hierarchy; https://styles.refero.design/ — AI-readable DESIGN.md. These are reference sources, not a license to copy proprietary designs, prompts or shaders. Scrolltide advertises paid access; no subscription or premium content accessed.
## Original design
A dark editorial research console, not a generic dashboard. A single primary action ("Launch experiment"), concise metadata, original visual identity, real thumbnails from verified builds. Dark ink #101619, panel #192126, text #eef2ed, muted #a8b5b2, jade #b6e6b9. Use system sans typography, uppercase tracked micro-labels, large title with compact line height, generous whitespace, 12–20px radii. Avoid gradients on every card, glass on every surface, fake metrics, badge clutter.
## Navigation
Sticky compact brand/header with Library and Research links; anchor navigation; filter buttons with aria-pressed, search input with label, empty state. On mobile, stack content and preserve comfortable touch targets (44px). Primary action is launch; secondary action is source/evidence. Do not spawn a hidden canvas or iframe per card. One active experiment frame, created only on explicit launch. Close destroys iframe; launch another replaces it. Provide direct open link to same demo. No automatic sound or playback.
## Motion and accessibility
One original lightweight Three.js hero shader (contour-flow abstraction). Limit backing resolution; pause via IntersectionObserver when offscreen and visibilitychange when tab hidden; reduced-motion preference uses static frame and no scroll effects. Visible pause toggle. Keep hero purely decorative (aria-hidden). CSS fallback when WebGL unavailable. Scrolling is native, no scroll hijacking. Keyboard focus, semantic landmarks, contrast, live search count, Escape closes viewer. No external fonts or trackers.
## Validation
Desktop and 390px mobile viewport, no horizontal overflow; category/search and empty state; lazy frame starts only after explicit action; direct link correct; close removes frame; keyboard Escape; reduced motion and offscreen shader pause. Verify actual demos with their own regression tests. Public launch/deployment and physical-device performance are separate from repository build.

## Expanded reference library — V0.48
User-supplied list of ten websites, retained alongside the original six (Scrolltide overlaps, total 15 links). Public source review only; individual examples, premium packs and executable component code not imported.
| Resource | Research use | Evidence boundary |
|---|---|---|
| https://scrolltide.co/ | Cinematic landing pages and scroll interactions | Public homepage, advertises prompts/templates and premium access |
| https://www.awwwards.com/ | Typography, art direction, storytelling | Homepage inaccessible this review; Awwwards' public PWA book and secondary search references support broad scope |
| https://godly.website/ | Curated creative layouts | Homepage inaccessible; indexed individual design pages located |
| https://60fps.design/ | App navigation, sheets, onboarding and microinteractions | Public collection index reviewed; individual videos not reproduced |
| https://21st.dev/ | Component taxonomy, UI and prompt references | Public catalog reviewed; verify license for each selected component |
| https://ui.aceternity.com/ | Animated tabs, cards and visual effects | Public indexed component/docs descriptions reviewed; direct homepage inaccessible |
| https://magicui.design/ | React motion elements and landing pages | Public homepage describes free/open-source components and separate Pro products |
| https://threejs.org/ | Primary browser rendering and TSL | Official site lists r187 at review; lab remains pinned r180 until migration tests |
| https://www.shadertoy.com/ | GLSL experiments, procedural effects | Direct site inaccessible; https://threejs.org/manual/pages/shadertoy.html explains uniform adaptation and gives a noncommercial example. No shader copied. Check each shader's license before reuse |
| https://lovable.dev/ | Rapid app prototyping | Public homepage reviewed; no account, deployment or generated app used |
## Motion tokens and lifecycle
Native Web Animations API, not imported React dependencies: 120ms feedback, 180ms viewer entrance, 240ms card entrance, 24ms stagger capped at 96ms. Animate opacity/transform for entrances; search remains immediate. Reduced-motion preference skips new animations and cancels active ones; tab hidden cancels; replacement/removal cancels previous effects. Use Animation.finished rejection handling and identity guard. Reference: https://developer.mozilla.org/en-US/docs/Web/API/Web_Animations_API and https://developer.mozilla.org/en-US/docs/Web/API/Animation/cancel . Never delay core UI state changes to wait for decoration. Use keyboard and same-origin iframe Escape, restore launch focus. Full accessibility and screen-reader review remain separate.
