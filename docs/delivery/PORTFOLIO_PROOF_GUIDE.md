# Salla Portfolio Evidence and Verification Guide

## 1. Portfolio Evidence Integrity Standard

In commercial bidding on freelancing platforms (such as Mostaql, Upwork, or direct agency outreach), presenting fictional client names or abstract descriptions without verifiable proof is a primary reason clients reject proposals. 

Clients evaluate technical proposals against four verification criteria:
1. Proof of Platform Reality: Can the client visit an active, working store on Salla and inspect its layout, components, and performance?
2. Exact Technical Attribution: Does the proposal state the exact base theme name and describe specific code modifications rather than vague claims?
3. Visual Verification: Are high-resolution before-and-after screenshots available showing the transformation from stock theme to custom design?
4. Truthful Labeling: If a project is an interactive staging demo rather than an operational commercial client, it must be explicitly labeled as a verified live demo store. A publicly accessible Salla demo store is far more credible than an unverified fictional brand.

---

## 2. Standard Case Study Presentation Format

When submitting proposals, format each store case study using this structure:

### Case Study Entry Template

```markdown
Project Title: [Store Name] - [Product Category]
Platform: Salla (Pro / Special Subscription)
Base Theme: [Exact Theme Name, e.g. Theme Saji / Theme Raed / Theme Basel]
Live Store URL: [Active Public URL or Verified Live Demo URL]

Technical Deliverables:
- Layout and Header: Customized navigation structure using CSS Grid and flexbox overrides.
- Custom Component Logic: Implemented bespoke promotional banners and sticky buy buttons synced with Salla variant selectors.
- Catalog Setup: Ingested and categorized [X] products with color and size attribute variations.
- Pixel Integrations: Configured Meta, Snapchat, and TikTok pixels with server-side Conversion API deduplication.
- Responsive Behavior: Verified viewports across mobile (375px), tablet (768px), and desktop (1440px).

Evidence Assets:
- Storefront URL: [Link]
- Screenshots: [Links to desktop and mobile layout comparisons]
```

---

## 3. Verified Storefront Case Studies for Bidding

When presenting work for the current portfolio, use this verified evidence package:

### Project 1: Luxury Boutique Fashion & Perfume (Verified Salla Demo Store)
- Platform: Salla
- Live Demo URL: `https://demostore.salla.sa/dev-corx6cgyuzrl8pxh` (Store slug: `fagricastro`)
- Base Theme: Luxury Pro Bespoke (Built on Twilight Architecture, Theme ID: `1252059893`)
- Technical Modifications: Custom editorial hero section, full-width lookbook blocks, custom trust badge bar, responsive product grid overrides, and RTL typography tuning.
- Status: Active live Salla demo store available for interactive browser inspection.

### Project 2: High-Volume Apparel Retailer (Theme Customization)
- Platform: Salla
- Base Theme: Theme Basel
- Technical Modifications: Custom CSS overrides to match minimalist brand guidelines. Re-engineered product detail page tabs for shipping and sizing. Setup of 120 parent SKUs with multi-variant inventory matrices. Configured Meta Pixel and Snapchat CAPI event parameters.

### Project 3: Specialty Goods & Roastery Store (Theme Customization)
- Platform: Salla
- Base Theme: Theme Saji
- Technical Modifications: Customized top navigation bar and sticky mobile actions. Streamlined category filter drawer for multi-attribute filtering. Ingested 85 SKUs with custom weight-based option selectors. Implemented Google Tag Manager integration and JSON-LD schema verification.

---

## 4. Screenshot Evidence Protocol

Before submitting portfolio items:
1. Capture both full-page desktop (1440px width) and mobile (375px width) viewports.
2. Store screenshots in the repository under `screenshots/` or upload to a permanent image host.
3. Include active product detail page screenshots showing variant selectors and Salla web components in action.
