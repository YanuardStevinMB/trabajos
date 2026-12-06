const $ = id => document.getElementById(id);
const cropNames={cafe:'Café',yuca:'Yuca',banano:'Banano',platano:'Plátano',aguacate:'Aguacate'};
let currentUser=null, crops=[], plots=[];

const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

async function api(url,options={}){
  const response=await fetch(url,{credentials:'same-origin',...options,headers:{...(options.body instanceof FormData?{}:{'Content-Type':'application/json'}),...(options.headers||{})}});
  let data=null; try{data=await response.json()}catch{data={}};
  if(response.status===401 && !url.includes('/auth/login')){showAuth(); throw new Error(data.detail||'Sesión expirada');}
  if(!response.ok) throw new Error(data.detail||'Ocurrió un error');
  return data;
}

function showAuth(){
  currentUser=null;$('appView').hidden=true;$('authView').hidden=false;
}
async function showApp(user){
  currentUser=user;$('authView').hidden=true;$('appView').hidden=false;
  const initial=(user.name||'U').trim().charAt(0).toUpperCase();
  $('userInitial').textContent=initial;$('profileInitial').textContent=initial;
  $('userName').textContent=user.name;$('userEmail').textContent=user.email;
  $('profileName').textContent=user.name;$('profileEmail').textContent=user.email;
  $('profileDate').textContent=new Date(user.created_at+'Z').toLocaleDateString('es-CO',{year:'numeric',month:'long',day:'numeric'});
  $('welcomeTitle').textContent=`Hola, ${user.name.split(' ')[0]}`;
  await loadCatalogs(); await showScreen('dashboard');
}

document.querySelectorAll('.auth-tab').forEach(btn=>btn.addEventListener('click',()=>{
  document.querySelectorAll('.auth-tab').forEach(x=>x.classList.toggle('active',x===btn));
  $('loginForm').hidden=btn.dataset.authTab!=='login';$('registerForm').hidden=btn.dataset.authTab!=='register';
}));

$('loginForm').addEventListener('submit',async e=>{
  e.preventDefault();$('loginMessage').textContent='';
  try{
    const user=await api('/api/auth/login',{method:'POST',body:JSON.stringify({email:$('loginEmail').value,password:$('loginPassword').value})});
    await showApp(user);
  }catch(err){$('loginMessage').textContent=err.message;}
});
$('registerForm').addEventListener('submit',async e=>{
  e.preventDefault();$('registerMessage').textContent='';
  try{
    const user=await api('/api/auth/register',{method:'POST',body:JSON.stringify({name:$('registerName').value,email:$('registerEmail').value,password:$('registerPassword').value})});
    await showApp(user);
  }catch(err){$('registerMessage').textContent=err.message;}
});
$('logoutButton').addEventListener('click',async()=>{try{await api('/api/auth/logout',{method:'POST'})}catch{} showAuth();});

const screenMeta={
 dashboard:['RESUMEN','Dashboard'],analysis:['ANÁLISIS','Nuevo análisis'],history:['SEGUIMIENTO','Historial'],
 plots:['GESTIÓN','Mis cultivos'],profile:['CUENTA','Mi perfil']
};
async function showScreen(name){
  document.querySelectorAll('.screen').forEach(s=>s.hidden=true);
  document.querySelectorAll('.nav-item').forEach(b=>b.classList.toggle('active',b.dataset.view===name));
  $(name+'Screen').hidden=false;
  $('viewEyebrow').textContent=screenMeta[name][0];$('viewTitle').textContent=screenMeta[name][1];
  if(name==='dashboard') await loadDashboard();
  if(name==='history') await loadHistory();
  if(name==='plots') await loadPlots();
}
document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>showScreen(b.dataset.view)));
document.querySelectorAll('[data-go]').forEach(b=>b.addEventListener('click',()=>showScreen(b.dataset.go)));

async function loadCatalogs(){
  crops=await api('/api/crops');
  const options=crops.map(c=>`<option value="${c.code}">${esc(c.name)}</option>`).join('');
  $('crop').innerHTML=options;$('plotCrop').innerHTML=options;$('historyCrop').innerHTML='<option value="">Todos</option>'+options;
  await loadPlots();
}
async function loadPlots(){
  const selectedPlotId=$('plotSelect').value;
  plots=await api('/api/plots');
  $('plotSelect').innerHTML='<option value="">Sin lote específico</option>'+plots.map(p=>`<option value="${p.id}">${esc(p.name)} · ${esc(cropNames[p.crop]||p.crop)}</option>`).join('');
  if(selectedPlotId && plots.some(p=>String(p.id)===String(selectedPlotId))){
    $('plotSelect').value=selectedPlotId;
  }
  const list=$('plotsList');
  if(!plots.length){list.innerHTML='<p class="empty-copy">Aún no has registrado lotes.</p>';return;}
  list.innerHTML=plots.map(p=>`<div class="plot-item"><div><h3>${esc(p.name)}</h3><p>${esc(cropNames[p.crop]||p.crop)} · ${esc(p.location||'Sin ubicación registrada')}</p></div><div class="plot-kpi"><strong>${p.analysis_count}</strong><span>análisis · prom. ${p.avg_score}</span></div></div>`).join('');
}
$('plotSelect').addEventListener('change',()=>{
  const selected=plots.find(p=>String(p.id)===$('plotSelect').value);
  if(selected)$('crop').value=selected.crop;
});
$('plotForm').addEventListener('submit',async e=>{
  e.preventDefault();$('plotMessage').textContent='';
  try{
    await api('/api/plots',{method:'POST',body:JSON.stringify({name:$('plotName').value,crop:$('plotCrop').value,location:$('plotLocation').value})});
    e.target.reset();$('plotMessage').style.color='#1c6b42';$('plotMessage').textContent='Lote registrado correctamente.';await loadPlots();
  }catch(err){$('plotMessage').style.color='';$('plotMessage').textContent=err.message;}
});

function statusClass(s){return s==='SALUDABLE'?'healthy':s==='OBSERVACION'?'observation':s==='POSIBLE_AFECTACION'?'affected':'neutral'}
function statusText(s){return s==='SALUDABLE'?'Saludable':s==='OBSERVACION'?'En observación':s==='POSIBLE_AFECTACION'?'Posible afectación':'Sin análisis'}

async function loadDashboard(){
  const [stats,history]=await Promise.all([api('/api/stats'),api('/api/analyses?limit=5')]);
  $('statTotal').textContent=stats.total;$('statHealthyPct').textContent=stats.healthy_pct+'%';$('statHealthy').textContent=stats.healthy+' registros';
  $('statObservationPct').textContent=stats.observation_pct+'%';$('statObservation').textContent=stats.observation+' registros';
  $('statAffectedPct').textContent=stats.affected_pct+'%';$('statAffected').textContent=stats.affected+' registros';$('statAverage').textContent=stats.avg_score;
  const chart=$('cropChart');
  if(!stats.crop_counts.length)chart.innerHTML='<p class="empty-copy">Aún no hay datos para graficar.</p>';
  else{
    const max=Math.max(...stats.crop_counts.map(x=>x.count),1);
    chart.innerHTML=stats.crop_counts.map(x=>`<div class="bar-row"><span>${esc(cropNames[x.crop]||x.crop)}</span><div class="bar-track"><div class="bar-fill" style="width:${Math.round(x.count*100/max)}%"></div></div><strong>${x.count}</strong></div>`).join('');
  }
  const recent=$('recentActivity');
  if(!history.length)recent.innerHTML='<p class="empty-copy">Aún no hay análisis registrados.</p>';
  else recent.innerHTML=history.map(r=>`<div class="activity-item"><div><strong>${esc(r.plot_name||cropNames[r.crop]||r.crop)}</strong><span>${new Date(r.created_at+'Z').toLocaleString('es-CO')} · ${statusText(r.status)}</span></div><div class="activity-score">${r.health_score}/100</div></div>`).join('');
}

async function loadHistory(){
  const params=new URLSearchParams({limit:'100'});
  if($('historyCrop').value)params.set('crop',$('historyCrop').value);
  if($('historyStatus').value)params.set('status',$('historyStatus').value);
  const rows=await api('/api/analyses?'+params.toString()),body=$('historyBody');
  if(!rows.length){body.innerHTML='<tr><td colspan="6" class="empty-table">No hay resultados para los filtros seleccionados.</td></tr>';return;}
  body.innerHTML=rows.map(r=>`<tr><td>${new Date(r.created_at+'Z').toLocaleString('es-CO')}</td><td>${esc(r.plot_name||'—')}</td><td>${esc(cropNames[r.crop]||r.crop)}</td><td>${esc(r.filename)}</td><td><span class="tag ${r.status}">${statusText(r.status)}</span></td><td><strong>${r.health_score}</strong>/100</td></tr>`).join('');
}
$('historyCrop').addEventListener('change',loadHistory);$('historyStatus').addEventListener('change',loadHistory);$('refreshButton').addEventListener('click',loadHistory);

const input=$('imageInput'),preview=$('preview'),dropContent=$('dropContent'),dropzone=$('dropzone');
function handleFile(file){if(!file)return;$('filename').textContent=`${file.name} · ${(file.size/1024/1024).toFixed(2)} MB`;preview.src=URL.createObjectURL(file);preview.hidden=false;dropContent.hidden=true}
input.addEventListener('change',()=>handleFile(input.files[0]));
['dragenter','dragover'].forEach(evt=>dropzone.addEventListener(evt,e=>{e.preventDefault();dropzone.classList.add('drag')}));
['dragleave','drop'].forEach(evt=>dropzone.addEventListener(evt,e=>{e.preventDefault();dropzone.classList.remove('drag')}));
dropzone.addEventListener('drop',e=>{if(e.dataTransfer.files.length){input.files=e.dataTransfer.files;handleFile(input.files[0])}});
dropzone.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();input.click()}});

function renderResult(data){
  $('emptyResult').hidden=true;$('resultContent').hidden=false;
  const badge=$('resultStatus');badge.className=`status ${statusClass(data.status)}`;badge.textContent=statusText(data.status);
  $('healthScore').textContent=Math.round(data.health_score);$('resultLabel').textContent=data.label;$('confidence').textContent=data.confidence+'% (heurística)';
  $('greenRatio').textContent=data.green_ratio+'%';$('yellowRatio').textContent=data.yellow_ratio+'%';$('brownRatio').textContent=data.brown_ratio+'%';$('darkRatio').textContent=data.dark_ratio+'%';
  $('symptoms').innerHTML=data.symptoms.map(s=>`<li>${esc(s)}</li>`).join('');$('recommendation').textContent=data.recommendation;
  const deg=Math.max(0,Math.min(100,data.health_score));document.querySelector('.score-ring').style.background=`conic-gradient(var(--green) 0 ${deg}%, #e5ebe6 ${deg}% 100%)`;
}
$('analysisForm').addEventListener('submit',async e=>{
  e.preventDefault();$('formMessage').textContent='';if(!input.files[0]){$('formMessage').textContent='Selecciona una imagen.';return}
  $('submitButton').disabled=true;$('submitButton').textContent='Analizando...';
  const fd=new FormData();fd.append('crop',$('crop').value);fd.append('image',input.files[0]);if($('plotSelect').value)fd.append('plot_id',$('plotSelect').value);
  try{const data=await api('/api/analyses',{method:'POST',body:fd});renderResult(data);await Promise.all([loadDashboard(),loadPlots()]);}
  catch(err){$('formMessage').textContent=err.message}
  finally{$('submitButton').disabled=false;$('submitButton').textContent='Analizar imagen'}
});

(async function boot(){
  try{const user=await api('/api/auth/me');await showApp(user)}catch{showAuth()}
})();