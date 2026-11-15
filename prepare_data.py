"""Build an offline reference from a local Hades installation (no web scraping)."""
from pathlib import Path
import re,json
B=Path(__file__).resolve().parent
R=B/'reference';A=B/'assets';A.mkdir(exist_ok=True)
def table_at(s,start):
    depth=0;i=start;quote=None
    while i<len(s):
        c=s[i]
        if quote:
            if c=='\\':i+=2;continue
            if c==quote:quote=None
        elif s.startswith('--',i):
            j=s.find('\n',i);i=len(s) if j<0 else j;continue
        elif c in '\"\'':quote=c
        elif c=='{':depth+=1
        elif c=='}':
            depth-=1
            if depth==0:return s[start+1:i],i+1
        i+=1
    raise ValueError('Unbalanced data table')
def children(s):
    out={};pos=0
    while True:
        m=re.search(r'\b(\w+)\s*=\s*\{',s[pos:])
        if not m:break
        start=pos+m.end()-1;body,end=table_at(s,start);out[m[1]]=body;pos=end
    return out
def field(s,k):
    m=re.search(r'\b'+re.escape(k)+r'\s*=\s*\{',s)
    return table_at(s,m.end()-1)[0] if m else ''
def strings(s):return re.findall(r'"([^"\n]*)"',s)
def string(s,k):
    m=re.search(r'\b'+re.escape(k)+r'\s*=\s*"((?:\\.|[^"\\])*)"',s)
    if k=='FilePath':return m[1].replace('\\\\','\\') if m else ''
    return re.sub(r'\\([nrt"\\])',lambda x:{'n':'\n','r':'\r','t':'\t','"':'"','\\':'\\'}[x[1]],m[1]) if m else ''
texts={}
for path in [R/'CodexText.en.sjson',R/'HelpText.en.sjson']:
    s=path.read_text(encoding='utf-8-sig');ids=list(re.finditer(r'\bId\s*=\s*"([^"]+)"',s))
    for i,m in enumerate(ids):
        block=s[m.end():ids[i+1].start() if i+1<len(ids) else len(s)]
        texts[m[1]]={k:string(block,k) for k in ['DisplayName','Description','AdditionalDescription','InheritFrom']}
# Text records inherit names as well as descriptions in Hades SJSON.
def text_field(ident,key,seen=None):
    seen=set() if seen is None else seen
    if ident in seen:return ''
    seen.add(ident);record=texts.get(ident,{})
    return record.get(key) or text_field(record.get('InheritFrom',''),key,seen)
for ident,record in texts.items():
    for key in ['DisplayName','Description','AdditionalDescription']:
        if not record.get(key):record[key]=text_field(ident,key)
def clean(s):
    for _ in range(4):
        s=re.sub(r'\{\$Keywords\.([^}:]+)[^}]*\}',lambda m:texts.get(m[1],{}).get('DisplayName') or re.sub(r'(?<!^)([A-Z])',r' \1',m[1]),s)
    def icon_label(m):
        token=m[1]
        if token.startswith(('Health','Life')):return 'Health'
        if token.startswith('Currency'):return 'Obols'
        if token.startswith('MetaPoint'):return 'Darkness'
        if token.startswith('Gem'):return 'Gemstones'
        if token.startswith('Ammo'):return 'Cast Ammo'
        if token.startswith('Bullet'):return ''
        token=re.sub(r'_(Small|Large|Tooltip|Stroke)(?=_|$)','',token)
        return re.sub(r'(?<!^)([A-Z])',r' \1',token.replace('_',' ')).strip()
    s=re.sub(r'\{!Icons\.([^}]+)\}',icon_label,s)
    s=re.sub(r'\{[^}]*\}','',s);s=re.sub(r'\\Column\s*\d+',' ',s)
    return re.sub(r'[ \t]+',' ',s).strip()
trait_source=(R/'TraitData.lua').read_text(encoding='utf-8-sig')
traits=children(table_at(trait_source,re.search(r'\bTraitData\s*=\s*\{',trait_source).end()-1)[0])
def trait_field(ident,key,seen=None):
    seen=set() if seen is None else seen
    if ident in seen:return ''
    seen.add(ident);body=traits.get(ident,'');value=string(body,key)
    if value:return value
    for parent in strings(field(body,'InheritFrom')):
        value=trait_field(parent,key,seen)
        if value:return value
    return ''
consumables=children(table_at((R/'ConsumableData.lua').read_text(encoding='utf-8-sig'),(R/'ConsumableData.lua').read_text(encoding='utf-8-sig').index('{'))[0])
aliases={}
for ident,body in consumables.items():
    target=string(body,'TraitName') or string(body,'RequiredFalseTrait')
    if target in traits and (string(body,'TraitName') or (string(body,'Icon') and string(body,'Icon')==trait_field(target,'Icon'))):aliases[ident]=target
loot=(R/'LootData.lua').read_text(encoding='utf-8-sig');gods=children(table_at(loot,loot.index('{'))[0])
consumable_for_trait={trait:raw for raw,trait in aliases.items()}
catalog={};names={k:clean(v['DisplayName']) for k,v in texts.items() if v.get('DisplayName')}
for key in ['Athena','Zeus','Ares','Artemis','Aphrodite','Dionysus','Poseidon','Demeter','Hermes','Trial','Weapon']:
    god={'Trial':'Chaos','Weapon':'Daedalus'}.get(key,key);body=gods.get(key+'Upgrade','');links=children(field(body,'LinkedUpgrades'))
    ids=set(strings(field(body,'WeaponUpgrades'))+strings(field(body,'Traits'))+list(links)+[aliases[c] for c in strings(field(body,'Consumables')) if c in aliases])
    for ident in ids:
        source=ident if texts.get(ident,{}).get('DisplayName') else consumable_for_trait.get(ident,'')
        if ident not in traits or not texts.get(source,{}).get('DisplayName'):continue
        names.setdefault(ident,names[source])
        t=traits[ident];rule=links.get(ident,'');entry=catalog.setdefault(ident,{'id':ident,'name':names.get(ident,ident),'gods':[],'description':clean(texts[source].get('Description','').split('\n')[0]),'slot':trait_field(ident,'Slot'),'type':'Standard','groups':[],'icon':trait_field(ident,'Icon') or string(consumables.get(consumable_for_trait.get(ident,''),''),'Icon')})
        if god not in entry['gods']:entry['gods'].append(god)
        if 'GiveRandomConsumables' in strings(field(consumables.get(consumable_for_trait.get(ident,''),''),'UseFunctionNames')):entry['instant']=True;entry['type']='Reward'
        if 'SynergyTrait' in strings(field(t,'InheritFrom')):entry['type']='Duo'
        elif 'ShopTier3Trait' in strings(field(t,'InheritFrom')):entry['type']='Legendary'
        elif god=='Daedalus':entry['type']='Hammer'
        groups=[];one=field(rule,'OneOf')
        if one:groups.append(strings(one))
        each=field(rule,'OneFromEachSet')
        if each:groups.extend(strings(v) for v in re.findall(r'\{([^{}]*)\}',each))
        if groups:entry['groups']=groups
        entry['required']=strings(field(rule,'RequiredTraits'))
        entry['excluded']=strings(field(rule,'RequiredFalseTraits'))
# Original animation names map each icon to its packed texture.
artmap=json.loads((A/'art-map.json').read_text())
anim=(R/'GUIAnimations.sjson').read_text(encoding='utf-8-sig')+'\n'+(R/'PortraitAnimations.sjson').read_text(encoding='utf-8-sig')
arts={};animations={}
marks=list(re.finditer(r'\bName\s*=\s*"([^"\n]+)"',anim))
for i,m in enumerate(marks):
    block=anim[m.end():marks[i+1].start() if i+1<len(marks) else len(anim)]
    animations[m[1]]={'path':string(block,'FilePath'),'parent':string(block,'InheritFrom')}
def art_path(ident,visited=None):
    visited=set() if visited is None else visited
    if ident in visited:return ''
    visited.add(ident);a=animations.get(ident,{})
    return a.get('path') or art_path(a.get('parent'),visited) if a else ''
for ident in animations:
    path=art_path(ident)
    if path in artmap:arts[ident]=artmap[path]
for b in catalog.values():
    b['art']=arts.get(b['icon']+'_Large') or arts.get(b['icon']) or ''
quests=children(table_at((R/'QuestData.lua').read_text(encoding='utf-8-sig'),(R/'QuestData.lua').read_text(encoding='utf-8-sig').index('{'))[0])
prophecies=[]
for ident,q in quests.items():
    if ident=='DefaultQuestItem' or re.search(r'\bDebugOnly\s*=\s*true',q):continue
    requirements=field(q,'CompleteGameStateRequirements')
    reward=re.search(r'\bRewardResourceAmount\s*=\s*(\d+)',q)
    prophecies.append({'id':ident,'name':names.get(ident,ident),'description':clean(texts.get(ident,{}).get('Description','')),'traits':strings(field(requirements,'RequiredTraitsTaken')),'reward':string(q,'RewardResourceName') or 'Gems','amount':int(reward[1]) if reward else 10})
traitArt={ident:arts.get(trait_field(ident,'Icon')+'_Large') or arts.get(trait_field(ident,'Icon')) or arts.get(trait_field(ident,'Icon')+'_Child') for ident in traits}
traitArt={k:v for k,v in traitArt.items() if v}
weapons={}
wsrc=(R/'WeaponUpgradeData.lua').read_text(encoding='utf-8-sig')
for ident,body in children(table_at(wsrc,wsrc.index('{'))[0]).items():
    if ident not in ['SwordWeapon','SpearWeapon','ShieldWeapon','BowWeapon','FistWeapon','GunWeapon']:continue
    rows=[];pos=0
    while True:
        start=body.find('{',pos)
        if start<0:break
        row,pos=table_at(body,start);row=re.sub(r'--[^\n]*','',row)
        trait=string(row,'TraitName') or string(row,'RequiredInvestmentTraitName')
        title=names.get(trait) or names.get(string(row,'UpgradeUnequippedId')) or 'Aspect of Zagreus'
        image=string(row,'Image');rows.append({'index':len(rows)+1,'name':title,'trait':trait,'image':image,'art':arts.get(image,'')})
    weapons[ident]=rows
# Gift source rows are declarative; retain only costs, rewards and public labels.
gsrc=(R/'GiftData.lua').read_text(encoding='utf-8-sig')
start=re.search(r'^GiftData\s*=\s*{',gsrc,re.M).end()-1
gift_rows=children(table_at(gsrc,start)[0]);people=[];rewards=[]
def integer(body,key,default=0):
    m=re.search(r'\b'+key+r'\s*=\s*(\d+)',body);return int(m[1]) if m else default
def giftnum(ident,key,default):
    body=gift_rows.get(ident,'');parent=next(iter(strings(field(body,'InheritFrom'))),'')
    return integer(body,key,integer(gift_rows.get(parent,''),key,default))
for ident,body in gift_rows.items():
    if ident.startswith('Default'):continue
    person_name=names.get(ident,ident);portrait_name={'Megaera':'Megaera','Chaos':'Chaos','Dusa':'Medusa'}.get(person_name,person_name)
    portrait=artmap.get('Portraits\\Codex\\CodexPortrait_'+portrait_name,'')
    if not portrait and person_name=='Megaera':portrait=artmap.get('Portraits\\Codex\\CodexPortrait_Meg','')
    steps=[]
    for m in re.finditer(r'\[(\d+)\]\s*=\s*{',body):
        row,_=table_at(body,m.end()-1);reward=string(row,'Gift');level=int(m[1]);step={'level':level,'resource':string(row,'RequiredResource') or 'GiftPoints','amount':integer(row,'RequiredResourceAmount',1),'reward':reward}
        steps.append(step)
        if reward:
            slot=trait_field(reward,'Slot');rewards.append({'id':reward,'person':ident,'giftLevel':level,'slot':slot,'name':names.get(reward,reward),'art':traitArt.get(reward,''),'description':clean(texts.get(reward,{}).get('Description','').split('\n')[0]),'storyRank':bool(field(traits.get(reward,''),'KeepsakeRarityGameStateRequirements'))})
    people.append({'id':ident,'name':person_name,'portrait':portrait,'maximum':giftnum(ident,'Maximum',8),'locked':giftnum(ident,'Locked',5),'infinite':'InfiniteGifts = true' in body,'steps':steps})
data_people=sorted(people,key=lambda p:p['name'])

npc_source=(R/'NPCData.lua').read_text(encoding='utf-8-sig')
for person in data_people:
    m=re.search(r'\b'+re.escape(person['id'])+r'\s*=\s*{',npc_source)
    body=table_at(npc_source,m.end()-1)[0] if m else gods.get(person['id'],'')
    portrait=string(body,'Portrait');source=art_path(portrait)
    person['portraitSource']=source
    person['portrait']=artmap.get(source,person['portrait'])
    person['face']=artmap.get(source+'#face',person['portrait'])
hero=(R/'HeroData.lua').read_text()
def number(key):return float(re.search(r'\b'+key+r'\s*=\s*(-?[\d.]+)',hero)[1])
godModeRules={'base':number('EasyModeDamageMultiplierBase'),'perDeath':number('EasyModeDamageMultiplierPerDeath'),'cap':number('EasyModeDamageMultiplierDeathCap')}

# Offline labels and costs; runtime eligibility remains the game's authority.
def topfields(body):
    body=re.sub(r'--[^\n]*','',body);out={};pos=0
    while pos<len(body):
        m=re.match(r'\s*,?\s*(?:\[([^\]]+)\]|(\w+))\s*=\s*',body[pos:])
        if not m:break
        key=m[2] or m[1];a=pos+m.end()
        if body[a:a+1]=='{':value,end=table_at(body,a);value='{'+value+'}'
        elif body[a:a+1]=='"':q=re.match(r'"(?:\\.|[^"\\])*"',body[a:]);value=q[0];end=a+len(value)
        else:
            q=re.match(r'[^,\n}]+',body[a:]);value=q[0].strip();end=a+len(q[0])
        out[key]=value;pos=end
    return out

def arrayrows(body):
    out=[];pos=0
    while True:
        a=body.find('{',pos)
        if a<0:break
        row,pos=table_at(body,a);out.append(row)
    return out

def rootrows(file,root):
    src=(R/file).read_text(encoding='utf-8-sig');src=re.sub(r'--\[\[.*?\]\]','',src,flags=re.S);src=re.sub(r'--[^\n]*','',src);m=re.search(r'\b'+root+r'\s*=\s*{',src)
    return children(table_at(src,m.end()-1)[0])

def description(ident):return clean(texts.get(ident,{}).get('Description','').split('\n')[0])

weapon_defs=rootrows('WeaponData.lua','WeaponData')
for ident,rows in weapons.items():
    for row,body in zip(rows,arrayrows(field(wsrc,ident))):
        row['costs']=[int(n) for n in re.findall(r'\d+',field(body,'Costs'))]
        row['description']=description(row['trait']).replace('For Sec. after your Special,','After your Special,')
        row['reveal']=next(iter(strings(field(field(body,'GameStateRequirements'),'RequiredTextLines'))),'')
        row['art']=arts.get('WeaponEnchantment_'+ident.replace('Weapon','')+str(row['index']).zfill(2)+'_Large',row['art'])
weapon_info={ident:{'name':names.get(ident,ident),'cost':integer(weapon_defs.get(ident,''),'UnlockCost'),'resource':string(weapon_defs.get(ident,''),'ResourceName') or 'LockKeys'} for ident in weapons}
mirror_defs=rootrows('MetaUpgradeData.lua','MetaUpgradeData');msrc=(R/'MetaUpgradeData.lua').read_text()
mirror=[]
for row in arrayrows(field(msrc,'MetaUpgradeOrder')):
    for side,ident in enumerate(strings(row)):
        body=mirror_defs[ident];costs=[int(n) for n in re.findall(r'\d+',field(body,'CostTable'))]
        mirror.append({'id':ident,'name':names.get(ident,ident),'pair':len(mirror)//2,'side':side,'art':arts.get(string(body,'Icon'),''),'description':description(ident),'max':len(costs) or integer(body,'MaxInvestment'),'costs':costs})
contract_defs=rootrows('ConditionalItemData.lua','ConditionalItemData')
def inherited(defs,ident,key,seen=None):
    seen=set() if seen is None else seen
    if ident in seen:return ''
    seen.add(ident);fields=topfields(defs.get(ident,''))
    if key in fields:return fields[key]
    for parent in strings(fields.get('InheritFrom','')):
        v=inherited(defs,parent,key,seen)
        if v:return v
    return ''
contractor=[]
for ident,body in contract_defs.items():
    if ident.startswith('Default') or ident not in names:continue
    cost=inherited(contract_defs,ident,'ResourceCost')
    if not cost or not re.fullmatch(r'\d+',cost):continue
    category=inherited(contract_defs,ident,'Slot').strip('"')
    contractor.append({'id':ident,'name':names[ident],'description':description(ident),'cost':int(cost),'resource':inherited(contract_defs,ident,'ResourceName').strip('"') or 'Gems','category':{'Critical':'Work Orders','CosmeticBedroom':'Bedchambers','CosmeticHouse':'Great Hall','CosmeticLounge':'Lounge'}.get(category,'Decorations'),'art':arts.get(inherited(contract_defs,ident,'Icon').strip('"'),'')})
for item in contractor:
    if not item['art']:
        item['art']=arts.get('QuestItemFound','') if item['category']=='Work Orders' else arts.get('Shop_BedroomDecor','')
        item['artKind']='category'
codex=[];codex_defs=rootrows('CodexData.lua','Codex');ordering=rootrows('CodexData.lua','CodexOrdering')
for chapter,body in codex_defs.items():
    for ident,row in children(field(body,'Entries')).items():
        thresholds=[];total=0
        for tier in arrayrows(field(row,'Entries')):
            total+=integer(tier,'UnlockThreshold');thresholds.append({'threshold':total,'story':bool(field(tier,'UnlockGameStateRequirements'))})
        typ=topfields(row).get('UnlockType',topfields(body).get('UnlockType','')).split('.')[-1]
        codex.append({'id':ident,'chapter':chapter,'name':names.get(ident,names.get('Codex_'+ident,ident)),'art':arts.get(string(row,'Image'),''),'tiers':thresholds,'action':{'Interact':'Conversations','Slay':'Defeats','SlayAlt':'Defeats','Boon':'Boon Encounters','Wield':'Escapes Equipped','Collect':'Collected','Unseal':'Unsealed','Fish':'Caught','Enter':'Visits','Summon':'Summons','Mystery':'Story Progress'}.get(typ,'Progress')})
# Lists use dedicated icons / square thumbnails, not letterboxed Codex panels.
for entry in codex:
    person=next((p for p in data_people if p['id']==entry['id']),None)
    source=next((key for key,path in artmap.items() if path==entry['art']),'')
    entry['iconArt']=(person['face'] if person else weapons[entry['id']][0]['art'] if entry['id'] in weapons else arts.get(entry['id'],'') if entry['chapter']=='Fish' else '') or artmap.get(source+'#tile',entry['art'])
# Preserve complete original reveal conditions, including per-run conversation gates.
hidden={};lua_hidden=[]
for weapon,flag,speaker,filename in [
 ('SpearWeapon','AchillesRevealsGuanYuAspect01','Achilles','NPCData.lua'),
 ('SwordWeapon','NyxRevealsArthurAspect01','Nyx','NPCData.lua'),
 ('GunWeapon','ZeusRevealsLuciferAspect01','Zeus','LootData.lua'),
 ('BowWeapon','ArtemisRevealsRamaAspect01','Artemis','LootData.lua'),
 ('ShieldWeapon','ChaosRevealsBeowulfAspect01','Chaos','LootData.lua'),
 ('FistWeapon','MinotaurRevealsGilgameshAspect01','Asterius','EnemyData.lua')]:
    src=(R/filename).read_text(encoding='utf-8-sig');m=re.search(r'\b'+flag+r'\s*=\s*{',src)
    fields=topfields(table_at(src,m.end()-1)[0]);req={k:v for k,v in fields.items() if k.startswith('Required')}
    hidden[weapon]={'flag':flag,'speaker':speaker,'name':weapons[weapon][3]['name']}
    lua_hidden.append('['+json.dumps(weapon)+']={flag='+json.dumps(flag)+',requirements={'+','.join(k+'='+v for k,v in req.items())+'}}')

story_rules=[]
for person in data_people:
    gates=strings(field(field(gift_rows.get(person['id'],''),'UnlockGameStateRequirements'),'RequiredTextLines')) or strings(field(field(gift_rows.get(person['id'],''),'UnlockGameStateRequirements'),'RequiredAnyTextLines'))
    person['milestones']=gates
    for flag in gates[:1]:
        for filename in ['NPCData.lua','LootData.lua','EnemyData.lua']:
            src=(R/filename).read_text(encoding='utf-8-sig');m=re.search(r'\b'+re.escape(flag)+r'\s*=\s*{',src)
            if not m:continue
            fields=topfields(table_at(src,m.end()-1)[0]);req={k:v for k,v in fields.items() if k.startswith('Required')}
            story_rules.append('['+json.dumps(person['id'])+']={'+','.join(k+'='+v for k,v in req.items())+'}')
            break
(B/'live/ThorCatalog.lua').write_text('SaveIgnores.ThorCatalog=true\nThorCatalog={hidden={'+','.join(lua_hidden)+'},story={'+','.join(story_rules)+'}}\n')
# The native list supplies localized requirement labels where available.
rule_labels={}
for qid,body in quests.items():
    for cue in strings(field(field(body,'CompleteGameStateRequirements'),'RequiredPlayed')):rule_labels[cue]=description(qid) or names.get(qid,'Complete the Required Follow-Up Conversation')
    for row in arrayrows(field(body,'DisplayOrder')):
        ident=string(row,'Requirement');label=names.get(string(row,'Text'))
        if ident and label:rule_labels[ident]=label

data={'ruleLabels':rule_labels,'mirror':mirror,'contractor':contractor,'codex':codex,'weaponInfo':weapon_info,'hidden':hidden,'people':data_people,'rewards':rewards,'aliases':aliases,'weapons':weapons,'completionRules':{'bountyMax':int(number('MaxShrinePointThreshold')),'bountyMaxHell':int(number('MaxShrinePointThresholdHardMode'))},'godModeRules':godModeRules,'traitArt':traitArt,'boons':sorted(catalog.values(),key=lambda x:x['name']),'quests':prophecies,'names':names,'art':arts,'textures':artmap,'source':'Installed Hades I game data'}
(A/'data.js').write_text('const DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';')
print(len(catalog),'boons;',sum(bool(x['art']) for x in catalog.values()),'original boon icons;',len(prophecies),'prophecies')
