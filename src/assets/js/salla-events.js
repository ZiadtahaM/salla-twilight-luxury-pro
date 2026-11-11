/**
 * Salla Twilight Frontend Event Integrations
 * Attaches to Salla Twilight JavaScript SDK events on the storefront.
 */

let onItemAddedHandler = null;

function setupSallaCartListeners() {
  if (typeof salla === 'undefined' || !salla.cart || !salla.cart.event) {
    console.warn('Salla Twilight SDK is not loaded. Operating in offline/fallback mode.');
    return;
  }

  // Teardown previous listener if attached to avoid memory leaks and duplicate triggers
  if (onItemAddedHandler && typeof salla.cart.event.offItemAdded === 'function') {
    salla.cart.event.offItemAdded(onItemAddedHandler);
  }

  onItemAddedHandler = (response) => {
    console.log('[Salla Event] Item added to cart:', response);
    // Refresh cart summary counter and trigger custom luxury drawer
    const toast = document.getElementById('toast');
    if (toast) {
      toast.classList.remove('opacity-0', 'pointer-events-none');
      setTimeout(() => toast.classList.add('opacity-0', 'pointer-events-none'), 3000);
    }
  };

  salla.cart.event.onItemAdded(onItemAddedHandler);

  // 2. Listen for Item Removed events
  salla.cart.event.onItemRemoved((response) => {
    console.log('[Salla Event] Item removed from cart:', response);
  });

  // 3. Listen for Customer Wishlist updates
  salla.wishlist.event.onAdded((response) => {
    console.log('[Salla Event] Added to wishlist:', response);
  });
}

document.addEventListener('DOMContentLoaded', () => {
  setupSallaCartListeners();
});
