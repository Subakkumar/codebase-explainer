// ── Tabs ───────────────────────────────────────────────
document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-pane').forEach(p => p.classList.add('hidden'));
    btn.classList.add('active');
    document.getElementById(btn.dataset.tab + '-tab').classList.remove('hidden');
  });
});

// ── Upload ─────────────────────────────────────────────
const dropZone  = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const selectBtn = document.getElementById('select-btn');

selectBtn.addEventListener('click', () => fileInput.click());

dropZone.addEventListener('dragover', e => {
  e.preventDefault();
  dropZone.classList.add('dragover');
});
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('dragover');
  if (e.dataTransfer.files[0]) handleUpload(e.dataTransfer.files[0]);
});
fileInput.addEventListener('change', e => {
  if (e.target.files[0]) handleUpload(e.target.files[0]);
});

function handleUpload(file) {
  const formData = new FormData();
  formData.append('file', file);
  showLoading();

  fetch('/api/upload', { method: 'POST', body: formData })
    .then(r => r.json())
    .then(data => {
      hideLoading();
      if (data.error) { showError(data.error); return; }
      window.location.href = '/explanation/' + data.id;
    })
    .catch(err => { hideLoading(); showError(err.message); });
}

// ── GitHub ─────────────────────────────────────────────
document.getElementById('analyze-btn').addEventListener('click', () => {
  const url = document.getElementById('github-url').value.trim();
  if (!url) { alert('Please enter a GitHub URL'); return; }
  showLoading();

  fetch('/api/github', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ repo_url: url })
  })
    .then(r => r.json())
    .then(data => {
      hideLoading();
      if (data.error) { showError(data.error); return; }
      window.location.href = '/explanation/' + data.id;
    })
    .catch(err => { hideLoading(); showError(err.message); });
});

// ── UI Helpers ─────────────────────────────────────────
function showLoading() {
  document.getElementById('loading').classList.remove('hidden');
  document.getElementById('results').classList.add('hidden');
  document.querySelector('.input-card').style.opacity = '.5';
  document.querySelector('.input-card').style.pointerEvents = 'none';
}

function hideLoading() {
  document.getElementById('loading').classList.add('hidden');
  document.querySelector('.input-card').style.opacity = '1';
  document.querySelector('.input-card').style.pointerEvents = '';
}

function showError(msg) {
  document.getElementById('results').classList.remove('hidden');
  document.getElementById('results').innerHTML =
    `<div class="card" style="border-color:#f85149;color:#f85149;padding:1.5rem">
       ⚠ Error: ${msg}
     </div>`;
}