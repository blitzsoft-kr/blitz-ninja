/**
 * Drag-and-drop Media Asset Widget (single file)
 * Uses event delegation for dynamic elements
 */

(function() {
  const state = new WeakMap();

  function getState(container) {
    if (!state.has(container)) {
      const input = container.querySelector('input[type="hidden"]');
      const assetId = input && input.value ? parseInt(input.value) : null;
      const imageUrl = container.dataset.imageUrl || null;
      state.set(container, { assetId, imageUrl });
    }
    return state.get(container);
  }

  function getCsrfToken() {
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
      const [name, value] = cookie.trim().split('=');
      if (name === 'csrftoken') return value;
    }
    return '';
  }

  function renderPreview(container, imageUrl = null) {
    const preview = container.querySelector('.dropzone-preview');
    const input = container.querySelector('input[type="hidden"]');
    const s = getState(container);

    preview.innerHTML = '';
    if (s.assetId) {
      const item = document.createElement('div');
      item.className = 'dropzone-item';
      if (s.imageUrl || imageUrl) {
        s.imageUrl = s.imageUrl || imageUrl;
        item.innerHTML = `
          <img src="${s.imageUrl}" class="dropzone-thumb" alt="">
          <span class="dropzone-item-id">#${s.assetId}</span>
          <button type="button" class="dropzone-remove">&times;</button>
        `;
      } else {
        item.innerHTML = `
          <span class="dropzone-item-id">Asset #${s.assetId}</span>
          <button type="button" class="dropzone-remove">&times;</button>
        `;
      }
      preview.appendChild(item);
    }
    input.value = s.assetId || '';
  }

  async function uploadFile(container, file) {
    if (!file || !file.type.startsWith('image/')) {
      alert('Please select an image file');
      return;
    }

    const dropzone = container.querySelector('.dropzone');
    const category = container.dataset.category || 'general';
    const ext = file.name.split('.').pop().toLowerCase();
    const csrfToken = getCsrfToken();
    const s = getState(container);

    dropzone.classList.add('uploading');
    dropzone.querySelector('.dropzone-text').textContent = 'Uploading...';

    try {
      const presignRes = await fetch('/api/media/presign/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        credentials: 'include',
        body: JSON.stringify({ extension: ext, category: category }),
      });

      if (!presignRes.ok) throw new Error('Failed to get upload URL');
      const { upload_url, asset_id } = await presignRes.json();

      const uploadRes = await fetch(upload_url, {
        method: 'PUT',
        headers: { 'Content-Type': file.type },
        body: file,
      });

      if (!uploadRes.ok) throw new Error('Upload failed');

      const confirmRes = await fetch(`/api/media/upload-complete/${asset_id}/`, {
        method: 'POST',
        headers: { 'X-CSRFToken': csrfToken },
        credentials: 'include',
      });

      if (!confirmRes.ok) throw new Error('Confirmation failed');
      const { url } = await confirmRes.json();

      s.assetId = asset_id;
      s.imageUrl = url;
      renderPreview(container);

    } catch (e) {
      alert('Upload failed: ' + e.message);
    } finally {
      dropzone.classList.remove('uploading');
      dropzone.querySelector('.dropzone-text').textContent = 'Drop image here or click to select';
    }
  }

  // Event delegation for clicks
  document.addEventListener('click', (e) => {
    const dropzone = e.target.closest('.media-dropzone .dropzone');
    if (dropzone) {
      const container = dropzone.closest('.media-dropzone');
      const fileInput = container.querySelector('input[type="file"]');
      fileInput.click();
      return;
    }

    const removeBtn = e.target.closest('.dropzone-remove');
    if (removeBtn) {
      const container = removeBtn.closest('.media-dropzone');
      const s = getState(container);
      s.assetId = null;
      renderPreview(container);
      return;
    }
  });

  // Event delegation for file input change
  document.addEventListener('change', (e) => {
    if (e.target.matches('.media-dropzone input[type="file"]')) {
      const container = e.target.closest('.media-dropzone');
      const file = e.target.files[0];
      if (file) uploadFile(container, file);
      e.target.value = '';
    }
  });

  // Event delegation for drag and drop
  document.addEventListener('dragover', (e) => {
    const dropzone = e.target.closest('.media-dropzone .dropzone');
    if (dropzone) {
      e.preventDefault();
      dropzone.classList.add('dragover');
    }
  });

  document.addEventListener('dragleave', (e) => {
    const dropzone = e.target.closest('.media-dropzone .dropzone');
    if (dropzone) {
      dropzone.classList.remove('dragover');
    }
  });

  document.addEventListener('drop', (e) => {
    const dropzone = e.target.closest('.media-dropzone .dropzone');
    if (dropzone) {
      e.preventDefault();
      dropzone.classList.remove('dragover');
      const container = dropzone.closest('.media-dropzone');
      const file = e.dataTransfer.files[0];
      if (file) uploadFile(container, file);
    }
  });

  // Initialize existing dropzones on page load
  function initExisting() {
    document.querySelectorAll('.media-dropzone').forEach(renderPreview);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initExisting);
  } else {
    initExisting();
  }
})();
