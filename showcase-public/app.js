const LANGS=['en','vi','zh','ja','ko','de','th'];
const ASSET_VERSION='20261113-showcase-repository-link-v1.0.0';
const THEMES=['auto','light','dark'];
const THEME_STORAGE_KEY='mageFlowShowcaseTheme';
const themeMedia=window.matchMedia('(prefers-color-scheme: dark)');
const CATEGORY_DEFS=[
  ['featured','category.featured'],['environments','category.environments'],['human-animal','category.human_animal'],
  ['portraits-human-stories','category.portraits_human_stories'],['stylized-2d-anime','category.stylized_2d_anime'],
  ['stylized-3d','category.stylized_3d'],['wildlife','category.wildlife'],['alternate-selection','category.alternate_selection'],['all','category.all']
];
const state={catalog:null,dict:{},lang:'en',theme:'auto',category:'featured',tags:new Set(),query:'',tagsExpanded:false,lightboxSet:null,lightboxIndex:0,cardPreview:new Map()};
const $=id=>document.getElementById(id);
const t=(key,fallback=key)=>state.dict[key]||fallback;
const escapeHtml=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const navIcon=direction=>direction==='prev'?'<svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>':'<svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>';
const reducedMotion=window.matchMedia('(prefers-reduced-motion: reduce)');
function syncStickyOffsets(){const nav=$('site-nav');if(!nav)return;document.documentElement.style.setProperty('--site-nav-height',`${Math.ceil(nav.getBoundingClientRect().height)}px`);}
function syncGroupLayout(){const controls=document.querySelector('.controls');const tabs=$('category-tabs');if(!controls||!tabs)return;const overflowing=tabs.scrollWidth>tabs.clientWidth+1;controls.classList.toggle('group-compact',overflowing);tabs.setAttribute('aria-hidden',overflowing?'true':'false');}
function updateScrollControls(){const y=window.scrollY||document.documentElement.scrollTop||0;const max=Math.max(0,document.documentElement.scrollHeight-window.innerHeight);const nearTop=y<=64;const nearBottom=max-y<=64;$('scroll-up').hidden=nearTop;$('scroll-down').hidden=nearBottom||max<=64;}
function scrollViewport(direction){const max=Math.max(0,document.documentElement.scrollHeight-window.innerHeight);window.scrollTo({top:direction<0?0:max,behavior:reducedMotion.matches?'auto':'smooth'});}
async function loadLocale(lang){const r=await fetch(`i18n/${lang}.json?v=${ASSET_VERSION}`);state.dict=await r.json();state.lang=lang;$('lightbox-open-full-label').textContent=t('lightbox.open_full');$('lightbox-open-full').setAttribute('aria-label',t('lightbox.open_full'));localStorage.setItem('mageFlowShowcaseLanguage',lang);document.documentElement.lang=lang;applyStaticText();render();}
function preferredLanguage(){const saved=localStorage.getItem('mageFlowShowcaseLanguage');if(LANGS.includes(saved))return saved;const nav=(navigator.language||'en').slice(0,2).toLowerCase();return LANGS.includes(nav)?nav:'en';}
function preferredTheme(){const saved=localStorage.getItem(THEME_STORAGE_KEY);return THEMES.includes(saved)?saved:'auto';}
function resolvedTheme(preference){return preference==='auto'?(themeMedia.matches?'dark':'light'):preference;}
function applyTheme(preference,{persist=true}={}){const next=THEMES.includes(preference)?preference:'auto';state.theme=next;document.documentElement.dataset.theme=resolvedTheme(next);$('theme-select').value=next;if(persist)localStorage.setItem(THEME_STORAGE_KEY,next);}
themeMedia.addEventListener('change',()=>{if(state.theme==='auto')applyTheme('auto',{persist:false});});
function applyStaticText(){$('site-eyebrow').textContent=t('site.eyebrow');$('site-title').textContent=t('site.title');$('site-subtitle').textContent=t('site.subtitle');$('site-description').textContent=t('site.description');$('footer-evidence-note').textContent=t('footer.evidence_note');$('footer-license-label').textContent=t('footer.source_license');$('stat-mesh-label').textContent=t('stats.verified_mesh');$('resources-label').textContent=t('resources.label');$('resource-kaggle-model').textContent=t('resources.kaggle_model');$('resource-huggingface-model').textContent=t('resources.huggingface_model');$('resource-kaggle-notebook').textContent=t('resources.kaggle_notebook');$('resource-github-repo').textContent=t('resources.github_repo');$('resource-showcase-repo').textContent=t('resources.showcase_repo');$('search-input').placeholder=t('search.placeholder');$('clear-filters').textContent=t('filter.clear');$('tag-label').textContent=t('filter.tags')+' · '+t('filter.match_any');$('category-label').textContent=t('filter.group');$('category-select').setAttribute('aria-label',t('filter.group'));$('theme-label').textContent=t('theme.label');$('theme-select').setAttribute('aria-label',t('theme.label'));for(const [value,key] of [['auto','theme.auto'],['light','theme.light'],['dark','theme.dark']]){$('theme-select').querySelector(`option[value="${value}"]`).textContent=t(key);}$('details-title').textContent=t('details.title');$('evidence-kicker').textContent=t('field.evidence_policy');$('evidence-title').textContent=t('evidence.title');$('evidence-summary').textContent=t('evidence.summary');$('evidence-raw-paths-title').textContent=t('evidence.raw_paths_title');$('evidence-raw-paths').textContent=t('evidence.raw_paths');$('evidence-raw-integrity-title').textContent=t('evidence.raw_integrity_title');$('evidence-raw-integrity').textContent=t('evidence.raw_integrity');$('evidence-public-paths-title').textContent=t('evidence.public_paths_title');$('evidence-public-paths').textContent=t('evidence.public_paths');$('evidence-mapping-title').textContent=t('evidence.mapping_title');$('evidence-mapping').textContent=t('evidence.mapping');$('evidence-readme-link').textContent=t('evidence.view_readme');$('evidence-index-link').textContent=t('evidence.view_index');$('evidence-close').setAttribute('aria-label',t('evidence.close'));}
function categoryMatch(s,c){if(c==='all')return true;if(c==='featured')return s.selection_index<=9;if(c==='alternate-selection')return s.category===c||s.tags.includes('alternate-selection');if(c==='stylized-2d-anime')return s.category===c||s.tags.includes('stylized-2d-anime');return s.category===c;}
function queryMatch(s){const q=state.query.trim().toLowerCase();return !q||[s.subject[state.lang],s.subject.en,s.wave,s.batch,...s.tags,...s.seeds.map(String)].join(' ').toLowerCase().includes(q);}
function categoryCount(c){return state.catalog.sets.filter(s=>categoryMatch(s,c)).length;}
function availableCategories(){return CATEGORY_DEFS.filter(([c])=>categoryCount(c)>0);}
function baseRowsForTags(){return state.catalog.sets.filter(s=>categoryMatch(s,state.category)&&queryMatch(s));}
function filtered(){return baseRowsForTags().filter(s=>state.tags.size===0||[...state.tags].some(tag=>s.tags.includes(tag)));}
function renderTabs(){const el=$('category-tabs');const select=$('category-select');el.innerHTML='';select.innerHTML='';const available=availableCategories();if(!available.some(([c])=>c===state.category)){state.category=available[0]?.[0]||'all';state.tags.clear();}for(const [c,key] of available){const count=categoryCount(c);const label=`${t(key)} · ${count}`;const b=document.createElement('button');b.type='button';b.className='tab'+(state.category===c?' active':'');b.textContent=label;b.onclick=()=>{state.category=c;state.tags.clear();state.tagsExpanded=false;render();};el.appendChild(b);const o=document.createElement('option');o.value=c;o.textContent=label;o.selected=state.category===c;select.appendChild(o);}}
function renderTags(){const rows=baseRowsForTags();const counts=new Map();for(const s of rows){for(const tag of s.tags){if(!['all','showcase-final'].includes(tag))counts.set(tag,(counts.get(tag)||0)+1);}}/* Group label already conveys this tag; do not present a no-op category chip. */if(rows.length>0&&counts.get(state.category)===rows.length)counts.delete(state.category);for(const selected of [...state.tags])if(!counts.has(selected))state.tags.delete(selected);const all=[...counts].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0]));const limit=14;const visible=state.tagsExpanded?all:all.slice(0,limit);const el=$('tag-filters');el.innerHTML='';for(const [tag,count] of visible){const b=document.createElement('button');b.className='chip'+(state.tags.has(tag)?' active':'');b.innerHTML=`<span>${escapeHtml(tag)}</span><small>${count}</small>`;b.onclick=()=>{state.tags.has(tag)?state.tags.delete(tag):state.tags.add(tag);render();};el.appendChild(b);}const toggle=$('tag-toggle');toggle.hidden=all.length<=limit;toggle.textContent=state.tagsExpanded?t('filter.less_tags'):t('filter.more_tags');toggle.onclick=()=>{state.tagsExpanded=!state.tagsExpanded;renderTags();};}
function value(v){return v===null||v===undefined||v===''?t('value.not_recorded'):v;}
function card(s){const article=document.createElement('article');article.className='set-card';const imgs=s.images.map((im,i)=>`<button class="image-button" data-index="${i}" aria-label="${escapeHtml(s.subject[state.lang])} — ${i+1}/4"><img loading="lazy" src="${escapeHtml(im.thumbnail_src)}" alt="${escapeHtml(s.subject[state.lang])} — ${i+1}/4"></button>`).join('');article.innerHTML=`<div class="mosaic-wrap"><div class="mosaic">${imgs}</div><button class="compare-nav compare-prev" type="button" aria-label="${escapeHtml(t('compare.previous'))}">${navIcon('prev')}</button><button class="compare-nav compare-next" type="button" aria-label="${escapeHtml(t('compare.next'))}">${navIcon('next')}</button><div class="compare-hint">${escapeHtml(t('compare.hint'))}</div></div><div class="card-copy"><div class="meta-line"><span>#${String(s.selection_index).padStart(2,'0')}</span><span>${escapeHtml(s.category.replaceAll('-',' '))}</span></div><h2>${escapeHtml(s.subject[state.lang])}</h2><p class="canonical">${state.lang==='en'?'':escapeHtml(s.subject.en)}</p><div class="spec-row"><span>Seeds ${escapeHtml(s.seeds.join(' · '))}</span></div><div class="card-tags">${s.tags.filter(x=>!['all','showcase-final'].includes(x)).slice(0,5).map(x=>`<span>${escapeHtml(x)}</span>`).join('')}</div><button class="details-btn" type="button">${escapeHtml(t('details.open'))}</button></div>`;if(s.quality_notes){const note=s.quality_notes[state.lang]||s.quality_notes.en;const p=document.createElement('p');p.className='quality-note';p.textContent=note;article.querySelector('.card-tags').after(p);}article.querySelector('.details-btn').onclick=()=>openDetails(s);article.querySelectorAll('.image-button').forEach(b=>b.onclick=()=>openLightboxSet(s,Number(b.dataset.index)));article.querySelector('.compare-prev').onclick=()=>stepCardComparison(s,-1);article.querySelector('.compare-next').onclick=()=>stepCardComparison(s,1);return article;}
function stepCardComparison(s,delta){const current=state.cardPreview.get(s.set_id)??0;const next=(current+delta+s.images.length)%s.images.length;state.cardPreview.set(s.set_id,next);openLightboxSet(s,next);}
function formatTiming(g){if(typeof g.generate_time_seconds!=='number'||g.generate_time_seconds<=0)return null;const label=g.timing_kind==='recorded-wall'?t('timing.recorded_wall'):g.timing_kind==='recorded-stage-total'?t('timing.recorded_stage_total'):null;if(!label)return null;return `${g.generate_time_seconds.toFixed(2)} s · ${label}`;}
function renderImageHashEntries(s,hashField){return s.images.map((im,i)=>`<div class="hash-entry"><div class="hash-entry-title"><span class="hash-entry-number">${String(i+1).padStart(2,'0')}</span><code class="hash-filename">${escapeHtml(im.image_src.split('/').pop())}</code></div><code class="hash-digest">${escapeHtml(im[hashField])}</code></div>`).join('');}
function normalizedEvidenceLink(s){return s.normalized_evidence_path?`<a class="evidence-link normalized-evidence-link" href="${escapeHtml(s.normalized_evidence_path)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t('evidence.view_normalized'))}</a>`:'';}
function evidenceCoverage(index){
  const sets=Array.isArray(state.catalog?.sets)?state.catalog.sets:[];
  const records=new Map(sets.map(set=>[set.selection_index,set]));
  const total=sets.reduce((sum,set)=>sum+set.images.length,0);
  const linked=new Set();
  for(const run of (Array.isArray(index.runs)?index.runs:[])){
    const set=records.get(run.selection_index);
    if(!set||run.selected_output_mapping?.status!=='exact-sha256-match')continue;
    for(const output of (run.selected_output_mapping.outputs||[])){
      const matching=set.images.find(image=>
        image.image_src===output.public_path&&
        image.sha256===output.sha256&&
        image.seeds?.[0]===output.seed
      );
      if(matching)linked.add(matching.image_src);
    }
  }
  return {total,linked:linked.size,percent:total?(linked.size===total?100:Math.floor(linked.size*100/total)):null};
}
function showCoverageUnavailable(container){
  const message=document.createElement('p');
  message.className='coverage-unavailable';
  message.textContent=t('evidence.coverage_unavailable');
  container.replaceChildren(message);
}
async function openEvidencePolicy(){
  const dialog=$('evidence-dialog');
  const target=$('evidence-coverage');
  dialog.showModal();
  target.textContent=t('evidence.coverage_loading');
  try{
    const response=await fetch('evidence/index.json?v='+ASSET_VERSION);
    if(!response.ok)throw new Error('Missing evidence index');
    const index=await response.json();
    const coverage=evidenceCoverage(index);
    if(coverage.percent===null)throw new Error('Empty image catalog');
    const panel=document.createElement('div');
    panel.className='coverage-panel';
    const top=document.createElement('div');
    top.className='coverage-heading';
    const figure=document.createElement('strong');
    figure.className='coverage-figure';
    figure.textContent=coverage.percent+'%';
    const caption=document.createElement('div');
    const title=document.createElement('h3');
    title.textContent=t('evidence.coverage_title');
    const subtitle=document.createElement('p');
    subtitle.textContent=t('evidence.coverage_subtitle');
    caption.append(title,subtitle);
    top.append(figure,caption);
    const track=document.createElement('div');
    track.className='coverage-track';
    track.setAttribute('role','progressbar');
    track.setAttribute('aria-label',t('evidence.coverage_title'));
    track.setAttribute('aria-valuemin','0');
    track.setAttribute('aria-valuemax','100');
    track.setAttribute('aria-valuenow',String(coverage.percent));
    const fill=document.createElement('span');
    fill.className='coverage-fill';
    fill.style.width=coverage.percent+'%';
    track.append(fill);
    const detail=document.createElement('p');
    detail.className='coverage-detail';
    detail.textContent=t(coverage.linked===coverage.total?'evidence.coverage_complete':'evidence.coverage_partial');
    panel.append(top,track,detail);
    target.replaceChildren(panel);
  }catch(error){
    showCoverageUnavailable(target);
  }
}

function closeEvidencePolicy(){$('evidence-dialog').close();}
function openDetails(s){const prompt=s.prompt.original?escapeHtml(s.prompt.original):escapeHtml(t('value.not_recorded'));const timing=formatTiming(s.generation);const timingValueRow=timing?`<dt>${escapeHtml(t('field.generation_time'))}</dt><dd>${escapeHtml(timing)}</dd>`:'';const normalizedEvidence=normalizedEvidenceLink(s);const normalizedEvidenceRow=normalizedEvidence?`<dt>${escapeHtml(t('field.normalized_evidence'))}</dt><dd>${normalizedEvidence}</dd>`:'';const evidencePolicyRow=`<dt>${escapeHtml(t('field.evidence_policy'))}</dt><dd><button class="evidence-policy-btn" type="button">${escapeHtml(t('evidence.path_policy'))}</button></dd>`;$('details-body').innerHTML=`<dl class="details-grid"><dt>${t('field.prompt')}</dt><dd>${prompt}</dd><dt>${t('field.seeds')}</dt><dd>${escapeHtml(s.seeds.join(', '))}</dd>${timingValueRow}${normalizedEvidenceRow}${evidencePolicyRow}<dt>${t('field.hashes')}</dt><dd class="hashes"><div class="hash-list">${renderImageHashEntries(s,'sha256')}</div></dd><dt>${t('field.public_hashes')}</dt><dd class="hashes"><div class="hash-list">${renderImageHashEntries(s,'public_sha256')}</div></dd></dl>`;if(s.quality_notes){const dl=$('details-body').querySelector('dl');const dt=document.createElement('dt');dt.textContent=t('field.visual_review');const dd=document.createElement('dd');dd.className='quality-note';dd.textContent=s.quality_notes[state.lang]||s.quality_notes.en;dl.append(dt,dd);}$('details-dialog').showModal();$('details-body').querySelector('.evidence-policy-btn').onclick=openEvidencePolicy;}
function openLightboxSet(s,index){state.lightboxSet=s;state.lightboxIndex=(index+s.images.length)%s.images.length;updateLightbox();$('lightbox').hidden=false;document.body.classList.add('modal-open');}
function updateLightbox(){const s=state.lightboxSet;if(!s)return;const im=s.images[state.lightboxIndex];const lightbox=$('lightbox');const image=$('lightbox-image');lightbox.classList.add('is-loading');image.classList.remove('is-ready');image.src=im.image_src;const full=$('lightbox-open-full');if(/^assets\/images\/sets\/[a-z0-9/_-]+\.png$/.test(im.image_src)){full.href=im.image_src;full.hidden=false;}else{full.removeAttribute('href');full.hidden=true;}full.setAttribute('aria-label',t('lightbox.open_full'));$('lightbox-open-full-label').textContent=t('lightbox.open_full');image.alt=`${s.subject[state.lang]} — ${state.lightboxIndex+1}/${s.images.length}`;$('lightbox-caption').textContent=`${s.subject[state.lang]} · seed ${im.seeds.join(', ')}`;$('lightbox-position').textContent=`${state.lightboxIndex+1} / ${s.images.length}`;}
function stepLightbox(delta){if(!state.lightboxSet)return;state.lightboxIndex=(state.lightboxIndex+delta+state.lightboxSet.images.length)%state.lightboxSet.images.length;updateLightbox();}
function closeLightbox(){$('lightbox').hidden=true;document.body.classList.remove('modal-open');state.lightboxSet=null;}
function render(){if(!state.catalog)return;renderTabs();renderTags();const rows=filtered();$('result-count').textContent=`${rows.length} / ${state.catalog.stats.selected_sets}`;$('gallery').innerHTML='';rows.forEach(s=>$('gallery').appendChild(card(s)));$('empty-state').hidden=rows.length!==0;requestAnimationFrame(syncGroupLayout);requestAnimationFrame(updateScrollControls);}
async function init(){state.catalog=await (await fetch(`data/showcase.json?v=${ASSET_VERSION}`)).json();$('stat-sets').textContent=state.catalog.stats.selected_sets;$('stat-images').textContent=state.catalog.stats.image_positions;applyTheme(preferredTheme(),{persist:false});$('theme-select').onchange=e=>applyTheme(e.target.value);$('language-select').value=preferredLanguage();$('language-select').onchange=e=>loadLocale(e.target.value);$('category-select').onchange=e=>{state.category=e.target.value;state.tags.clear();state.tagsExpanded=false;render();};$('search-input').oninput=e=>{state.query=e.target.value;state.tags.clear();state.tagsExpanded=false;render();};$('clear-filters').onclick=()=>{state.tags.clear();state.query='';state.tagsExpanded=false;$('search-input').value='';state.category='featured';render();};$('details-close').onclick=()=>$('details-dialog').close();$('evidence-close').onclick=closeEvidencePolicy;$('evidence-dialog').onclick=e=>{if(e.target===$('evidence-dialog'))closeEvidencePolicy();};$('lightbox-close').onclick=closeLightbox;const lightboxImage=$('lightbox-image');const settleLightboxImage=()=>{$('lightbox').classList.remove('is-loading');lightboxImage.classList.add('is-ready');};lightboxImage.addEventListener('load',settleLightboxImage);lightboxImage.addEventListener('error',settleLightboxImage);$('lightbox-prev').onclick=()=>stepLightbox(-1);$('lightbox-next').onclick=()=>stepLightbox(1);$('scroll-up').onclick=()=>scrollViewport(-1);$('scroll-down').onclick=()=>scrollViewport(1);window.addEventListener('scroll',updateScrollControls,{passive:true});window.addEventListener('resize',()=>{syncStickyOffsets();syncGroupLayout();updateScrollControls();},{passive:true});if('ResizeObserver' in window){new ResizeObserver(()=>syncStickyOffsets()).observe($('site-nav'));new ResizeObserver(()=>syncGroupLayout()).observe(document.querySelector('.controls'));}if(document.fonts?.ready)document.fonts.ready.then(()=>syncGroupLayout());syncStickyOffsets();syncGroupLayout();updateScrollControls();$('lightbox').onclick=e=>{if(e.target===$('lightbox'))closeLightbox();};document.addEventListener('keydown',e=>{if($('lightbox').hidden)return;if(e.key==='ArrowLeft')stepLightbox(-1);if(e.key==='ArrowRight')stepLightbox(1);if(e.key==='Escape')closeLightbox();});await loadLocale($('language-select').value);}
init().catch(err=>{console.error(err);$('gallery').textContent='Unable to load showcase data.';});
