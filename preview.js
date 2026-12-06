'use strict';
// Local-only notice. No network requests, storage, analytics or feature toggles.
if (['localhost', '127.0.0.1', '::1', '[::1]'].includes(window.location.hostname)) {
  document.querySelectorAll('[data-preview-notice]').forEach(function (notice) {
    notice.hidden = false;
  });
}
