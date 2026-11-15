"""Reject missing artwork, bad SJSON path escapes and exposed engine identifiers."""
from pathlib import Path
import json,re
B=Path(__file__).resolve().parents[1]/'assets'
d=json.loads((B/'data.js').read_text()[11:-1]);errors=[];checked=set()
def check(path,label):
 if not path:errors.append(label+': no artwork');return
 if not path.startswith('art/') or not (B/path).is_file():errors.append(label+': missing file '+path)
 checked.add(path)
for category,field in [('boons','art'),('rewards','art'),('mirror','art'),('contractor','art'),('codex','art'),('people','face')]:
 for item in d[category]:
  check(item.get(field),category+':'+item['id'])
  if re.search(r'\bNPC_|\bCodex_|\bPortrait_|(?:Trait|MetaUpgrade|Drop)$|\{[^}]*\}',item['name']):errors.append('Engine label exposed: '+item['name'])
for person in d['people']:
 check(person.get('portrait'),'Full conversation sprite:'+person['id'])
 assert person['portrait']!=person['face'],person['name']+': full sprite replaced by face crop'
for weapon,aspects in d['weapons'].items():
 assert len(aspects)==4
 for m in aspects:
  check(m['art'],weapon+':'+str(m['index']))
  original='WeaponEnchantment_'+weapon.replace('Weapon','')+str(m['index']).zfill(2)+'_Large'
  assert m['art']==d['art'][original],(weapon,m['name'],'wrong aspect-picker sprite')
for key,path in d['textures'].items():
 assert not re.search(r'[\x00-\x1f]',key),'FilePath decoded as a text escape: '+repr(key)
 check(path,key)
assert d['art']['MirrorIcon_StartingHealth']==d['textures'][r'GUI\Screens\MirrorIcons\thick skin']
assert d['traitArt']['ForceZeusBoonTrait']==d['textures'][r'GUI\Screens\AwardMenu\thunder_signet_12']
assert d['traitArt']['PerfectClearDamageBonusTrait']==d['textures'][r'GUI\Screens\AwardMenu\thanatos_butterfly_20']
assert not errors,'\n'.join(errors)
print('PASS:',len(checked),'referenced local assets; 24 aspect mappings; all character/boon/reward/Mirror/Codex/Contractor artwork; no technical catalog titles')
for m in d['codex']:check(m['iconArt'],'Codex thumbnail:'+m['id'])
fish=[m for m in d['codex'] if m['chapter']=='Fish']
assert len(fish)==18
for m in fish:assert m['iconArt']==d['art'][m['id']] and m['iconArt']!=m['art']
from xml.etree import ElementTree
assert ElementTree.parse(B/'github.svg').getroot().tag.endswith('svg')
assert not errors,'\n'.join(errors)
print('PASS:121 Codex thumbnails,18 original fish sprites and bundled GitHub mark')
