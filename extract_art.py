"""Extract selected original Hades UI sprites locally with deppth + Pillow."""
from pathlib import Path
import json,hashlib,re
from deppth.sggpio import PackageWithManifestReader
from PIL import Image
B=Path(__file__).resolve().parent;out=B/'assets/art';out.mkdir(exist_ok=True)
selected={};count=0
catalog=json.loads((B/'assets/data.js').read_text()[11:-1]);portrait_sources={p.get('portraitSource') for p in catalog['people']};portrait_people={p.get('portraitSource'):p['name'] for p in catalog['people']}

with PackageWithManifestReader(str(B/'reference/GUI.pkg')) as pkg:
 for entry in pkg:
  atlas=entry.manifest_entry
  if not atlas or not hasattr(atlas,'subAtlases'):continue
  picks=[s for s in atlas.subAtlases if any(p in s['name'] for p in ['GUI\\Screens\\Fish\\','GUI\\Screens\\ShopIcons\\','GUI\\Screens\\CosmeticIcons\\','GUI\\Screens\\MirrorIcons\\','GUI\\Screens\\MirrorBIcons\\','GUI\\Screens\\BoonIconFrames\\','GUI\\BiomeMap\\','GUI\\Screens\\WeaponEnchantmentIcons\\','GUI\\SwitchController\\','GUI\\PS4Controller\\','GUI\\Icons\\','GUI\\Screens\\BoonIcons\\','GUI\\Screens\\WeaponIcons\\','GUI\\Screens\\AwardMenu\\','GUI\\Screens\\Keepsakes\\']) or s['name'] in portrait_sources or s['name'].startswith('Portraits\\Codex\\') or ('GUI\\Screens\\Codex\\' in s['name'] and 'heart' in s['name'].lower()) or re.match(r'Portraits\\Codex\\CodexPortrait_(Sword|Spear|Shield|Bow|Fist|Gun|Biome)',s['name']) or s['name'] in ['GUI\\Screens\\CodexFrameBorder','GUI\\Screens\\CodexFrameBacking','GUI\\Screens\\BoonInfoBacking','GUI\\Screens\\MainMenuZagStatic','GUI\\MainMenuLogo','GUI\\Screens\\QuestLog\\NewQuestIcon','GUI\\Screens\\QuestLog\\QuestAdded_Small','GUI\\Screens\\QuestLog\\QuestAdded','GUI\\Screens\\ShopBackground','GUI\\Screens\\BoonBackgroundSplatter','GUI\\Screens\\CodexBackgroundSplatter','GUI\\Screens\\BoonSlotSmall']]
  if not picks:continue
  image=entry._get_image()
  for s in picks:
   r=s['rect'];im=image.crop((r['x'],r['y'],r['x']+r['width'],r['y']+r['height']))
   original=im
   if s['name'].startswith('Portraits\\Codex\\'):
    # The Codex source is a narrow framed panel, not a thumbnail.
    # Keep faces high in frame; items/enemies/places use their central artwork.
    border=max(1,round(im.width*.015));side=im.width-2*border
    person=any(n in s['name'] for n in ['Zagreus','Theseus','Minotaur','Harpy','Fury','Hades','Persephone','Nyx','Charon','Hypnos','Thanatos','Megaera','Demeter','Zeus','Poseidon','Athena','Aphrodite','Artemis','Ares','Dionysus','Hermes','Achilles','Orpheus','Sisyphus','Eurydice','Patroclus','Cerberus','Medusa','Skelly','Chaos'])
    center=.20 if person else .43 if any(n in s['name'] for n in ['Heavy','Light','Swarmer','Thief','Bloodless','Ranged','Shield','Chariot','Shade','Crawler','Satyr','Rat','Crusher']) else .50
    top=max(0,min(im.height-side,round(im.height*center-side/2)))
    tile=im.crop((border,top,im.width-border,top+side));tile.thumbnail((220,220))
    tile_name=hashlib.sha1((s['name']+'#tile').encode()).hexdigest()[:12]+'.webp';tile.save(out/tile_name,'WEBP',quality=92);selected[s['name']+'#tile']='art/'+tile_name
   if s['name'] in portrait_sources:
    bounds=im.getchannel('A').getbbox() if im.mode=='RGBA' else None
    if bounds:im=im.crop(bounds)
    # Face crops fill the UI rather than letterboxing a tall Codex strip.
    face_boxes={'Achilles':(.61,.54,.49),'Aphrodite':(.54,.24,.43),'Ares':(.60,.24,.47),'Artemis':(.61,.38,.48),'Athena':(.53,.48,.45),'Bouldy':(.60,.45,.8),'Cerberus':(.50,.55,.85),'Chaos':(.46,.42,.58),'Charon':(.52,.64,.56),'Demeter':(.48,.25,.47),'Dionysus':(.52,.30,.50),'Dusa':(.5,.62,.60),'Eurydice':(.54,.50,.55),'Hades':(.50,.58,.60),'Hermes':(.63,.26,.50),'Hypnos':(.48,.27,.48),'Megaera':(.58,.4,.48),'Nyx':(.48,.4,.48),'Orpheus':(.56,.42,.48),'Patroclus':(.52,.42,.55),'Persephone':(.5,.63,.60),'Poseidon':(.52,.59,.62),'Sisyphus':(.64,.38,.64),'Skelly':(.52,.27,.60),'Thanatos':(.55,.27,.50),'Zeus':(.72,.31,.50)}
    cx,cy,size=face_boxes.get(portrait_people[s['name']],(.5,.35,.6));side=min(im.width,im.height);size*=side
    left=max(0,min(im.width-size,cx*side-size/2));top=max(0,min(im.height-size,cy*side-size/2))
    face=im.crop((round(left),round(top),round(left+size),round(top+size)))
    face.thumbnail((320,320));face_name=hashlib.sha1((s['name']+'#face').encode()).hexdigest()[:12]+'.webp'
    face.save(out/face_name,'WEBP',quality=92);selected[s['name']+'#face']='art/'+face_name
   im.thumbnail((1400,1000) if any(k in s['name'] for k in ['CodexFrame','BoonInfoBacking']) else (1200,900) if 'MainMenuZagStatic' in s['name'] else (1000,1200) if s['name'] in portrait_sources else (500,600) if s['name'].startswith('Portraits') else (1000,700) if 'Background' in s['name'] else (500,220) if 'MainMenuLogo' in s['name'] else (180,180))
   name=hashlib.sha1(s['name'].encode()).hexdigest()[:12]+'.webp';im.save(out/name,'WEBP',quality=90)
   selected[s['name']]='art/'+name;count+=1
(B/'assets/art-map.json').write_text(json.dumps(selected))
print('Extracted',count,'original sprites')
