async function loadMeta() {
  const [mapsRes, metaRes] = await Promise.all([
    fetch('/api/maps'),
    fetch('/api/meta')
  ]);
  const maps = await mapsRes.json();
  const meta = await metaRes.json();

  const mapSel = document.getElementById('filter-map');
  const siteSel = document.getElementById('filter-site');

  mapSel.innerHTML = '<option value="">All maps</option>';
  maps.forEach((m) => {
    const opt = document.createElement('option');
    opt.value = m.name;
    opt.textContent = m.name;
    mapSel.appendChild(opt);
  });

  siteSel.innerHTML = '<option value="">All sites</option>';
  meta.sites.forEach((s) => {
    const opt = document.createElement('option');
    opt.value = s.name;
    opt.textContent = `${s.map} - ${s.name}`;
    siteSel.appendChild(opt);
  });
}

function esc(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;');
}

function renderImages(images, fallbackLabel) {
  const usable = (images || []).filter((img) => img && img.href);
  if (!usable.length) return '';
  return `
    <div class="image-row">
      ${usable.map((img) => `
        <figure class="image-card">
          <img class="site-thumb" data-full-image="${esc(img.href)}" src="${esc(img.href)}" alt="${esc(img.label || fallbackLabel)}" loading="lazy" />
          <figcaption>${esc(img.label || fallbackLabel || 'Map image')}</figcaption>
        </figure>
      `).join('')}
    </div>
  `;
}

function renderStrategies(items) {
  const root = document.getElementById('results');
  if (!items.length) {
    root.innerHTML = '<p>No strategies found.</p>';
    return;
  }

  root.innerHTML = items.map((item) => {
    const sources = item.sources
      .map((s) => `<li><a href="${esc(s.url)}" target="_blank" rel="noreferrer">${esc(s.title)}</a> <span class="meta">(${esc(s.source_type)})</span></li>`)
      .join('');
    const plans = (item.operator_plans || [])
      .map((p) => `<li><strong>${esc(p.operator)}</strong> -> ${esc(p.position)}: ${esc(p.responsibility)}</li>`)
      .join('');

    return `
      <article class="card">
        <h3>${esc(item.title)}</h3>
        <div class="meta">${esc(item.map)} | ${esc(item.site || 'No site')} | ${esc(item.side)} | Patch ${esc(item.patch_version || 'n/a')}</div>
        <div class="meta">Confidence: ${item.confidence_score == null ? 'n/a' : esc(Number(item.confidence_score).toFixed(2))} | Last verified: ${esc(item.last_verified_date || 'n/a')}</div>
        ${renderImages(item.map_floor_images, `${item.map} floor`)}
        ${renderImages(item.site_images, `${item.site || item.map} site`)}
        <p><strong>Objective:</strong> ${esc(item.objective)}</p>
        <p><strong>Setup:</strong> ${esc(item.setup)}</p>
        <p><strong>Execution:</strong> ${esc(item.execution)}</p>
        ${item.adaptation ? `<p><strong>Adaptation:</strong> ${esc(item.adaptation)}</p>` : ''}
        <div class="chips">
          ${(item.operators || []).map((o) => `<span class="chip">${esc(o)}</span>`).join('')}
          ${(item.tags || []).map((t) => `<span class="chip">#${esc(t)}</span>`).join('')}
        </div>
        ${plans ? `<ul class="op-plan">${plans}</ul>` : ''}
        <div class="notes-block">
          <label>Site Notes</label>
          <textarea class="strat-note-input" data-strategy-id="${item.id}" placeholder="Write your strat notes, lineup reminders, and callouts...">${esc(item.note || '')}</textarea>
          <button type="button" class="save-note-btn" data-strategy-id="${item.id}">Save Notes</button>
          <div class="meta">Last note update: ${esc(item.note_updated_at || 'never')}</div>
        </div>
        ${sources ? `<ul>${sources}</ul>` : ''}
      </article>
    `;
  }).join('');
}

async function fetchStrategies() {
  const params = new URLSearchParams();
  const map = document.getElementById('filter-map').value;
  const site = document.getElementById('filter-site').value;
  const side = document.getElementById('filter-side').value;
  const tag = document.getElementById('filter-tag').value.trim();
  const minConfidence = document.getElementById('filter-min-confidence').value;
  const verifiedAfter = document.getElementById('filter-verified-after').value;
  const verifiedOnly = document.getElementById('filter-verified-only').checked;
  const sort = document.getElementById('filter-sort').value;
  const staleDays = document.getElementById('filter-stale-days').value;

  if (map) params.set('map', map);
  if (site) params.set('site', site);
  if (side) params.set('side', side);
  if (tag) params.set('tag', tag);
  if (minConfidence) params.set('min_confidence', minConfidence);
  if (verifiedAfter) params.set('verified_after', verifiedAfter);
  if (verifiedOnly) params.set('verified_only', '1');
  if (sort) params.set('sort', sort);
  if (staleDays) params.set('stale_days', staleDays);

  const res = await fetch(`/api/strategies?${params.toString()}`);
  const data = await res.json();
  renderStrategies(data);
}

function toList(raw) {
  return raw
    .split(',')
    .map((v) => v.trim())
    .filter(Boolean);
}

async function createStrategy(event) {
  event.preventDefault();
  const form = event.target;
  const fd = new FormData(form);

  const sourceTitle = fd.get('source_title')?.trim();
  const sourceUrl = fd.get('source_url')?.trim();

  const payload = {
    title: fd.get('title').trim(),
    map: fd.get('map').trim(),
    site: fd.get('site').trim(),
    side: fd.get('side'),
    patch_version: fd.get('patch_version').trim(),
    confidence_score: fd.get('confidence_score') ? Number(fd.get('confidence_score')) : null,
    last_verified_date: fd.get('last_verified_date') || null,
    objective: fd.get('objective').trim(),
    setup: fd.get('setup').trim(),
    execution: fd.get('execution').trim(),
    adaptation: fd.get('adaptation').trim(),
    operators: toList(fd.get('operators') || ''),
    tags: toList(fd.get('tags') || ''),
    sources: sourceTitle && sourceUrl
      ? [{ source_type: 'notes', title: sourceTitle, url: sourceUrl, verified: 0 }]
      : [],
    map_floor_images: [],
    site_images: []
  };

  const mapFloorImageUrl = fd.get('map_floor_image_url')?.trim();
  const mapFloorImagePath = fd.get('map_floor_image_path')?.trim();
  const mapFloorKey = fd.get('map_floor_key')?.trim();
  if ((mapFloorImageUrl || mapFloorImagePath) && mapFloorKey) {
    payload.map_floor_images.push({
      floor: mapFloorKey,
      label: fd.get('map_floor_label')?.trim() || null,
      image_url: mapFloorImageUrl || null,
      image_path: mapFloorImagePath || null
    });
  }

  const siteImageUrl = fd.get('site_image_url')?.trim();
  const siteImagePath = fd.get('site_image_path')?.trim();
  if (siteImageUrl || siteImagePath) {
    payload.site_images.push({
      label: fd.get('site_image_label')?.trim() || null,
      image_url: siteImageUrl || null,
      image_path: siteImagePath || null
    });
  }

  const status = document.getElementById('form-status');
  status.textContent = 'Saving...';

  const res = await fetch('/api/strategies', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });

  if (!res.ok) {
    const err = await res.json();
    status.textContent = `Error: ${err.error || 'unknown error'}`;
    return;
  }

  status.textContent = 'Saved.';
  form.reset();
  await loadMeta();
  await fetchStrategies();
}

async function saveNote(strategyId) {
  const input = document.querySelector(`.strat-note-input[data-strategy-id="${strategyId}"]`);
  if (!input) return;
  const note = input.value;

  const res = await fetch('/api/strategy-notes', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ strategy_id: Number(strategyId), note })
  });

  if (!res.ok) {
    return;
  }
  await fetchStrategies();
}

let modalScale = 1;
let modalX = 0;
let modalY = 0;

function applyModalTransform() {
  const img = document.getElementById('modal-image');
  if (!img) return;
  img.style.transform = `translate(${modalX}px, ${modalY}px) scale(${modalScale})`;
}

function openImageModal(src) {
  const modal = document.getElementById('image-modal');
  const img = document.getElementById('modal-image');
  if (!modal || !img || !src) return;
  modalScale = 1;
  modalX = 0;
  modalY = 0;
  img.src = src;
  applyModalTransform();
  modal.classList.remove('hidden');
}

function closeImageModal() {
  const modal = document.getElementById('image-modal');
  if (!modal) return;
  modal.classList.add('hidden');
}

window.addEventListener('DOMContentLoaded', async () => {
  await loadMeta();
  await fetchStrategies();
  document.getElementById('refresh').addEventListener('click', fetchStrategies);
  document.getElementById('create-form').addEventListener('submit', createStrategy);
  document.getElementById('results').addEventListener('click', async (event) => {
    const noteBtn = event.target.closest('.save-note-btn');
    if (noteBtn) {
      await saveNote(noteBtn.dataset.strategyId);
      return;
    }
    const img = event.target.closest('.site-thumb');
    if (img) {
      openImageModal(img.dataset.fullImage);
    }
  });

  const modal = document.getElementById('image-modal');
  const closeBtn = document.getElementById('image-modal-close');
  const zoomIn = document.getElementById('image-zoom-in');
  const zoomOut = document.getElementById('image-zoom-out');
  const reset = document.getElementById('image-zoom-reset');
  const panUp = document.getElementById('image-pan-up');
  const panDown = document.getElementById('image-pan-down');
  const panLeft = document.getElementById('image-pan-left');
  const panRight = document.getElementById('image-pan-right');

  closeBtn.addEventListener('click', closeImageModal);
  modal.addEventListener('click', (e) => {
    if (e.target === modal) closeImageModal();
  });
  zoomIn.addEventListener('click', () => {
    modalScale = Math.min(4, modalScale + 0.2);
    applyModalTransform();
  });
  zoomOut.addEventListener('click', () => {
    modalScale = Math.max(0.4, modalScale - 0.2);
    applyModalTransform();
  });
  reset.addEventListener('click', () => {
    modalScale = 1;
    modalX = 0;
    modalY = 0;
    applyModalTransform();
  });
  panUp.addEventListener('click', () => { modalY -= 25; applyModalTransform(); });
  panDown.addEventListener('click', () => { modalY += 25; applyModalTransform(); });
  panLeft.addEventListener('click', () => { modalX -= 25; applyModalTransform(); });
  panRight.addEventListener('click', () => { modalX += 25; applyModalTransform(); });

  document.querySelectorAll('.preset-btn').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const preset = btn.dataset.preset;
      const verifiedOnly = document.getElementById('filter-verified-only');
      const sort = document.getElementById('filter-sort');
      const minConfidence = document.getElementById('filter-min-confidence');
      const verifiedAfter = document.getElementById('filter-verified-after');
      const staleDays = document.getElementById('filter-stale-days');

      if (preset === 'best-verified') {
        verifiedOnly.checked = true;
        sort.value = 'confidence_desc';
        minConfidence.value = '0.7';
        verifiedAfter.value = '';
        staleDays.value = '';
      } else if (preset === 'recently-verified') {
        verifiedOnly.checked = true;
        sort.value = 'verified_desc';
        minConfidence.value = '';
        verifiedAfter.value = '';
        staleDays.value = '';
      } else if (preset === 'needs-reverify') {
        verifiedOnly.checked = false;
        sort.value = 'updated_asc';
        minConfidence.value = '';
        verifiedAfter.value = '';
        staleDays.value = '30';
      }
      await fetchStrategies();
    });
  });
});
