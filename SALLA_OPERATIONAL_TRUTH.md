# Salla Platform Architecture and Operational Truth

## 1. Executive Grounding and Project Classification

Salla is an enterprise cloud commerce platform. It is not an open static site host or standard fullstack framework where an automated agent can unilaterally push code, restart a service, and verify storefront changes. Salla enforces strict authentication, proprietary template parsing, server-side component registration, and private merchant database state.

AI coding assistants can generate templates, write SCSS, configure bundlers, and validate JSON schemas. However, an AI agent cannot directly manipulate Salla cloud databases, install themes onto private demo stores without partner credentials, or interact with the browser-based Salla visual customizer unless authenticated human confirmation is provided.

Claiming that local file creation or local compilation represents a completed Salla theme deployment is false. Every development step must be evaluated against physical platform boundaries.

### Project Type A: Paid Marketplace Theme Customization
When a merchant engages a developer to customize an existing paid theme (such as Theme Saji or Theme Basel):
- The developer does not have access to the original theme author's private source code or GitHub repository.
- Customization occurs inside the merchant control panel via the Theme Visual Customizer, theme settings, and supported Custom CSS and JavaScript injection panels.
- Account requirements include a Salla Pro or Salla Special subscription, an active custom domain, and staff access with "Store Design" permissions.
- The technical objective is styling and layout adjustments without breaking native platform web components.

### Project Type B: Bespoke Salla Theme Engineering
When a developer builds an original theme from scratch or extends official starters (such as Theme Raed):
- The developer has full local access to template files, manifest configuration, and build toolchains.
- The workflow runs through Salla Partners Portal, Salla CLI (`salla theme preview`), and GitHub repository synchronization.
- Account requirements include a Salla Partners account, linked GitHub application, and an assigned Salla Demo Store.
- The technical objective is authoring `twilight.json`, custom homepage block schemas, layout templates, asset bundling, and marketplace publishing.

Mixing these two types causes severe operational failure. When a project asks for customizing an existing paid theme, the developer must never assume repository access or rebuild the theme from scratch.

---

## 2. Platform Architecture: Twilight React vs. Legacy Twilight Twig

Salla themes operate across two architectural generations:

### Twilight React Architecture (Current Generation)
- Core Framework: React components and file-system routes placed under the `app/` directory.
- Build Toolchain: Vite for local compilation and hot asset reloading.
- Manifest: Modern `twilight.json` defining React block schemas and theme settings.
- Metadata and SEO: Handled via native platform `jsonLd` utilities and route meta exports.

### Twilight Twig Architecture (Legacy Generation)
- Core Framework: Twig templates placed under `src/views/layouts/` and `src/views/pages/`.
- Build Toolchain: Webpack 5 with PostCSS, Sass, and Tailwind CSS compiling into `public/app.css` and `public/app.js`.
- Manifest: Legacy `twilight.json` mapping dot-notation component paths (`home.component-name`) to Twig templates.
- Metadata and SEO: Rendered via Twig layout blocks and custom script tags.

Every theme project must execute an engine detection pass prior to modifications. Applying Twig patches to a Twilight React theme, or expecting Vite configurations in a legacy Twig theme, breaks the project build immediately.

---

## 3. Unidirectional Cloud Dependency Hierarchy

The platform enforces a strict unidirectional dependency hierarchy:

```text
+--------------------------------------------------------+
| 1. Salla Partners Portal                               |
|    - Theme Registration (Theme ID)                     |
|    - Demo Store Association                            |
|    - Component Metadata Registration                   |
|    - Theme Version and Marketplace Publishing          |
+---------------------------+----------------------------+
                            |
                            v
+--------------------------------------------------------+
| 2. GitHub Remote Repository                            |
|    - Canonical Version Control                         |
|    - Public Assets Branch (public/ committed)          |
|    - Webhook Sync to Salla Partners                    |
+---------------------------+----------------------------+
                            |
                            v
+--------------------------------------------------------+
| 3. Local Theme Workspace                               |
|    - twilight.json Specification                       |
|    - Twig or React Templates                           |
|    - SCSS and JavaScript Source                        |
|    - Asset Compilation into public/                    |
+---------------------------+----------------------------+
                            |
                            v
+--------------------------------------------------------+
| 4. Salla CLI Streaming Preview                         |
|    - Draft Creation (salla theme preview)              |
|    - Local Asset Server (localhost:8000)               |
|    - WebSocket Reload Relay (localhost:8001)           |
+---------------------------+----------------------------+
                            |
                            v
+--------------------------------------------------------+
| 5. Demo Store Visual Customizer and Storefront         |
|    - Merchant Cloud Database                           |
|    - Section Customizer (Add Section Sidebar)          |
|    - Twilight Server-Side Rendering Engine             |
|    - Salla Web Components (<salla-product-card>, etc.) |
+--------------------------------------------------------+
```

Local code edits at level 3 have zero effect on level 5 until level 2 and level 1 are synchronized and the demo store database updates its active schema.

---

## 4. The Nine Permanent Platform Invariants

Derived from historical project friction points, these nine invariants are enforced on every turn:

1. No False Completion Claims: A successful local build command only proves that local compilation passed. It does not prove that Salla accepted the theme or that the storefront renders correctly. Verification requires inspecting the live store.
2. Cloudflare Challenge Boundaries: Salla preview proxies route through Cloudflare bot detection. Headless browser automation must not be relied upon as the sole proof of visual completion. Human browser confirmation is mandatory.
3. Homepage Component Isolation: In Twilight Twig, `src/views/pages/index.twig` must isolate `{% component home %}` inside `{% block content %}` with zero raw HTML sibling sections. Raw HTML sections break Salla's visual editor parser.
4. One-Way Cloud Database State: Editing `twilight.json` locally does not update an active demo store database. The developer must push commits to GitHub and trigger "Update on Demo Store" in the Salla Partners Portal.
5. Windows Shell UTF-8 Enforcement: PowerShell and Python scripts must force UTF-8 console output to prevent fatal CP1252 charmap encoding errors when handling Arabic typography.
6. Git Repository Isolation: Never clone external repositories (such as `theme-raed`) directly inside the active theme workspace without establishing clean submodule boundaries.
7. SPA Documentation Traps: Salla developer documentation runs as an API Dog client-side Single Page Application. Static HTTP fetch tools receive empty shells. Rely on local reference repositories and official GitHub releases.
8. Zero Token and Credential Leakage: Auto-login preview URLs contain encrypted access tokens (`access_token=...`). Never write raw session tokens to public git branches, markdown documentation, or chat transcripts.
9. Human-In-The-Loop Approval Gates: Critical transitions (database schema reload, visual customizer placement, real order testing, marketplace publishing) require explicit human sign-off.

---

## 5. Account Eligibility and Pre-Flight Gates for Type A

Before accepting or starting a Type A paid theme customization project:
- Subscription Plan Check: The store must be on Salla Pro or Salla Special. Basic plans do not support custom CSS/JS.
- Custom Domain Check: An active custom domain must be connected to the store.
- Staff Permission Check: Staff credentials must include explicit "Store Design" permissions.
- Baseline Backup: Existing custom code in theme settings must be exported before edits begin.

---

## 6. Catalog Ingestion Standards (100 Products)

When uploading product catalogs via Salla API or Excel import:
- Field Validation: Salla API creation payloads require `price` for base pricing and `sale_price` for promotional pricing. Field names like `regular_price` apply to read responses, not write requests.
- Image Attachment: Products remain hidden in the storefront until at least one image is uploaded.
- Stock Levels: Products default to out-of-stock unless explicit inventory quantities are declared.
- Immutability: Product type (physical, digital, service) cannot be altered once created.
- Tax Profile: Do not hardcode VAT rates into import payloads. Salla applies store-level tax settings.
- Pilot Ingestion Checkpoint: Import five representative products first. Verify variants, images, stock, and prices in the live store. Only after verification should the remaining 95 products be imported.

---

## 7. Tracking Pixels, CAPI, and Deduplication Standards

- Separate Browser and Server Tracking: Installing a client pixel does not automatically activate server-side conversion tracking. Use native Salla App Store plugins for Meta CAPI, Snapchat CAPI, and TikTok CAPI where available.
- Deduplication Keys: Browser and server events must pass matching `event_id` parameters to prevent duplicate counting in advertising dashboards.
- Refresh Protection: Ensure purchase events do not re-fire when customers refresh order confirmation pages.
- Event Listener Cleanup: When listening to Salla cart events via custom client scripts, always provide clean deregistration handlers (`salla.cart.event.offItemAdded()`).

---

## 8. Technical SEO Invariant Process

- Native Output Audit: Modern Salla themes natively output canonical links, Open Graph tags, and JSON-LD structured data. Inspect existing page source before injecting custom metadata to avoid duplicate tags.
- Semantic Headings: Enforce a single `h1` element per page template and nest secondary titles under `h2` and `h3`.
- URL and Crawlability: Confirm that `robots.txt` does not block search engines and that `sitemap.xml` contains active product URLs.

---

## 9. Twelve-Point Mandatory Acceptance Checklist

A Salla project is never marked complete until all twelve gates pass on the actual merchant storefront:
1. Storefront Rendering: Homepage, categories, product pages, cart, and search templates render correctly.
2. Responsive Fidelity: Viewports at 375px, 768px, 1024px, and 1440px match designs.
3. RTL Layout: Arabic typography, menus, margins, and directional icons display right-to-left.
4. Catalog Reconciliation: All 100 products and variants are verified present.
5. Inventory Accuracy: Quantities and out-of-stock behaviors behave correctly.
6. Cart Interactions: Add, remove, quantity update, and variant switching update totals cleanly.
7. Checkout Path: Redirection to Salla secure checkout executes without console errors.
8. Pixel Attribution: Meta, Snapchat, and TikTok events fire with valid product IDs and currency.
9. Event Deduplication: Purchase conversions do not double-fire upon page refresh.
10. SEO Verification: Canonical URLs, meta tags, and structured data pass validation without duplicates.
11. Real Storefront Verification: All deliverables are verified on the merchant's live URL.
12. Client Handover: Delivery package includes change log, code backups, and rollback guidance.

---

## 10. Ubiquitous Language Glossary

- Twilight React: Salla modern theme engine executing React components with Vite under `app/`.
- Twilight Twig: Salla legacy theme engine executing Twig templates with Webpack under `src/views/`.
- Project Type A: Paid theme customization using merchant dashboard settings and custom CSS/JS.
- Project Type B: Bespoke theme development with source repository access and Salla CLI.
- Component Path: Dot-separated reference in `twilight.json` mapping to a template file.
- Demo Store: Test store assigned to a partner account for development and visual customizer testing.
- Preview Session: Temporary draft session established by Salla CLI combining local asset streaming with remote Twilight rendering.
- Visual Customizer: The browser-based theme customizer where merchants arrange sections, edit typography, and configure colors.
