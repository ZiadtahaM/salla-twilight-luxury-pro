# Salla E-Commerce Project Delivery Standard

## 1. Project Classification: Type A vs. Type B

Every incoming Salla engagement must be classified into one of two distinct commercial and technical project types before touching any code or making technical commitments.

### Project Type A: Paid Marketplace Theme Customization
In this engagement model, the merchant purchases or uses an existing marketplace theme (such as Theme Saji, Theme Basel, or Theme Elegance). 
- Source Code Access: The developer does not have access to the original theme author's private source code or GitHub repository.
- Execution Environment: Customization runs inside the live merchant dashboard via the Theme Visual Customizer, theme settings, and supported Custom CSS and JavaScript code injection panels.
- Account Prerequisites: Salla Pro or Special subscription, an active custom domain, and a staff account with "Store Design" permissions.
- Technical Objective: Align typography, colors, layout spacing, mobile viewports, and custom client scripts with the client design without breaking core platform components.

### Project Type B: Bespoke Salla Theme Engineering
In this engagement model, the developer engineers an original theme from scratch or extends the official starter theme (Theme Raed).
- Source Code Access: Full local access to template files, manifest configuration, and build toolchains.
- Execution Environment: Salla Partners Portal, Salla CLI (`salla theme preview`), and GitHub repository synchronization.
- Account Prerequisites: Registered Salla Partners account, linked GitHub application, and an assigned Salla Demo Store.
- Technical Objective: Authoring `twilight.json`, custom homepage block schemas, layout templates, asset bundling, and marketplace publishing.

Mixing these two types causes severe operational failure. When a job post requests customizing an existing paid theme, the developer must never assume repository access or build a theme from scratch unless the client explicitly commissions a Type B project.

---

## 2. Platform Architecture: Twilight React vs. Legacy Twilight Twig

As of late 2026, Salla's theme architecture operates across two generations:

### Twilight React Architecture (Current Generation)
- Core Framework: React components and file-system routes placed under the `app/` directory.
- Build Toolchain: Vite replaces Webpack for local compilation and hot asset reloading.
- Manifest: Modern `twilight.json` defining React block schemas and theme settings.
- Metadata and SEO: Handled via native platform `jsonLd` utilities and route meta exports.

### Twilight Twig Architecture (Legacy Generation)
- Core Framework: Twig templates placed under `src/views/layouts/` and `src/views/pages/`.
- Build Toolchain: Webpack 5 with PostCSS, Sass, and Tailwind CSS compiling into `public/app.css` and `public/app.js`.
- Manifest: Legacy `twilight.json` mapping dot-notation component paths (`home.component-name`) to Twig templates.
- Metadata and SEO: Rendered via Twig layout blocks and custom script tags.

Every theme project must execute an engine detection pass prior to modifications. Applying Twig patches to a Twilight React theme, or expecting Vite configurations in a legacy Twig theme, breaks the project build immediately.

---

## 3. Account Eligibility and Pre-Flight Gates

Before initiating Type A code customization, the following prerequisites must be physically verified:

1. Subscription Plan Gate: Confirm the store is on Salla Pro (سلة برو) or Salla Special (سلة سبيشل). Salla Basic accounts do not support custom CSS or JavaScript injection.
2. Custom Domain Gate: Verify that a valid custom domain is connected and active with SSL certificates provisioned.
3. Permission Gate: Confirm the client has granted staff access with explicit "Store Design" (تصميم المتجر) authority.
4. Baseline Theme Snapshot: Record full backups of any existing custom CSS, JavaScript, and theme settings before applying changes.

---

## 4. Product Catalog Ingestion Protocol

Importing 100 products via Salla API (`POST /admin/v2/products`) or Excel import requires strict adherence to Salla operational invariants:

### Critical Salla Invariants
- Product Visibility: Newly created products remain hidden in the storefront until at least one valid image is attached.
- Inventory State: Products default to out-of-stock unless explicit inventory quantities are declared.
- Immutability of Product Type: The product type (physical, digital, service) cannot be altered once created.
- Pricing Payload Fields: Salla API expects `price` for the base price and `sale_price` for promotional pricing. Field names like `regular_price` apply to SKU read responses, not creation payloads.
- Tax Configuration: Do not hardcode VAT calculations into the import script. Salla maintains platform-level tax settings. The import script must submit net or gross prices in accordance with the store tax profile.

### The Five-Product Pilot Checkpoint
Never execute a 100-product batch import directly. Always import five representative products covering all variant types (simple products, multi-attribute color/size products, promotional sale items). Verify prices, images, stock quantities, and category taxonomy in the live store. Only after the five products pass inspection should the remaining 95 products be imported.

---

## 5. Tracking Pixels, CAPI, and Deduplication Standards

E-commerce conversion tracking across Meta, Snapchat, and TikTok must be isolated into browser and server tracking layers:

### Native Platform Integrations
Prefer Salla native app store integrations for Meta Conversions API (CAPI), Snapchat Conversions API, and TikTok Conversions API. Native apps dispatch server-side events directly from Salla cloud infrastructure upon order placement, bypassing ad-blockers and browser privacy restrictions.

### Client-Side Validation and Deduplication
When client-side pixels are active alongside server-side CAPI:
- Deduplication Keys: Verify that browser and server events pass identical `event_id` parameters so advertising platforms discard duplicate counts.
- Currency and Value: Verify that purchase value matches checkout totals and currency matches ISO standards (`SAR`).
- Thank-You Page Refresh Guard: Test that refreshing the order confirmation page does not dispatch duplicate purchase events.
- Event Listener Cleanup: When binding custom client scripts to Salla cart events, always register cleanup handlers using `salla.cart.event.offItemAdded()` to prevent memory leaks and repeated callbacks.

---

## 6. Technical SEO Invariant Process

Do not inject duplicate Schema.org tags into themes without inspecting existing platform output. Modern Salla themes natively output canonical links, Open Graph tags, and structured data.

### SEO Verification Steps
1. Structured Data Audit: Inspect storefront source using Google Rich Results Test to evaluate existing `Product`, `Offer`, and `BreadcrumbList` microdata. Only supply missing schema fields.
2. Heading Structure: Ensure single `h1` semantic tags on category and product templates.
3. Metadata Integrity: Enforce unique page titles and meta descriptions per product.
4. Indexing Safeguards: Verify that `robots.txt` does not block Googlebot and that `sitemap.xml` includes all active product and category URLs.

---

## 7. Twelve-Point Mandatory Acceptance Checklist

A Salla project is never marked complete until all twelve gates pass on the actual merchant storefront:

1. Storefront Rendering: Homepage, category pages, product pages, cart, and search templates render without broken layouts.
2. Responsive Fidelity: Viewports at 375px, 768px, 1024px, and 1440px match the provided designs.
3. RTL Layout: Arabic typography, menu alignments, margins, and directional icons display in proper right-to-left orientation.
4. Catalog Reconciliation: All 100 products and their associated variants are verified present in the catalog.
5. Inventory Accuracy: Stock quantities and out-of-stock behaviors behave correctly on the product detail page.
6. Cart Interactions: Item addition, item removal, quantity updates, and variant switching update totals cleanly.
7. Checkout Path: The path to Salla checkout executes without JavaScript console errors.
8. Pixel Attribution: Meta, Snapchat, and TikTok events fire with valid product IDs and currency parameters.
9. Event Deduplication: Purchase conversions do not double-fire upon order page refresh.
10. SEO Verification: Canonical URLs, meta tags, and structured data pass validation without duplicate tags.
11. Live Store Verification: All deliverables are verified on the merchant's live URL, not local files or draft previews.
12. Client Handover: Delivery package includes a change log, backup files, configuration guide, and rollback notes.
