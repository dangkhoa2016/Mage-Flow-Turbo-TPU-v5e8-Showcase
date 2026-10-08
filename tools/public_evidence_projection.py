#!/usr/bin/env python3
"""Create a publication-safe evidence projection without changing source evidence."""
from pathlib import Path
from hashlib import sha256
import json,re,os
SRC=Path(os.environ['PUBLICATION_SOURCE_SITE']).resolve()
DST=Path(os.environ['PUBLICATION_PUBLIC_SITE']).resolve()
def h(p):return sha256(p.read_bytes()).hexdigest()
def read(path):return json.loads((DST/path).read_text(encoding='utf8'))
def write(path,obj):
 p=DST/path;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
old_files=sorted(p for p in (SRC/'evidence/timing').rglob('*.json'))
path_map={str(p.relative_to(SRC)):'evidence/timing/record-%03d.json'%i for i,p in enumerate(old_files,1)}
reverse={v:k for k,v in path_map.items()}
original_hash={str(p.relative_to(SRC)):h(p) for p in old_files}
DELETE={'source_device','source_wave','historical_source','historical_relative_path','model_root','runtime_root','wave','wave_aliases','batch_aliases','recovery_basis','recovery_confidence','source_device_id','device_id','source_host','original_runtime_path','historical_path'}
REWORK=re.compile(r'(?:remediation|visual-recovery|historical.review|recovery-basis)',re.I)
ABS=re.compile(r'^(?:device://|/(?:kaggle/(?:working|input)|tmp|content|workspaces|home)/)')
def scrub(v,k=''):
 if isinstance(v,list):return [scrub(x,k) for x in v]
 if isinstance(v,dict):
  out={}
  for key,x in v.items():
   if key in DELETE:continue
   if key=='device' and isinstance(x,str):continue
   if key=='source' and isinstance(x,str) and (
       'generation_summary' in x or '/jobs/' in x or '/qa-regens/' in x or x.startswith('Source record ')
   ):continue
   if key=='runs' and isinstance(x,dict) and any(re.fullmatch(r'run_\d+',str(k),re.I) for k in x):continue
   if key=='run' and isinstance(x,str) and re.fullmatch(r'run_\d+',x,re.I):
       out[key]='selected-output-batch';continue

   if key=='source' and isinstance(x,str) and (x.startswith('device://') or REWORK.search(x)):continue
   out[key]=scrub(x,key)
  return out
 if isinstance(v,str):
  if v in path_map:return path_map[v]
  if ABS.search(v):return 'source-record:'+sha256(v.encode()).hexdigest()[:16]
  if REWORK.search(v):
   if k in {'category','tags'} or v in {'visual-recovery','alternate-remediation','alternate-wave'}:return 'alternate-selection'
   return 'source-record:'+sha256(v.encode()).hexdigest()[:16]
 return v
assert DST.is_dir()
# Public evidence records are distinct copies; original file checksums remain commitments.
for old in old_files:
 oldpath=str(old.relative_to(SRC)); target=path_map[oldpath]
 write(target,scrub(json.loads(old.read_text(encoding='utf8'))))
for p in list((DST/'evidence/timing').rglob('*.json')):
 if str(p.relative_to(DST)) not in reverse:p.unlink()
idx=read('evidence/index.json')
for run in idx['runs']:
 old=run['evidence_path'];assert run['raw_sha256']==original_hash[old]
 run['evidence_path']=path_map[old]
 run['public_sha256']=h(DST/path_map[old])
 for out in run['selected_output_mapping'].get('outputs',[]):
  out.pop('historical_path',None)
  out['source_reference']='sha256:'+out['sha256']
idx['raw_evidence_policy']='Original source checksums are retained as commitments; published evidence records are privacy-filtered copies verified using public_sha256.'
idx['path_policy']='Public evidence uses portable, publication-safe references.'
idx['selected_output_mapping_policy']='Exact identity is based on original output SHA-256 and seed matching; machine paths are not published.'
write('evidence/index.json',scrub(idx))
for f in sorted((DST/'evidence/normalized/sets').glob('*.json')):
 rel=str(f.relative_to(DST));doc=scrub(read(rel))
 for e in doc.get('raw_evidence',[]):
  public=e.get('public_path')
  if public in reverse:
   assert e['sha256']==original_hash[reverse[public]]
   e['public_sha256']=h(DST/public)
   e['preservation_status']='published-redacted'
 x=doc.get('execution_evidence',{})
 if x.get('raw_evidence_path') in reverse:
  assert x['raw_sha256']==original_hash[reverse[x['raw_evidence_path']]]
  x['public_sha256']=h(DST/x['raw_evidence_path'])
 for o in doc.get('selected_output_mapping',{}).get('outputs',[]):
  o['source_reference']='sha256:'+o['sha256']
 write(rel,doc)
original_catalog=json.loads((SRC/'data/showcase.json').read_text(encoding='utf8'))
cat=scrub(read('data/showcase.json'))
cat.get('stats',{}).pop('recovery_basis',None)
for original,s in zip(original_catalog['sets'],cat['sets']):
 if original.get('recovery_basis')!='original' or 'alternate-wave' in original.get('tags',[]):
  if 'alternate-selection' not in s['tags']:s['tags'].append('alternate-selection')
 s.pop('provenance_count',None)
 s['provenance']=[{'seed':e['seed']} for e in s.get('provenance',[]) if 'seed' in e]
 if isinstance(s.get('batch'),str):s['batch']='set-%02d'%s['selection_index']
 if s.get('category')=='alternate-remediation':s['category']='alternate-selection'
 s['tags']=list(dict.fromkeys('alternate-selection' if x in {'alternate-wave','visual-recovery','alternate-remediation'} else x for x in s.get('tags',[]) if x not in {'showcase-final','historical-path'}))
write('data/showcase.json',cat)
patterns=['device://','/kaggle/working/','/kaggle/input/','/workspaces/','/home/','/content/','remediation','visual-recovery']
for f in [DST/'data/showcase.json',*(DST/'evidence').rglob('*.json')]:
 t=f.read_text()
 for pat in patterns:
  if pat in t:raise RuntimeError('Unredacted '+str(f.relative_to(DST))+' '+pat)
print('OUTPUT_READY','records',len(old_files),'catalog',h(DST/'data/showcase.json'),'index',h(DST/'evidence/index.json'))
