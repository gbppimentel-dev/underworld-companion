'use strict';
// A fixed set of finite, observable milestones. Never infer completion from resources,
// visibility, UI spoiler settings, an equipped loadout or the selected shopping plan.
function completionSummary(state){
 const p=state.progress||{},groups=[],clamp=(v,max)=>Math.min(max,Math.max(0,Number(v)||0));
 const add=(id,label,done,total,unit)=>groups.push({id,label,done:clamp(done,total),total,unit});
 const liveTraits=new Set(Object.values(state.traits||{}).map(t=>DATA.aliases[t.Name]||t.Name));
 add('boons','Boon Discoveries',DATA.boons.filter(b=>p.traitsTaken?.[b.id]||liveTraits.has(b.id)).length,DATA.boons.length,'different boons');
 add('prophecies','Fated List',DATA.quests.reduce((n,q)=>n+({claimed:2,complete:1}[p.quests?.[q.id]?.status]||0),0),DATA.quests.length*2,'fulfilment + reward collection');
 const people=DATA.people.filter(person=>!person.infinite);
 add('people','Relationships',people.reduce((n,m)=>n+clamp(p.people?.[m.id]?.level,m.maximum),0),people.reduce((n,m)=>n+m.maximum,0),'hearts');
 let weaponDone=0,weaponTotal=0;
 for(const [id,aspects] of Object.entries(DATA.weapons)){
  const w=p.weapons?.[id]||{};weaponTotal++;weaponDone+=w.unlocked?1:0;
  for(const m of aspects){const max=m.costs.length||5;weaponTotal+=max;weaponDone+=clamp(w.aspects?.[m.index]?.rank,max);}
 }
 add('weapons','Weapons & Aspects',weaponDone,weaponTotal,'weapon unlocks + aspect ranks');
 add('mirror','Mirror of Night',DATA.mirror.reduce((n,m)=>n+clamp(p.mirror?.[m.id]?.rank,m.max),0),DATA.mirror.reduce((n,m)=>n+m.max,0),'purchased ranks on both sides');
 for(const [slot,label,max,id] of [['Keepsake','Keepsakes',3,'keepsakes'],['Assist','Companions',5,'companions']]){
  const rows=DATA.rewards.filter(r=>r.slot===slot);
  add(id,label,rows.reduce((n,m)=>{const s=p.rewards?.[m.id];return n+(s?.owned?Math.max(1,clamp(s.rank,max)):0);},0),rows.length*max,'owned ranks');
 }
 add('contractor','House Contractor',DATA.contractor.filter(m=>p.contractor?.[m.id]?.owned).length,DATA.contractor.length,'commissioned orders');
 add('codex','Codex',DATA.codex.reduce((n,m)=>n+clamp(p.codex?.[m.id]?.count,m.tiers.length),0),DATA.codex.reduce((n,m)=>n+m.tiers.length,0),'unlocked entries');
 const fish=DATA.codex.filter(m=>m.chapter==='Fish');
 add('collections','Fish Collection',fish.filter(m=>(p.collections?.fish?.[m.id]||0)>0).length,fish.length,'species caught');
 const min=Number(p.bountyInfo?.minimumHeat)||0,max=min>0?DATA.completionRules.bountyMaxHell:DATA.completionRules.bountyMax;
 const rooms=['A_Boss','B_Boss01','C_Boss01','D_Boss01'];let bountyDone=0;
 for(const id of Object.keys(DATA.weapons))for(const room of rooms)for(let heat=min;heat<=max;heat++)if(p.bounties?.[id]?.records?.[room]?.[heat])bountyDone++;
 add('bounties','Boss Bounties',bountyDone,Object.keys(DATA.weapons).length*rooms.length*(max-min+1),'weapon / boss / Heat rewards');
 const total=groups.reduce((n,g)=>n+g.total,0),done=groups.reduce((n,g)=>n+g.done,0);
 const ready=p.catalogReady!==false&&['quests','traitsTaken','people','rewards','weapons','mirror','contractor','codex','collections','bounties'].every(k=>p[k]&&typeof p[k]==='object');
 return {ready,groups,total,done,percent:done===total?100:Math.min(99.9,Math.floor(done/total*1000)/10)};
}
function updateCompletion(){
 const el=document.querySelector('#completion-strip');if(!el)return;
 el.hidden=page!=='run'||!profileLinked()||snapshot.context?.phase==='menu'||!!snapshot.context?.dialoguePerson;
 if(el.hidden)return;
 const s=completionSummary(snapshot),signature=JSON.stringify([s.ready,s.done,s.total]);if(signature===updateCompletion.signature&&el.innerHTML)return;
 updateCompletion.signature=signature;
 el.innerHTML=`<button class="completion-bar" onclick="showCompletion()" aria-label="${s.ready?s.percent.toFixed(1)+'% companion completion':'Completion syncing'}"><span class="completion-label">Completion</span><span class="completion-track"><i style="width:${s.ready?s.percent:0}%"></i></span><strong>${s.ready?s.percent.toFixed(1)+'%':'Syncing'}</strong></button>`;
}
function showCompletion(){
 const scroll=detail.scrollTop||0,s=completionSummary(snapshot);detailKind='completion';detailId=null;
 detail.innerHTML=`<button class="close subtle-btn" onclick="detail.close()">Close ×</button><h2>Overall Completion</h2><p>${s.ready?`<strong>${s.percent.toFixed(1)}%</strong> · ${num(s.done)} / ${num(s.total)} milestones`:'Waiting for the full completion feed from Hades.'}</p><p class="small muted">Fixed goals include locked and undiscovered content, so discovering a new goal does not move the finish line. This is the companion’s tracked completion, not Steam’s achievement percentage. Resources and repeatable gifts do not count.</p>${s.groups.map(g=>`<button class="completion-category" onclick="openCompletionCategory('${g.id}')"><span><strong>${g.label}</strong><small>${g.unit}</small><span class="meter"><i style="width:${g.done/g.total*100}%"></i></span></span><b>${num(g.done)} / ${num(g.total)}</b></button>`).join('')}`;
 if(!detail.open)detail.showModal();detail.scrollTop=scroll;
}
function openCompletionCategory(id){detail.close();if(id==='boons'){view='Not Acquired';tab('boons');return;}progressSection=id;tab('progress');}
