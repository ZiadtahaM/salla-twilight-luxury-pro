# Salla Store Acceptance and Handover Checklist

This document defines the twelve mandatory quality gates required before declaring any Salla store project complete and presenting it for client sign-off.

---

## Gate 1: Storefront Layout and Route Rendering
Every primary route must render without structural defects:
- Homepage: Renders all custom sections without broken containers or missing images.
- Category Pages: Product grids display correct columns, pagination, and sorting controls.
- Product Detail Pages: Product gallery, variant selectors, description tabs, and price displays mount properly.
- Cart and Checkout Routes: Cart drawer or page renders line items, order summary, and checkout redirection cleanly.
- Static and Customer Pages: Contact, about, policy pages, and customer account routes load without 404 errors.

---

## Gate 2: Responsive Viewport Alignment
Storefront layouts must be tested across four standard screen widths:
- Mobile Small (375px): Touch targets at minimum 44x44px. Zero horizontal scroll overflow. Header collapses into an accessible slide drawer.
- Tablet Portrait (768px): Product grids adjust to two or three columns. Navigation remains accessible.
- Desktop Standard (1024px to 1440px): Layout matches the provided design files with correct container max-widths and margins.
- Wide Display (1920px): Full-bleed banners and container bounds stay centered without visual distortion.

---

## Gate 3: Arabic Right-To-Left (RTL) Display
Because Arabic is the primary language for Saudi stores:
- Typography: Arabic font family loads uniformly across headers, buttons, and body copy.
- Layout Direction: The `dir="rtl"` attribute is set on the root element. Floats, flex directions, margins, and paddings flow correctly from right to left.
- Directional Icons: Arrows, carousels, and back buttons point in the correct RTL orientation.
- Forms and Inputs: Text input placeholders, select dropdowns, and form labels align to the right margin.

---

## Gate 4: Catalog Reconciliation (100 Products)
- SKU Inventory: Exactly 100 parent product records are verified present in Salla admin.
- Variant Integrity: All size, color, or material combinations display valid child SKUs.
- Price Accuracy: Regular price (`price`) and promotional price (`sale_price`) match client spec sheets.
- Image Linkage: Every product possesses at least one valid, high-resolution image to prevent Salla from hiding the listing.
- Category Mapping: Products appear in their respective parent and child category listings.

---

## Gate 5: Stock and Inventory Behavior
- In-Stock Items: Products with available inventory show active add-to-cart buttons.
- Low-Stock Triggers: If enabled, low-stock notifications display correct inventory counts.
- Out-of-Stock Behavior: Items with zero stock display out-of-stock badges and disable add-to-cart or switch to backorder if configured.
- Variant Availability: Selecting an out-of-stock variant updates the buy button state dynamically.

---

## Gate 6: Cart Interactions and State
- Add to Cart: Clicking add-to-cart updates item count badge on `<salla-cart-summary>`.
- Quantity Changes: Increasing or decreasing quantities calculates accurate subtotals without page reload.
- Variant Updates: Switching options inside the cart updates line-item attributes.
- Removal: Deleting items prompts confirmation and clears the item from local and server session state.

---

## Gate 7: Checkout Path Integrity
- Checkout Dispatch: Clicking checkout navigates cleanly to Salla native secure checkout domain (`checkout.salla.sa`).
- Cart Payload Transfer: Order summary inside checkout reflects exact quantities and discounts selected on the storefront.
- Console Health: Developer console displays zero unhandled exceptions or failed network requests during checkout redirection.

---

## Gate 8: Pixel Event Attribution
Using browser extensions (Meta Pixel Helper, Snapchat Pixel Helper, TikTok Pixel Diagnostic Tool):
- `PageView`: Fires on every page view.
- `ViewContent`: Fires on product detail pages, passing product ID, product title, value, and currency (`SAR`).
- `AddToCart`: Fires upon adding an item to the cart, carrying correct product metadata.
- `InitiateCheckout`: Fires upon entering checkout.

---

## Gate 9: Purchase Deduplication and Server Verification
- Server-Side CAPI: Meta, Snapchat, and TikTok Events Manager dashboards receive server-side conversion payloads matching browser events.
- Event ID Matching: Browser and server events carry identical `event_id` strings so platforms deduplicate counts.
- Refresh Guard: Refreshing the order confirmation (thank-you) page does not trigger an additional purchase event or artificially inflate advertising conversion data.

---

## Gate 10: Technical SEO Verification
- Metadata Output: Titles and descriptions are unique across categories and products without truncating prematurely.
- Structured Data Audit: Rich Results Test confirms valid `Product` and `BreadcrumbList` JSON-LD schemas.
- Canonical Verification: Canonical link tags point to preferred permanent URLs.
- Robots and Sitemap: `robots.txt` permits crawling of public storefront routes, and `sitemap.xml` contains active product URLs.

---

## Gate 11: Real Storefront Verification
- Proof of Deployment: All deliverables are verified on the merchant's live URL or active demo store.
- Prohibition: No deliverable is signed off based solely on local development builds, offline HTML files, or Partner Portal listings.

---

## Gate 12: Handover Package and Client Sign-Off
- Change Log: Detailed list of all modified theme settings, custom CSS rules, and injected JavaScript functions.
- Asset Backups: Exported files of all injected custom code and configuration files.
- Access Revocation: Client is guided to safely revoke staff accounts or rotate passwords after project acceptance.
- Rollback Instructions: Clear steps for reverting custom code in case of third-party plugin conflicts.
