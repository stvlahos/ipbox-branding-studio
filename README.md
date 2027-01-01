# IPBOX.GR Branding Studio for Claude

[Ελληνικά](README.el.md)

A Claude skill that builds a complete brand identity: logo, brand book, social media images, print files and packaging. The logo is drawn as geometry, not as an AI picture, so it comes out as clean vector artwork in SVG and PDF.

The skill speaks **Greek** and every font it contains supports Greek.

![VANTOR packaging: box, bottle, jar and tube](images/vantor-syskevasia.webp)

## What you get

- Logo in SVG, PDF (RGB and CMYK) and PNG: horizontal, stacked, mark only, in colour, white and black
- Brand book of up to 27 pages
- 35 images for Instagram, Facebook, LinkedIn, YouTube, TikTok, Pinterest and web
- Labels and product pictures, if the business sells packaged products
- 9 print items with crop marks, plus letterhead and invoice in Word
- Homepage design for desktop and mobile
- Strategy document in 14 sections, with sources
- Favicon, app icons, `colors.css` and an ASE palette

## How it works

1. It asks about the business, the audience and the tone.
2. It researches the market and sets a direction.
3. It shows three logo proposals and **waits for you to choose**.
4. It writes the copy and the strategy.
5. It builds and checks the full package.

## Install

You need a Claude account with code execution turned on. The first run installs Python libraries, so it needs network access.

**Claude Code:** copy the inner `ipbox-branding-studio` folder (the one with `SKILL.md`) to `~/.claude/skills/`, or to `.claude/skills/` for one project. Then type `/reload-skills` or start a new session.

**claude.ai:** download the ready ZIP from [academy.ipbox.gr](https://academy.ipbox.gr/en/claude-skills/ipbox-branding-studio/) and upload it as it is. The same page has step by step instructions. The ZIP that GitHub's "Code" button gives you has a different structure and is not meant for upload.

Then describe what you need, for example:

> Design a logo and brand book for a physiotherapy practice, with a calm tone and without the usual medical blue.

## Examples

All brands are fictional.

**VANTOR**, men's grooming. Designed by Claude with the method of this skill. The 3D product pictures were rendered separately.

<p>
  <img src="images/vantor-logotypo.webp" width="49%" alt="VANTOR logo">
  <img src="images/vantor-instagram.webp" width="49%" alt="VANTOR Instagram grid">
</p>

**Εωθινή**, perfume house. Files produced by the skill itself.

| Logo proposals | Brand book |
|---|---|
| ![Logo proposals](images/aroma-protaseis.webp) | ![Brand book](images/aroma-brandbook.webp) |
| **Labels** | **Instagram grid** |
| ![Labels](images/aroma-etiketes.webp) | ![Instagram grid](images/aroma-instagram.webp) |

## Good to know

- CMYK colours are calculated without a printer profile. Ask your print shop for a proof.
- Fields in [brackets] on labels and invoices must be filled in and checked by the business.
- There is no legal trademark check. Talk to a lawyer before you register a name or logo.

## Licence: no commercial use

Copyright IPBOX.GR. Released under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). You may use, change and share it for noncommercial purposes, such as personal projects, study and teaching, as long as the licence and the copyright notice stay with it.

**Commercial use is not allowed without written permission.** That includes making a brand for your own business or for a client, and selling the skill or anything based on it. For permission, [contact us](https://academy.ipbox.gr/en/contact/).

The fonts in `ipbox-branding-studio/assets/fonts` belong to their creators and keep their own SIL Open Font License, found in the `licenses` folder there.

## About

Made by [ipbox academy](https://academy.ipbox.gr/en/), training in AI, IT and economics. Claude is a product of Anthropic. ipbox academy is not affiliated with Anthropic.
