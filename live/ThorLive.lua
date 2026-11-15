-- Thor Live: read-only Hades I telemetry. Does not change gameplay or saves.
-- Loaded after RoomManager so engine thread/event helpers are available.
Import "../Mods/ThorLive/ThorCatalog.lua"
SaveIgnores = SaveIgnores or {}
SaveIgnores.ThorLiveGeneration = true
ThorLiveGeneration = (ThorLiveGeneration or 0) + 1
local generation = ThorLiveGeneration
local sequence = 0
local feedSerial = 0
local session = tostring({})
local menuStack = {}
local profileReady = false
local dialoguePerson=nil
local menuLabels={ PauseScreen="Paused", SettingsMenu="Settings", MainMenuScreen="Main Menu", ProfileScreen="Save Selection", KeyMappingScreen="Controls" }
local function context(atHome)
  local top=menuStack[#menuStack]
  return {phase=top and "menu" or atHome and "house" or "run",dialoguePerson=dialoguePerson,menu=top and menuLabels[top] or nil,profileSelected=profileReady and top~="MainMenuScreen" and top~="ProfileScreen"}
end

local function quote(s)
  return '"' .. tostring(s):gsub('[%z\1-\31\\"]', function(c)
    local escapes = { ['"']='\\"', ['\\']='\\\\', ['\n']='\\n', ['\r']='\\r', ['\t']='\\t' }
    return escapes[c] or string.format('\\u%04x', string.byte(c))
  end) .. '"'
end
local function encode(v, depth)
  depth = depth or 0
  local t = type(v)
  if t == "nil" then return "null" end
  if t == "boolean" then return v and "true" or "false" end
  if t == "number" then
    if v ~= v or v == math.huge or v == -math.huge then return "null" end
    return tostring(v)
  end
  if t == "string" then return quote(v) end
  if t ~= "table" or depth > 6 then return "null" end
  local parts = {}
  for k, value in pairs(v) do
    if type(k) == "string" or type(k) == "number" then
      parts[#parts + 1] = quote(k) .. ':' .. encode(value, depth + 1)
    end
  end
  return '{' .. table.concat(parts, ',') .. '}'
end
local function emit(data)
  local text = '{"thorLive":1,' .. encode(data):sub(2)
  if type(print)=="function" then print("THORLIVE:"..text);return true end
  return false
end
local progressCache = nil
local progressTick = 0
local function readCall(fn,...)
  if type(fn)~="function" then return nil end
  local ok,value=pcall(fn,...);if ok then return value end
end
-- Catalog sampling is deliberately shared with the four-second progress refresh.
local function eligible(req)
  if type(req)~="table" then return true end
  local clean={};for k,v in pairs(req) do if type(k)=="string" and k:find("^Required") then clean[k]=v end end
  return readCall(IsGameStateEligible,CurrentRun,clean)
end
local counterMaps={RequiredKills="EnemyKills",RequiredEliteAttributeKills="EnemyEliteAttributeKills",RequiredMinNPCInteractions="NPCInteractions",RequiredResourcesMin="Resources",RequiredMinItemInteractions="ItemInteractions"}
local boolMaps={RequiredTextLines="TextLinesRecord",RequiredTraitsTaken="TraitsTaken",RequiredWeaponsUnlocked="WeaponsUnlocked",RequiredSeenRooms="RoomsEntered",RequiredCosmetics="Cosmetics",RequiredTrueFlags="Flags",RequiredCosmeticsAdded="CosmeticsAdded",RequiredClearedWithMetaUpgrades="ClearedWithMetaUpgrades"}
local function ruleSample(req)
  local rows={};if type(req)~="table" then return rows end
  for k,v in pairs(req) do
    if type(k)=="string" and k:find("^Required") then
      local map=counterMaps[k] or boolMaps[k]
      if k=="RequiredClearsWithWeapons" and type(v)=="table" then
        for _,weapon in ipairs(v.Names or {}) do
          local rule={Names={weapon},ShrinePoints=v.ShrinePoints,ClearTime=v.ClearTime}
          rows[#rows+1]={key=k,id=weapon,have=(GameState.TimesClearedWeapon or {})[weapon] or 0,need=1,heat=v.ShrinePoints and v.ShrinePoints+1 or nil,seconds=v.ClearTime,done=eligible({[k]=rule})}
        end
      elseif k=="RequiredPlayed" and type(v)=="table" then
        for _,cue in ipairs(v) do rows[#rows+1]={key=k,id=cue,have=(SpeechRecord or {})[cue] and 1 or 0,need=1,done=eligible({[k]={cue}})} end
      else
      if map and type(v)=="table" then
        for key,target in pairs(v) do
          local id=boolMaps[k] and target or key
          local have=(GameState[map] or {})[id]
          local expected=boolMaps[k] and 1 or target
          local actual=type(have)=="number" and have or have and 1 or 0
          if k=="RequiredSeenRooms" then actual=readCall(HasSeenRoom,id) and 1 or 0 end
          local one={[k]=boolMaps[k] and {target} or {[key]=target}}
          rows[#rows+1]={key=k,id=id,have=actual,need=expected,done=eligible(one)}
        end
      else
        local one={[k]=v}
        -- These clauses are a pair in the engine, so evaluate together.
        if k=="RequiredMaxWeaponUpgrade" then one.RequiredMaxWeaponUpgradeIndex=req.RequiredMaxWeaponUpgradeIndex end
        if k~="RequiredMaxWeaponUpgradeIndex" then
          local have=nil
          if k=="RequiredMinRunsCleared" then have=readCall(GetNumRunsCleared)
          elseif k=="RequiredCodexEntriesMin" then have=readCall(CalcNumCodexEntriesUnlocked)
          elseif k=="RequiredMinBountiesEarned" then have=readCall(GetTotalEarnedBounties)
          elseif k=="RequiredMinCompletedRuns" then have=#(GameState.RunHistory or {})
          elseif k=="RequiredMinUnlockedWeaponEnchantments" then have=readCall(GetNumUnlockedWeaponUpgrades)
          elseif k=="RequiredMinMaxedWeaponEnchantments" then have=readCall(GetNumMaxedWeaponUpgrades)
          elseif k=="RequiredNumCosmeticsMin" then local n=0;for _ in pairs(GameState.CosmeticsAdded or {}) do n=n+1 end;have=n
          elseif k=="RequiredMinSuperLockKeysSpentOnWeapon" then
            have=0;for i,def in ipairs((WeaponUpgradeData or {})[v.Name] or {}) do for level=1,((GameState.WeaponUnlocks or {})[v.Name] or {})[i] or 0 do have=have+((def.Costs or {})[level] or 0) end end
          end
          local refs={};if type(v)=="table" then for _,id in pairs(v) do if type(id)=="string" then refs[#refs+1]=id end end end
          rows[#rows+1]={key=k,refs=refs,have=have,need=type(v)=="number" and v or type(v)=="table" and v.Count or nil,done=eligible(one)}
        end
      end
      end
    end
  end
  return rows
end
local function catalogSample(result)
  result.mirror={};result.weapons={};result.hidden={};result.contractor={};result.codex={};result.bounties={}
  for _,pair in ipairs(MetaUpgradeOrder or {}) do for _,id in ipairs(pair) do
    local selected=readCall(IsMetaUpgradeSelected,id) or false
    local rank=(selected and GameState.MetaUpgrades or GameState.MetaUpgradeState or {})[id] or 0
    local def=(MetaUpgradeData or {})[id] or {};local max=def.MaxInvestment or #(def.CostTable or {})
    result.mirror[id]={selected=selected,active=readCall(IsMetaUpgradeActive,id),rank=rank,effective=readCall(GetNumMetaUpgrades,id),unlocked=(GameState.MetaUpgradesUnlocked or {})[id] or false,max=max,cost=rank<max and readCall(GetMetaUpgradePrice,def,rank) or nil}
  end end
  result.runStats={attempts=#(GameState.RunHistory or {}),clears=readCall(GetNumRunsCleared)}
  result.mirrorInfo={swappable=(GameState.Flags or {}).SwapMetaupgradesEnabled or false,stages=GameState.MetaUpgradeStagesUnlocked,nextKeyCost=MetaUpgradeLockOrder and MetaUpgradeLockOrder.LockedSetCosts and MetaUpgradeLockOrder.LockedSetCosts[(GameState.MetaUpgradeStagesUnlocked or 0)+1]}
  for _,weapon in ipairs({"SwordWeapon","SpearWeapon","ShieldWeapon","BowWeapon","FistWeapon","GunWeapon"}) do
    local w={unlocked=(GameState.WeaponsUnlocked or {})[weapon] or false,aspects={},blood=0,aspectsEnabled=(GameState.Flags or {}).AspectsUnlocked or false}
    for index,def in ipairs((WeaponUpgradeData or {})[weapon] or {}) do
      local level=((GameState.WeaponUnlocks or {})[weapon] or {})[index] or 0
      local canReveal=eligible(def.GameStateRequirements)
      w.aspects[tostring(index)]={rank=level,unlocked=def.StartsUnlocked or level>0,revealed=canReveal,max=def.MaxUpgradeLevel or 5,cost=level<(def.MaxUpgradeLevel or 5) and (def.Costs or {})[level+1] or nil,equipped=readCall(IsWeaponUpgradeEquipped,weapon,index),disabled=readCall(IsBuyWeaponUpgradeDisabled,weapon,index) or readCall(IsUpgradeWeaponUpgradeDisabled,weapon,index)}
      for i=1,level do w.blood=w.blood+((def.Costs or {})[i] or 0) end
    end
    result.weapons[weapon]=w
    local h=ThorCatalog and ThorCatalog.hidden and ThorCatalog.hidden[weapon]
    if h then result.hidden[weapon]={revealed=(GameState.TextLinesRecord or {})[h.flag] and true or false,eligible=eligible(h.requirements),rules=ruleSample(h.requirements)} end
    local bosses={};local last=readCall(GetLastClearedShrinePointThreshold,weapon)
    local record=(GameState.RecordLastClearedShrineReward or {})[weapon] or {}
    for _,room in ipairs({"A_Boss01","B_Boss01","C_Boss01","D_Boss01"}) do
      -- Furies use A_Boss01 in the actual ShrineClearData; use its authoritative list below.
      bosses[room]=record[room] or {}
    end
    if ShrineClearData and ShrineClearData.BossRoomNames then bosses={};for _,room in ipairs(ShrineClearData.BossRoomNames) do bosses[room]=record[room] or {} end end
    result.bounties[weapon]={last=last,records=bosses,bestHeat=(GameState.WeaponRecordsShrinePoints or {})[weapon],clears=(GameState.WeaponRecords or {})[weapon]}
  end
  for id,def in pairs(ConditionalItemData or {}) do
    if type(id)=="string" and not id:find("^Default") and type(def)=="table" then
      local status=(GameState.Cosmetics or {})[id]
      local owned=(GameState.CosmeticsAdded or {})[id] or status~=nil and status~=false
      result.contractor[id]={owned=owned,available=eligible(def.GameStateRequirements),cost=def.ResourceCost,resource=def.ResourceName,rules=ruleSample(def.GameStateRequirements)}
    end
  end
  for chapter,def in pairs(Codex or {}) do
    for id,entry in pairs(def.Entries or {}) do
      local status=((CodexStatus or {})[chapter] or {})[id] or {};local tiers={};local threshold=0;local count=0
      for i,tier in ipairs(entry.Entries or {}) do
        threshold=threshold+(tier.UnlockThreshold or 0)
        local opened=(status[i] or {}).Unlocked or false;if opened then count=count+1 end
        tiers[tostring(i)]={unlocked=opened,threshold=threshold,rules=tier.UnlockGameStateRequirements and ruleSample(tier.UnlockGameStateRequirements) or nil}
      end
      result.codex[id]={amount=status.Amount or 0,known=status[1] and status[1].Unlocked or false,complete=count==#(entry.Entries or {}),count=count,tiers=tiers}
    end
  end
  local floor=0;if (GameState.Flags or {}).HardMode then for _,v in pairs(HeroData and HeroData.DefaultHero and HeroData.DefaultHero.HardModeForcedMetaUpgrades or {}) do floor=floor+v end end
  result.bountyInfo={minimumHeat=floor}
  result.collections={fish=GameState.TotalCaughtFish or {},heldFish=GameState.CaughtFish or {},runs=GameState.CompletedRuns or GameState.ClearedRuns or 0}
end
local function bossesSample()
  local rows={};local count=0
  for _,unit in pairs(ActiveEnemies or {}) do
    if type(unit)=="table" and not unit.IsDead and (unit.IsBoss or unit.UseBossHealthBar) and type(unit.Health)=="number" then
      count=count+1;if count>3 then break end
      rows[tostring(count)]={id=unit.Name,health=unit.Health,max=unit.MaxHealth,phase=unit.CurrentPhase,invulnerable=type(unit.InvulnerableFlags)=="table" and next(unit.InvulnerableFlags)~=nil or false}
    end
  end
  return rows
end

local function peopleSample()
  local result={people={},rewards={}}
  for id,def in pairs(GiftData or {}) do
    if type(id)=="string" and not id:find("Default") and type(def)=="table" then
      local record=(GameState.Gift or {})[id] or {}
      local level=readCall(GetGiftLevel,id) or record.Value or 0
      local p={level=level,maximum=def.Maximum,limit=readCall(GetMaxGiftLevel,id),lockedAt=readCall(GetLockedLevel,id),met=level>0 or (GameState.NPCInteractions or {})[id]~=nil or (GameState.LootPickups or {})[id]~=nil,giftedThisRun=(CurrentRun.GiftRecord or {})[id] or false,resource=readCall(GetNextGiftResource,id),amount=readCall(GetNextGiftResourceQuantity,id),here=false}
      local req=def.UnlockGameStateRequirements or {};local done,total=0,0
      for _,flag in ipairs(req.RequiredTextLines or {}) do total=total+1;if (GameState.TextLinesRecord or {})[flag] then done=done+1 end end
      if req.RequiredAnyTextLines then
        total=total+1;for _,flag in ipairs(req.RequiredAnyTextLines) do if (GameState.TextLinesRecord or {})[flag] then done=done+1;break end end
      end
      p.storyDone=done;p.storyTotal=total;p.rules=ruleSample(req);p.storyRules=ruleSample(ThorCatalog and ThorCatalog.story and ThorCatalog.story[id])
      result.people[id]=p
      for step,row in pairs(def) do
        if type(step)=="number" and type(row)=="table" and row.Gift then
          local reward=row.Gift;local owned=readCall(IsKeepsakeUnlocked,reward)
          if owned==nil then owned=level>=step end
          local assist=TraitData and TraitData[reward] and TraitData[reward].Slot=="Assist"
          local rank=owned and readCall(assist and GetAssistKeepsakeLevel or GetKeepsakeLevel,reward) or nil
          result.rewards[reward]={owned=owned,equipped=GameState.LastAwardTrait==reward or GameState.LastAssistTrait==reward,rank=rank,chambers=owned and not assist and readCall(GetKeepsakeChambersToNextLevel,reward) or nil,progress=owned and not assist and readCall(GetKeepsakeProgress,reward) or nil,upgradeCost=owned and assist and rank and rank<5 and readCall(GetAssistKeepsakeUpgradeCost,reward) or nil}
        end
      end
    end
  end
  for _,unit in pairs(ActiveEnemies or {}) do
    if type(unit)=="table" then
      local id=readCall(GetGenusName,unit) or unit.Name;local p=result.people[id]
      if p and not unit.IsDead then
        p.here=true;p.met=true;p.talkAvailable=unit.NextInteractLines~=nil
        p.giftAllowed=readCall(CanReceiveGift,unit)
      end
    end
  end
  if CurrentLootData and readCall(IsScreenOpen,"BoonMenu") then
    local p=result.people[CurrentLootData.Name]
    if p then p.met=true;p.here=true;p.giftAllowed=false end
  end
  return result
end
local function progressSample()
  local result={ quests={}, traitsTaken={} }
  local catalogOk,catalogError=pcall(catalogSample,result);result.catalogReady=catalogOk
  local ok,people=pcall(peopleSample);if ok then result.people=people.people;result.rewards=people.rewards end
  for id,value in pairs(GameState.TraitsTaken or {}) do
    if value then result.traitsTaken[id]=true end
  end
  for _,id in ipairs(QuestOrderData or {}) do
    local q=QuestData and QuestData[id]
    if q then
      local claimed=(GameState.QuestStatus or {})[id]=="CashedOut"
      local ok,unlocked=pcall(IsGameStateEligible,CurrentRun,q,q.UnlockGameStateRequirements)
      if claimed or (ok and unlocked) then
        local completeOk,complete=pcall(IsGameStateEligible,CurrentRun,q,q.CompleteGameStateRequirements)
        result.quests[id]={ unlocked=true, rules=ruleSample(q.CompleteGameStateRequirements), status=claimed and "claimed" or completeOk and (complete and "complete" or "active") or "unknown" }
      end
    end
  end
  return result
end
local function offerSample()
  local result={active=false,items={}}
  if type(IsScreenOpen)=="function" and IsScreenOpen("BoonMenu") and CurrentLootData then
    result.active=true
    result.source=CurrentLootData.Name
    result.id=CurrentLootData.ObjectId
    result.stackOnly=CurrentLootData.StackOnly or false
    for k,item in pairs(CurrentLootData.UpgradeOptions or {}) do
      local level=nil
      if type(GetTraitNameCount)=="function" and CurrentRun and CurrentRun.Hero then local ok,v=pcall(GetTraitNameCount,CurrentRun.Hero,item.ItemName);if ok then level=v end end
      result.items[tostring(k)]={ItemName=item.ItemName,Rarity=item.Rarity,Type=item.Type,TraitToReplace=item.TraitToReplace,Blocked=item.Blocked or false,CurrentLevel=level,NextLevel=CurrentLootData.StackOnly and level and level+(CurrentLootData.StackNum or 1) or nil}
    end
  end
  return result
end
local function sample()
  local run = CurrentRun
  local hero = run and run.Hero
  sequence=sequence+1
  if not profileReady or not hero or not GameState or menuStack[#menuStack]=="MainMenuScreen" or menuStack[#menuStack]=="ProfileScreen" then
    return {session=session,sequence=sequence,exporter="1.8",contextOnly=true,context={phase="menu",menu=menuLabels[menuStack[#menuStack]] or "Main Menu",profileSelected=false}}
  end
  local room = CurrentDeathAreaRoom or run.CurrentRoom or {}
  local map = type(GetMapName)=="function" and GetMapName({}) or room.Name
  local traits, weapons, resources = {}, {}, {}
  for k,t in pairs(hero.Traits or {}) do
    if type(t) == "table" and t.Name then
      traits[tostring(k)] = { Name=t.Name, Rarity=t.Rarity, Slot=t.Slot,
        StackNum=t.StackNum, Hidden=t.Hidden, RemainingUses=t.RemainingUses }
    end
  end
  for k,v in pairs(hero.Weapons or {}) do if v then weapons[k] = true end end
  for k,v in pairs(GameState.Resources or {}) do if type(v)=="number" then resources[k]=v end end
  local atHome = CurrentDeathAreaRoom ~= nil or tostring(map or ''):find('DeathArea') ~= nil or map == 'RoomPreRun'
  local lastStands = 0
  for _ in pairs(hero.LastStands or {}) do lastStands=lastStands+1 end
  local godMode={enabled=ConfigOptionCache and ConfigOptionCache.EasyMode or false,level=GameState.EasyModeLevel}
  if godMode.enabled and type(CalcEasyModeMultiplier)=="function" then
    local ok,v=pcall(CalcEasyModeMultiplier);if ok and type(v)=="number" then godMode.resistance=1-v end
  end
  local equipment={}
  local weaponName=nil
  if type(GetEquippedWeapon)=="function" then local ok,v=pcall(GetEquippedWeapon);if ok and type(v)=="string" then weaponName=v end end
  if not weaponName then for _,w in ipairs({"SwordWeapon","SpearWeapon","ShieldWeapon","BowWeapon","FistWeapon","GunWeapon"}) do if hero.Weapons and hero.Weapons[w] then weaponName=w;break end end end
  if weaponName then
    equipment.weapon=weaponName
    equipment.aspectIndex=((GameState.LastWeaponUpgradeData or {})[weaponName] or {}).Index or 1
    local row=WeaponUpgradeData and WeaponUpgradeData[weaponName] and WeaponUpgradeData[weaponName][equipment.aspectIndex]
    if row then equipment.aspectTrait=row.TraitName or row.RequiredInvestmentTraitName;equipment.image=row.Image end
    if type(GetWeaponUpgradeLevel)=="function" then local ok,v=pcall(GetWeaponUpgradeLevel,weaponName,equipment.aspectIndex);if ok then equipment.level=v end end
  end
  local flags={}
  for k,v in pairs(run.BlockTimerFlags or {}) do if v then flags[tostring(k)]=true end end
  local inPause=false;for _,id in ipairs(menuStack) do if id=="PauseScreen" then inPause=true end end
  local clock={blocked=next(flags)~=nil or inPause,flags=flags}
  if inPause then flags.PauseScreen=true end
  local encounter=room.Encounter or {}
  local paused = false
  if type(IsScreenOpen) == "function" then paused = IsScreenOpen("PauseScreen") or false end
  progressTick=progressTick+1
  if progressCache==nil or progressTick%8==1 then
    local ok,value=pcall(progressSample)
    if ok then progressCache=value end
  end
  return { session=session, sequence=sequence, exporter="1.8", paused=paused or menuStack[#menuStack]=="PauseScreen", context=context(atHome),
    header={ map=map, location=atHome and "Location_Home" or "Location_Run",
      heat=run.ShrinePointsCache or GameState.SpentShrinePointsCache or 0 },
    room={ Name=map, RoomSetName=room.RoomSetName, ResultText=room.ResultText, encounter=encounter.Name, completed=encounter.Completed, reward=room.ChosenRewardType, biomeDepth=run.BiomeDepthCache },
    bosses=bossesSample(),godMode=godMode,equipment=equipment,timer=clock,runToken=session..":"..tostring(run),
    depth=atHome and 0 or run.RunDepthCache or 0, time=run.GameplayTime or 0, money=run.Money or 0,
    keepsake=GameState.LastAwardTrait, traits=traits, resources=resources,
    heroWeapons=weapons, heroHealth=hero.Health, heroMaxHealth=hero.MaxHealth,
    lastStands=lastStands, progress=progressCache, offers=offerSample() }
end
local function feed(serial)
  local failures = 0
  while generation == ThorLiveGeneration and serial == feedSerial do
    local ok, result = pcall(function()
      local data = sample()
      if data then return emit(data) end
      return true
    end)
    if not ok or not result then failures=failures+1 else failures=0 end
    if failures >= 3 then return end -- Never let telemetry errors affect play.
    if type(waitScreenTime)=="function" then waitScreenTime(0.5) else wait(0.5) end
  end
end
local function startFeed()
  feedSerial=feedSerial+1
  thread(feed,feedSerial)
end
local function emitCurrent()
  if generation~=ThorLiveGeneration then return end
  pcall(function() local value=sample();if value then emit(value) end end)
end
for id,_ in pairs(menuLabels) do
  local menuId=id
  if type(OnMenuOpened)=="function" then
    OnMenuOpened { menuId, function()
      if generation~=ThorLiveGeneration then return end
      for i=#menuStack,1,-1 do if menuStack[i]==menuId then table.remove(menuStack,i) end end
      if menuId=="MainMenuScreen" or menuId=="ProfileScreen" then profileReady=false end
      table.insert(menuStack,menuId);emitCurrent()
    end }
  end
  if type(OnMenuCloseFinished)=="function" then
    OnMenuCloseFinished { menuId, function()
      if generation~=ThorLiveGeneration then return end
      for i=#menuStack,1,-1 do if menuStack[i]==menuId then table.remove(menuStack,i) end end
      emitCurrent()
    end }
  end
end
if type(PlayTextLines)=="function" then
  local original=PlayTextLines
  PlayTextLines=function(source,lines,...)
    local marked=not PlayingTextLines and type(source)=="table" and type(lines)=="table"
    if marked then dialoguePerson=readCall(GetGenusName,source) or source.Name;emitCurrent() end
    local function pack(...) return {n=select('#',...),...} end
    local values=pack(original(source,lines,...))
    if marked then dialoguePerson=nil;emitCurrent() end
    return table.unpack(values,1,values.n)
  end
end
OnAnyLoad { function() dialoguePerson=nil;profileReady=true;menuStack={};progressCache=nil;progressTick=0;startFeed() end }
startFeed()
