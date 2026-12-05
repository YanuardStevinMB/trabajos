const $ = (id) => document.getElementById(id);
const crop = $('crop');
const input = $('imageInput');
const preview = $('preview');
const dropContent = $('dropContent');
const dropzone = $('dropzone');
const filename = $('filename');
const form = $('analysisForm');
const button = $('submitButton');
const message = $('formMessage');

const cropNames = {cafe:'Café',yuca:'Yuca',banano:'Banano',platano:'Plátano',aguacate:'Aguacate'};

async function loadCrops(){
  const response = await fetch('/api/crops');
  const data = await response.json();
  crop.innerHTML = data.map(c => `<option value="${c.code}">${c.name}</option>`).join('');
}

function handleFile(file){
  if(!file) return;
  filename.textContent = `${file.name} · ${(file.size/1024/1024).toFixed(2)} MB`;
  const url = URL.createObjectURL(file);
  preview.src = url;
  preview.hidden = false;
  dropContent.hidden = true;
}
input.addEventListener('change', () => handleFile(input.files[0]));
['dragenter','dragover'].forEach(evt => dropzone.addEventListener(evt, e => {e.preventDefault(); dropzone.classList.add('drag');}));
['dragleave','drop'].forEach(evt => dropzone.addEventListener(evt, e => {e.preventDefault(); dropzone.classList.remove('drag');}));
dropzone.addEventListener('drop', e => { if(e.dataTransfer.files.length){ input.files = e.dataTransfer.files; handleFile(input.files[0]); } });
dropzone.addEventListener('keydown', e => { if(e.key==='Enter'||e.key===' '){ e.preventDefault(); input.click(); } });

function statusClass(status){
  return status==='SALUDABLE'?'healthy':status==='OBSERVACION'?'observation':status==='POSIBLE_AFECTACION'?'affected':'neutral';
}
function statusText(status){
  return status==='SALUDABLE'?'Saludable':status==='OBSERVACION'?'En observación':status==='POSIBLE_AFECTACION'?'Posible afectación':'Sin análisis';
}
function renderResult(data){
  $('emptyResult').hidden = true;
  $('resultContent').hidden = false;
  const badge = $('resultStatus');
  badge.className = `status ${statusClass(data.status)}`;
  badge.textContent = statusText(data.status);
  $('healthScore').textContent = Math.round(data.health_score);
  $('resultLabel').textContent = data.label;
  $('confidence').textContent = `${data.confidence}%`;
  $('greenRatio').textContent = `${data.green_ratio}%`;
  $('yellowRatio').textContent = `${data.yellow_ratio}%`;
  $('brownRatio').textContent = `${data.brown_ratio}%`;
  $('darkRatio').textContent = `${data.dark_ratio}%`;
  $('symptoms').innerHTML = data.symptoms.map(s => `<li>${s}</li>`).join('');
  $('recommendation').textContent = data.recommendation;
  const ring = document.querySelector('.score-ring');
  const deg = Math.max(0,Math.min(100,data.health_score));
  ring.style.background = `conic-gradient(var(--green) 0 ${deg}%, #e5ebe6 ${deg}% 100%)`;
}

async function loadStats(){
  const data = await (await fetch('/api/stats')).json();
  $('statTotal').textContent = data.total;
  $('statHealthy').textContent = data.healthy;
  $('statObservation').textContent = data.observation;
  $('statAffected').textContent = data.affected;
}

async function loadHistory(){
  const rows = await (await fetch('/api/analyses?limit=12')).json();
  const body = $('historyBody');
  if(!rows.length){ body.innerHTML = '<tr><td colspan="5" class="empty-table">Aún no hay análisis registrados.</td></tr>'; return; }
  body.innerHTML = rows.map(r => `<tr>
    <td>${new Date(r.created_at+'Z').toLocaleString('es-CO',{dateStyle:'short',timeStyle:'short'})}</td>
    <td>${cropNames[r.crop]||r.crop}</td><td>${r.filename}</td>
    <td><span class="tag ${r.status}">${statusText(r.status)}</span></td><td><strong>${r.health_score}</strong>/100</td>
  </tr>`).join('');
}

form.addEventListener('submit', async e => {
  e.preventDefault();
  message.textContent = '';
  if(!input.files[0]){ message.textContent='Selecciona una imagen antes de continuar.'; return; }
  button.disabled = true; button.textContent='Analizando...';
  const data = new FormData(); data.append('crop',crop.value); data.append('image',input.files[0]);
  try{
    const response = await fetch('/api/analyses',{method:'POST',body:data});
    const payload = await response.json();
    if(!response.ok) throw new Error(payload.detail || 'No fue posible analizar la imagen.');
    renderResult(payload); await Promise.all([loadStats(),loadHistory()]);
  }catch(err){ message.textContent = err.message; }
  finally{ button.disabled=false; button.textContent='Analizar imagen'; }
});
$('refreshButton').addEventListener('click', () => Promise.all([loadStats(),loadHistory()]));
Promise.all([loadCrops(),loadStats(),loadHistory()]).catch(() => { message.textContent='No fue posible cargar los datos iniciales.'; });
