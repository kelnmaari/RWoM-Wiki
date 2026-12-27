= Altar of Aspects &amp; Metamagic Aspects =

Quest rewards grant '''Unknown Aspects''' (<code>TM_MM_UnknownAspect</code>). Decipher them at the '''Altar of Aspects''' (<code>TM_MM_AltarOfAspects</code>, 2×2) to unlock them permanently in your colony's shared Aspect Library. Any colonist can visit the Altar to drag-and-drop unlocked Aspects onto their abilities. Equipped Aspects remain visible in the library with clear labels showing '''which pawn and which spell''' currently holds each copy.

== Buildings &amp; Items ==
{| class="wikitable sortable"
! Icon !! Name !! DefName !! Size !! Cost !! Power !! Research !! Description
|-
| [[File:MM_TM_MM_AltarOfAspects.png|40px|center]] || '''Altar Of Aspects''' || <code>TM_MM_AltarOfAspects</code> || (2,2) || 60 Steel, 40 RawMagicyte, 15 Gold || — || — || An inscribed arcane altar holding the colony's shared Aspect Library. Decipher Unknown Aspects here to unlock new Metamagic Aspects, then send any pawn to drag-and-drop unlocked Aspects into their ability slots.
|}

{| class="wikitable sortable"
! Icon !! Name !! DefName !! Value !! Mass !! Description
|-
| [[File:MM_TM_MM_UnknownAspect.png|40px|center]] || '''Unknown Aspect''' || <code>TM_MM_UnknownAspect</code> || 650 || 0.4 || An enigmatic arcane imprint sealed in shifting runes. Bring it to an Altar of Aspects to decipher it and permanently add the revealed Aspect to your colony's Aspect Library.
|}


== All 18 Metamagic Aspects ==
{| class="wikitable sortable"
! Aspect !! DefName !! Class !! Color !! Base Modifiers !! Description
|-
| '''Pyre''' || <code>TM_MM_PyreElement</code> || Element || <span style="color:#f97316;">■</span> #f97316 || +20% Flame, Mana Cost +15%, Stamina Cost +15% || Infuses a damaging ability with searing flame, adding bonus fire damage at slightly increased resource cost.
|-
| '''Crush''' || <code>TM_MM_BluntElement</code> || Element || <span style="color:#cbd5e1;">■</span> #cbd5e1 || +25% Blunt, Warmup -5%, Mana Cost +20%, Stamina Cost +20% || Hardens the cast into kinetic force, adding heavy blunt bonus damage and trimming warmup slightly.
|-
| '''Frost''' || <code>TM_MM_FrostElement</code> || Element || <span style="color:#38bdf8;">■</span> #38bdf8 || +15% Frostbite, Mana Cost +15%, Stamina Cost +15% || Infuses a damaging ability with biting frost, adding bonus frostbite damage at slightly increased resource cost.
|-
| '''Blight''' || <code>TM_MM_AcidElement</code> || Element || <span style="color:#84cc16;">■</span> #84cc16 || +20% AcidBurn, Cooldown +10%, Mana Cost +15%, Stamina Cost +15% || Coats an ability's impact in corrosive venom, adding bonus acid burn damage with slightly higher cost and cooldown.
|-
| '''Storm''' || <code>TM_MM_StormElement</code> || Element || <span style="color:#a78bfa;">■</span> #a78bfa || +20% EMP, Mana Cost +20%, Stamina Cost +20% || Infuses a damaging ability with crackling lightning energy, adding bonus EMP shock damage at increased resource cost.
|-
| '''Tremor''' || <code>TM_MM_StunElement</code> || Element || <span style="color:#facc15;">■</span> #facc15 || +15% Stun, Cooldown +15%, Mana Cost +20%, Stamina Cost +20% || Adds a concussive shockwave that inflicts bonus stun damage, at increased cost and cooldown.
|-
| '''Reach''' || <code>TM_MM_ReachImpact</code> || Impact || <span style="color:#eab308;">■</span> #eab308 || Range +35%, Mana Cost +15%, Stamina Cost +15% || Extends effective cast range by 35%, increasing resource cost by 15%.
|-
| '''Expansion''' || <code>TM_MM_BroadImpact</code> || Impact || <span style="color:#f59e0b;">■</span> #f59e0b || Radius +35%, Cooldown +25% || Widens explosion and area-of-effect radii by 35%, at the cost of a 25% longer cooldown.
|-
| '''Potency''' || <code>TM_MM_HeavyImpact</code> || Impact || <span style="color:#ef4444;">■</span> #ef4444 || Damage +25%, Cooldown +15%, Mana Cost +30%, Stamina Cost +30% || Amplifies ability damage by 25%, at the cost of 30% higher resource cost and 15% longer cooldown.
|-
| '''Precision''' || <code>TM_MM_FocusImpact</code> || Impact || <span style="color:#fb923c;">■</span> #fb923c || Damage +30%, Range +10%, Radius -25% || Condenses energy tightly (+30% damage, +10% range) at the expense of area radius (-25%).
|-
| '''Wave''' || <code>TM_MM_TideImpact</code> || Impact || <span style="color:#fbbf24;">■</span> #fbbf24 || Damage -15%, Radius +55%, Mana Cost +20%, Stamina Cost +20% || Spreads energy across a wide front (+55% area radius), reducing damage (-15%) and raising cost (+20%).
|-
| '''Cataclysm''' || <code>TM_MM_OverloadImpact</code> || Impact || <span style="color:#dc2626;">■</span> #dc2626 || Damage +40%, Radius +20%, Cooldown +40%, Mana Cost +50%, Stamina Cost +50% || Unleashes massive force (+40% damage, +20% area), heavily taxing resources (+50%) and cooldown (+40%).
|-
| '''Conservation''' || <code>TM_MM_FrugalAether</code> || Aether || <span style="color:#34d399;">■</span> #34d399 || Damage -10%, Mana Cost -25%, Stamina Cost -25% || Reduces mana and stamina cost by 25%, slightly lowering ability damage (-10%).
|-
| '''Swiftcast''' || <code>TM_MM_SwiftAether</code> || Aether || <span style="color:#22d3ee;">■</span> #22d3ee || Warmup -50%, Mana Cost +35%, Stamina Cost +35% || Halves ability cast warmup time (-50%), increasing resource cost by 35%.
|-
| '''Haste''' || <code>TM_MM_FluxAether</code> || Aether || <span style="color:#60a5fa;">■</span> #60a5fa || Cooldown -25%, Mana Cost +25%, Stamina Cost +25% || Shortens ability cooldown by 25%, increasing resource cost by 25%.
|-
| '''Equilibrium''' || <code>TM_MM_CalmAether</code> || Aether || <span style="color:#2dd4bf;">■</span> #2dd4bf || Damage -10%, Warmup -15%, Cooldown -15%, Mana Cost -15%, Stamina Cost -15% || Harmonizes flow (-15% cost, -15% warmup, -15% cooldown), modestly reducing raw damage (-10%).
|-
| '''Thrift''' || <code>TM_MM_AsceticAether</code> || Aether || <span style="color:#10b981;">■</span> #10b981 || Warmup +20%, Cooldown +30%, Mana Cost -40%, Stamina Cost -40% || Sharply cuts resource drain (-40% cost), slowing the cast (+20% warmup) and recovery (+30% cooldown).
|-
| '''Snap''' || <code>TM_MM_FlashAether</code> || Aether || <span style="color:#06b6d4;">■</span> #06b6d4 || Warmup -75%, Cooldown +30%, Mana Cost +25%, Stamina Cost +25% || Releases spells nearly instantaneously (-75% warmup), at the price of +30% cooldown and +25% resource cost.
|}

{{RWoM}}
[[Category:Addons]]
[[Category:RWoM: Metamagic]]
