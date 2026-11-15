"""Isolated engine-event fixtures. Requires Lupa's Lua 5.2 runtime."""
import json
from pathlib import Path
from lupa.lua52 import LuaRuntime
lua=LuaRuntime(unpack_returned_tuples=True)
frames=[]
lua.globals().capture=lambda value: frames.append(json.loads(value.removeprefix('THORLIVE:')))
lua.execute('''
function Import() end
opened={};closed={};threads={};screens={}
function print(value) capture(value) end
function OnMenuOpened(e) opened[e[1]]=e[2] end
function OnMenuCloseFinished(e) closed[e[1]]=e[2] end
function OnAnyLoad(e) loaded=e[1] end
function thread(fn,...) local c=coroutine.create(fn);threads[#threads+1]=c;assert(coroutine.resume(c,...)) end
function waitScreenTime() coroutine.yield() end
function wait() coroutine.yield() end
function IsScreenOpen(id) return screens[id] or false end
function GetMapName() return 'RoomPreRun' end
function GetEquippedWeapon() return 'FistWeapon' end
function GetWeaponUpgradeLevel() return 2 end
function CalcEasyModeMultiplier() return .5 end
function GetTraitNameCount() return 2 end
ConfigOptionCache={EasyMode=true}
WeaponUpgradeData={FistWeapon={{TraitName='FistBaseUpgradeTrait',Image='Codex_Portrait_Fist'}}}
CurrentRun={Hero={Health=80,MaxHealth=100,Weapons={FistWeapon=true},Traits={}},BlockTimerFlags={HandleLootPickup=true}}
GameState={Resources={},LastWeaponUpgradeData={},EasyModeLevel=15}
''')
lua.execute("""
function PlayTextLines(source,lines,extra) assert(extra=='preserved');coroutine.yield('dialogue');return 'done',nil,3 end
function IsTextLineEligible() error('telemetry must not re-evaluate dialogue RNG') end
""")
lua.execute((Path(__file__).resolve().parents[1]/'live/ThorLive.lua').read_text())
assert frames[-1]['context']['profileSelected'] is False
assert 'traits' not in frames[-1]
lua.execute('loaded()')
f=frames[-1]
assert f['context']['profileSelected'] is True
assert f['godMode']['resistance']==.5 and f['equipment']['level']==2
lua.execute("opened.PauseScreen()")
assert frames[-1]['context']['menu']=='Paused'
assert frames[-1]['context']['profileSelected'] is True
lua.execute("opened.SettingsMenu();closed.SettingsMenu()")
assert frames[-1]['context']['menu']=='Paused'
lua.execute("closed.PauseScreen();opened.MainMenuScreen();opened.SettingsMenu()")
assert frames[-1]['context']['profileSelected'] is False
assert 'traits' not in frames[-1]
lua.execute("closed.SettingsMenu();closed.MainMenuScreen();opened.ProfileScreen()")
assert frames[-1]['context']['profileSelected'] is False
lua.execute("loaded();screens.BoonMenu=true;CurrentLootData={Name='StackUpgrade',StackOnly=true,StackNum=2,UpgradeOptions={{ItemName='AthenaWeaponTrait'}}};opened.PauseScreen()")
f=frames[-1]
assert f['offers']['stackOnly'] is True
assert f['offers']['items']['1']['CurrentLevel']==2
assert f['offers']['items']['1']['NextLevel']==4
print('PASS: pre-save gate, loaded profile, nested menus, return-to-menu privacy, God Mode, equipment and Pom levels')

# People and gifts use the game accessors, not guessed heart limits.
lua.execute("""
GiftData={NPC_Achilles_01={Maximum=9,Locked=7,UnlockGameStateRequirements={RequiredTextLines={'favorA','favorB'}},[1]={Gift='DirectionalArmorTrait'}}}
GameState.Gift={NPC_Achilles_01={Value=2}}
GameState.NPCInteractions={NPC_Achilles_01=3}
GameState.TextLinesRecord={favorA=true}
TraitData={DirectionalArmorTrait={Slot='Keepsake'}}
function GetGiftLevel(id) return GameState.Gift[id].Value end
function GetMaxGiftLevel(id) return 6 end
function GetLockedLevel(id) return 7 end
function GetNextGiftResource() return 'GiftPoints' end
function GetNextGiftResourceQuantity() return 1 end
function IsKeepsakeUnlocked() return true end
function GetKeepsakeLevel() return 2 end
function GetKeepsakeChambersToNextLevel() return 13 end
function GetKeepsakeProgress() return .74 end
function GetGenusName(unit) return unit.Name end
function CanReceiveGift() return false end
ActiveEnemies={{Name='NPC_Achilles_01',NextInteractLines={Name='someConversation'}}}
loaded()
""")
f=frames[-1]['progress'];p=f['people']['NPC_Achilles_01'];r=f['rewards']['DirectionalArmorTrait']
assert p['level']==2 and p['limit']==6 and p['met'] and p['here']
assert p['storyDone']==1 and p['storyTotal']==2 and p['talkAvailable']
assert p['giftAllowed'] is False and r['rank']==2 and r['chambers']==13
assert r['owned'] and r['progress']==.74
print('PASS: live relationship limits, story-step counters, NPC presence, gift restrictions, keepsake rank and encounters remaining')
lua.execute("""
MetaUpgradeOrder={{'A','B'}}
MetaUpgradeData={A={CostTable={10,20,30}},B={CostTable={4,8}}}
GameState.MetaUpgrades={A=1};GameState.MetaUpgradeState={B=2};GameState.MetaUpgradesUnlocked={A=true,B=true}
GameState.Flags={AspectsUnlocked=true};GameState.WeaponsUnlocked={FistWeapon=true}
GameState.WeaponUnlocks={FistWeapon={[1]=2}}
WeaponUpgradeData={FistWeapon={{Costs={1,2,3,4,5},MaxUpgradeLevel=5,StartsUnlocked=true}}}
function IsMetaUpgradeSelected(id) return id=='A' end
function IsMetaUpgradeActive(id) return id=='A' end
function GetNumMetaUpgrades(id) return id=='A' and 1 or 0 end
function GetMetaUpgradePrice(def,rank) assert(type(def)=='table');return def.CostTable[rank+1] end
function IsGameStateEligible(run,req)
 for _,id in pairs(req.RequiredSeenRooms or {}) do if not HasSeenRoom(id) then return false end end
 for _,id in pairs(req.RequiredTextLines or {}) do if not GameState.TextLinesRecord[id] then return false end end
 return true
end
function HasSeenRoom(id) return id=='A_Boss' end
GameState.Cosmetics={Purchased='visible'};GameState.CosmeticsAdded={Purchased=true}
ConditionalItemData={Purchased={ResourceName='Gems',ResourceCost=15,GameStateRequirements={RequiredSeenRooms={'A_Boss'}}}}
Codex={Items={Entries={Coin={Entries={{},{UnlockThreshold=5}},UnlockType='Collect'}}}}
CodexStatus={Items={Coin={Amount=3,[1]={Unlocked=true}}}}
GameState.TotalCaughtFish={Fish_Tartarus_Rare_01=2};GameState.CaughtFish={}
ActiveEnemies={boss={Name='Harpy',IsBoss=true,Health=700,MaxHealth=1400,CurrentPhase=2,InvulnerableFlags={Shield=true}}}
loaded()
""")
f=frames[-1];p=f['progress']
assert p['catalogReady'] is True
assert p['mirror']['A']['cost']==20 and p['mirror']['A']['rank']==1
assert p['mirror']['B']['rank']==2 and p['mirror']['B']['effective']==0
assert p['weapons']['FistWeapon']['blood']==3
assert p['contractor']['Purchased']['owned'] is True
r=p['contractor']['Purchased']['rules']['1'];assert r['have']==1 and r['done'] is True
assert p['codex']['Coin']['count']==1 and p['codex']['Coin']['tiers']['2']['threshold']==5
assert p['collections']['fish']['Fish_Tartarus_Rare_01']==2
assert f['bosses']['1']['health']==700 and f['bosses']['1']['phase']==2
lua.execute("dialogueThread=coroutine.create(function() return PlayTextLines({Name='NPC_Achilles_01'},{Name='test'},'preserved') end);assert(coroutine.resume(dialogueThread))")
assert frames[-1]['context']['dialoguePerson']=='NPC_Achilles_01'
lua.execute("local ok,a,b,c=coroutine.resume(dialogueThread);assert(ok and a=='done' and b==nil and c==3)")
assert 'dialoguePerson' not in frames[-1]['context']
print('PASS: rank/prices, alternate Mirror investment, weapon Blood, purchased decorations, room eligibility, Codex tiers, fish totals, boss state and yielding dialogue return preservation')
