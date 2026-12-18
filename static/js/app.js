/* ShopSmart frontend: add-to-cart, qty steppers, toasts, reveal motion. */
(function () {
  'use strict';

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function getCookie(name) {
    const match = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
    return match ? decodeURIComponent(match[1]) : null;
  }

  function getCsrfToken() {
    const input = document.querySelector('#csrf-holder input[name="csrfmiddlewaretoken"]');
    return (input && input.value) || getCookie('csrftoken') || '';
  }

  function icon(id) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('class', 'icon');
    svg.setAttribute('aria-hidden', 'true');
    const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
    use.setAttribute('href', '#' + id);
    svg.appendChild(use);
    return svg;
  }

  function toast(message, type) {
    const region = document.getElementById('toast-region');
    if (!region) return;
    const el = document.createElement('div');
    el.className = 'toast toast-' + (type || 'info');
    el.setAttribute('role', type === 'error' ? 'alert' : 'status');
    el.appendChild(icon(type === 'error' ? 'i-x' : 'i-check'));
    const span = document.createElement('span');
    span.textContent = message;
    el.appendChild(span);
    region.appendChild(el);
    setTimeout(function () {
      el.classList.add('is-leaving');
      setTimeout(function () { el.remove(); }, 240);
    }, 3600);
  }

  function updateCartBadge(count) {
    const el = document.getElementById('cart-count');
    if (!el) return;
    el.textContent = String(count);
    el.classList.add('is-bumped');
    setTimeout(function () { el.classList.remove('is-bumped'); }, 220);
  }

  async function addToCart(productId, quantity, button) {
    if (button) button.classList.add('is-loading');
    try {
      const res = await fetch(window.SHOP_CONFIG.addToCartUrl, {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCsrfToken()
        },
        body: JSON.stringify({ product_id: Number(productId), quantity: Number(quantity) })
      });

      if (res.status === 401) {
        const next = encodeURIComponent(window.location.pathname + window.location.search);
        window.location.href = window.SHOP_CONFIG.loginUrl + '?next=' + next;
        return;
      }

      const data = await res.json().catch(function () { return {}; });
      if (!res.ok || !data.ok) {
        toast(data.message || 'Could not add this item to your cart.', 'error');
        return;
      }

      updateCartBadge(data.cart_count);
      toast(data.message || 'Added to cart.', 'success');
      if (button) {
        button.classList.add('is-added');
        setTimeout(function () { button.classList.remove('is-added'); }, 1400);
      }
    } catch (err) {
      toast('Network error. Please check your connection and try again.', 'error');
    } finally {
      if (button) button.classList.remove('is-loading');
    }
  }

  function initReveal() {
    const els = document.querySelectorAll('.reveal');
    if (!els.length) return;
    if (reduceMotion || !('IntersectionObserver' in window)) {
      els.forEach(function (el) { el.classList.add('is-visible'); });
      return;
    }
    const observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
    els.forEach(function (el) { observer.observe(el); });
  }

  function initSteppers() {
    document.querySelectorAll('[data-qty-stepper]').forEach(function (stepper) {
      const input = stepper.querySelector('input[type="number"]');
      if (!input) return;
      const min = Number(input.min || 1);
      const max = Number(input.max || 99);

      function clamp(value) {
        if (!Number.isFinite(value)) return min;
        return Math.min(max, Math.max(min, Math.trunc(value)));
      }
      function sync() {
        const buttons = stepper.querySelectorAll('[data-qty-step]');
        buttons.forEach(function (btn) {
          const step = Number(btn.getAttribute('data-qty-step'));
          btn.disabled = (step < 0 && Number(input.value) <= min) || (step > 0 && Number(input.value) >= max);
        });
      }

      stepper.addEventListener('click', function (event) {
        const btn = event.target.closest('[data-qty-step]');
        if (!btn) return;
        input.value = clamp(Number(input.value) + Number(btn.getAttribute('data-qty-step')));
        sync();
      });
      input.addEventListener('change', function () {
        input.value = clamp(Number(input.value));
        sync();
      });
      sync();
    });
  }

  function initAddButtons() {
    document.querySelectorAll('[data-add-to-cart]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        const productId = btn.getAttribute('data-add-to-cart');
        const qtyInputId = btn.getAttribute('data-quantity-input');
        let quantity = 1;
        if (qtyInputId) {
          const input = document.getElementById(qtyInputId);
          quantity = Math.max(1, Number(input && input.value) || 1);
        } else {
          quantity = Math.max(1, Number(btn.getAttribute('data-quantity')) || 1);
        }
        addToCart(productId, quantity, btn);
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initReveal();
    initSteppers();
    initAddButtons();

    document.querySelectorAll('[data-auto-submit]').forEach(function (select) {
      select.addEventListener('change', function () { select.form.submit(); });
    });

    document.querySelectorAll('[data-submit-once]').forEach(function (form) {
      form.addEventListener('submit', function () {
        const btn = form.querySelector('button[type="submit"]');
        if (!btn) return;
        btn.classList.add('is-loading');
        btn.disabled = true;
      });
    });

    /* Hide broken product photos behind the warm media backdrop. */
    document.querySelectorAll('.product-media img').forEach(function (img) {
      img.addEventListener('error', function () { img.parentElement.classList.add('is-broken'); });
    });
  });
})();
