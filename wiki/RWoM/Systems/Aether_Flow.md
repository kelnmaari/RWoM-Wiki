= Aether Flow =

[[File:RWOMA_Slide_Aether_Flow.png|center|820px|Aether Flow Simulation & Infrastructure]]

Ambient Aether flows across the planet (F8) and local maps (F7) with five states: Pure, Anima Grace, Wild Aether, Necrotic Miasma, and Void Haze.

Passive walls, grates, ducts, and reservoirs direct mana without electricity. Aether Conduits sit hidden underneath floors (TerrainScatter layer).

Crystallizers require 5x Aether (500 / 600 / 700 units for Industrial / Medieval / Neolithic) and take 1 in-game day (60,000 ticks) per crystal. Aether Traps pin ambient mana on open plains using fuel. Pomanasyrrium emits gentle Anima Aether capped at 115% density.

* '''TM_AetherPump'''

* '''TM_AetherConduit'''

* '''TM_AetherCrystallizer'''

* '''TM_AetherTrap'''

* '''TM_ManaCrucible'''

* '''TM_AetherFieldSuppressor'''

* '''SpellOf_AetherBreeze'''

== The Five Aether States ==
{| class="wikitable"
! State !! ID !! Character &amp; Effects !! Crystal Product
|-
| '''Pure Mana''' || <code>-1</code> || Clean baseline arcane density supporting crafting, crystallizers, and steady upkeep. || <code>TM_ManaCrystal_Pure</code>
|-
| '''Anima Grace''' || <code>0</code> || Gentle verdant harmony (+10% speed / lower drain on [[RWoM: Aether Appliances|Appliances]], fuels Anima Fern &amp; Pomana balance). || <code>TM_ManaCrystal_Anima</code>
|-
| '''Wild Aether / Surge''' || <code>1</code> || Volatile high-output surge (+35% appliance speed, overload risk, fuels Wildbloom &amp; Ash Seal). || <code>TM_ManaCrystal_Wild</code>
|-
| '''Necrotic Miasma''' || <code>2</code> || Chills living pawns while mending friendly shamblers and undead (140% Crematorium speed). || <code>TM_ManaCrystal_Necrotic</code>
|-
| '''Void Haze''' || <code>3</code> || Corrosive anti-arcane haze; fuels Void Tendrils and high-tier Abyssal Fold loot. || <code>TM_ManaCrystal_Void</code>
|}

== Recent Infrastructure Updates (1.7.2.120–1.7.2.124) ==
* '''Universal Modded Wall / Embrasure Permeability:''' Walls and embrasures from third-party mods automatically integrate via <code>AetherPermeabilityExtension</code>.
* '''Output &amp; Suction Fluid Filters:''' Aether Pump outlets, VacuumBehind pumps, and Reservoir SiphonIn modes support per-building fluid filters (with copy/paste clipboard) so networks only push or pull the chosen essence.
* '''Powered Aether Autodoors (1.7.2.124):''' 3 powered doors (<code>TM_AetherConductingAutodoor</code>, <code>TM_AetherBlockingAutodoor</code>, <code>TM_AetherFilteringAutodoor</code>) unlocked by '''Autodoors + Aether Engineering'''.
* '''Balance Pass:''' Higher crystallizer yield (10), larger reservoir (1,500), pump range r=2, faster crystallizers (9h), and 3-tier Paracyte accelerators.

== Related Pages ==
* [[Aether Infrastructure]] · [[Medieval Aether]] · [[RWoM: Aether Appliances]] · [[RWoM: Elemental Aether]] · [[RWoM: Aether Bastion]] · [[RWoM: Aether Ecology]]

{{RWoM}}
[[Category:RWoM]]
[[Category:Aether Flow]]
[[Category:Mechanics]]
