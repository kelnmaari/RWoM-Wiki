= Elemental Aether: Channels, Reactions &amp; Crafting =

Sparse active-cell simulation (zero overhead when idle, wall/sluice-gate aware via <code>MapComponent_AetherFlow</code>).

== The 4 Elemental Channels ==
{| class="wikitable"
! Element !! Generation !! Benefits !! High-Saturation Tradeoff
|-
| '''Pyro (Fire)''' || Active flames &amp; hot rooms (45°C+) || Warmth &amp; combat edge || Heat strain
|-
| '''Cryo (Frost)''' || Cold rooms (-10°C or below) &amp; blizzards || Heat protection &amp; '''slows food spoilage''' (Fresh items ≥35%) || Chills pawns
|-
| '''Storm (Lightning)''' || Lightning strikes &amp; '''Arcane Lightning Rod''' (65% attract within 22 cells) || Quickens reflexes &amp; work speed || Mild consciousness drop
|-
| '''Gale (Wind)''' || Unroofed cells during strong winds (WindSpeed ≥1.25) || Move speed &amp; pushes/disperses other elements || Slight shooting penalty at peak gusts
|}

== Cross-Element Reactions ==
* '''Pyro + Cryo:''' Annihilate into steam puffs.
* '''Storm + Cryo / Rain (Conduct):''' Lightning lingers longer.
* '''Gale + Others:''' Pushes and clears other elemental pockets downwind.

== Original Crystallizer Integration ==
All 3 tiers of RWoM's existing Aether Crystallizer automatically infuse finished '''Pure Mana''' batches into Pyro / Cryo / Storm / Gale crystals when standing in an elemental pocket (≥25%). Features a per-building '''Auto / Pure only''' gizmo and never hijacks Necrotic / Wild / Anima / Void batches.

== Buildings, Items &amp; Spells ==
{| class="wikitable sortable"
! Icon !! Name !! DefName !! Size !! Cost !! Power !! Research !! Description
|-
| [[File:EA_Bld_TM_EA_LightningRod.png|40px|center]] || '''Arcane Lightning Rod''' || <code>TM_EA_LightningRod</code> || (1,1) || 45 Steel, 20 RawMagicyte || — || TM_ArcaneConstruction || A grounded copper-and-steel spire that attracts nearby lightning strikes during thunderstorms (65% chance within 22 cells) and condenses them into a rich cloud of Storm Aether. Place next to an Aether Crystallizer to harvest Storm Aether Crystals reliably.
|}

{| class="wikitable sortable"
! Icon !! Name !! DefName !! Value !! Mass !! Description
|-
| [[File:EA_Itm_TM_EA_SpellStaff_Frost.png|40px|center]] || '''Charged Frost Shard Staff''' || <code>TM_EA_SpellStaff_Frost</code> || — || — || A charged staff holding 10 Frost Shard casts (16 frostbite damage, chills targets, leaves a pocket of Frost Aether). Anyone can use it without mana or learning.
|-
| [[File:EA_Itm_TM_EA_SpellStaff_Gale.png|40px|center]] || '''Charged Gale Burst Staff''' || <code>TM_EA_SpellStaff_Gale</code> || — || — || A charged staff holding 10 Gale Burst casts that knock foes back, extinguish fires, and disperse miasma. Anyone can use it without mana or learning.
|-
| [[File:EA_Itm_TM_EA_Crystal_Frost.png|40px|center]] || '''Cryo Aether Crystal''' || <code>TM_EA_Crystal_Frost</code> || — || — || Pure mana condensed inside a cold pocket of frost aether (rooms at -10C or below, or heavy blizzards). Used for ice wands, Winter's Reign, and Frost Shard scrolls/staves.
|-
| [[File:EA_Itm_TM_EA_FrostShardProjectile.png|40px|center]] || '''Frost Shard''' || <code>TM_EA_FrostShardProjectile</code> || — || — || —
|-
| [[File:EA_Itm_TM_EA_CastScroll_Frost.png|40px|center]] || '''Frost Shard Scroll''' || <code>TM_EA_CastScroll_Frost</code> || — || — || Single-use scroll infused with cryo aether. Launches a Frost Shard (16 frostbite damage, chills targets, leaves a pocket of Frost Aether). Anyone can use it without mana or learning.
|-
| [[File:EA_Itm_TM_EA_Crystal_Gale.png|40px|center]] || '''Gale Aether Crystal''' || <code>TM_EA_Crystal_Gale</code> || — || — || Pure mana condensed in howling winds outdoors. Used to craft Gale Burst scrolls and staves that knock foes back, extinguish fires, and disperse miasma.
|-
| [[File:EA_Itm_TM_EA_CastScroll_Gale.png|40px|center]] || '''Gale Burst Scroll''' || <code>TM_EA_CastScroll_Gale</code> || — || — || Single-use scroll infused with gale aether. Unleashes a burst of wind that knocks enemies back, extinguishes fires, and leaves Gale Aether to clear miasma. Anyone can use it without mana or learning.
|-
| [[File:EA_Itm_TM_EA_Crystal_Fire.png|40px|center]] || '''Pyro Aether Crystal''' || <code>TM_EA_Crystal_Fire</code> || — || — || Pure mana condensed inside a pocket of fiery aether (from open flames or rooms at 45C+). Used in alternative crafting recipes for fire wands, blazing staves, and fireball scrolls/staves.
|-
| [[File:EA_Itm_TM_EA_Crystal_Lightning.png|40px|center]] || '''Storm Aether Crystal''' || <code>TM_EA_Crystal_Lightning</code> || — || — || Pure mana condensed from lightning-struck ground or near an arcane lightning rod. Used for lightning wands and lightning scrolls/staves.
|}


== Crystal Crafting Recipes (13) ==
{| class="wikitable sortable"
! Recipe !! DefName !! Workbench !! Ingredients !! Products !! Skills / Research !! Work
|-
| '''craft charged fireball staff (pyro crystals)''' || <code>TM_EA_AltFireballStaff</code> || TableMagicPrinter || 1× TM_CastScroll_Fireball, 2× TM_EA_Crystal_Fire, 25× RawMagicyte, 30× WoodLog || 1× TM_SpellStaff_Fireball || TM_MagicScribing || 3600
|-
| '''craft charged frost shard staff''' || <code>TM_EA_MakeStaff_Frost</code> || TableMagicPrinter, TableArcaneForge || 1× TM_EA_CastScroll_Frost, 2× TM_EA_Crystal_Frost, 25× RawMagicyte, 30× WoodLog || 1× TM_EA_SpellStaff_Frost || TM_MagicScribing || 3600
|-
| '''craft charged gale burst staff''' || <code>TM_EA_MakeStaff_Gale</code> || TableMagicPrinter, TableArcaneForge || 1× TM_EA_CastScroll_Gale, 2× TM_EA_Crystal_Gale, 25× RawMagicyte, 30× WoodLog || 1× TM_EA_SpellStaff_Gale || TM_MagicScribing || 3600
|-
| '''craft charged lightning staff (storm crystals)''' || <code>TM_EA_AltLightningStaff</code> || TableMagicPrinter || 1× TM_CastScroll_Lightning, 2× TM_EA_Crystal_Lightning, 25× RawMagicyte, 30× WoodLog || 1× TM_SpellStaff_Lightning || TM_MagicScribing || 3600
|-
| '''craft fireball scroll (pyro crystal)''' || <code>TM_EA_AltFireballScroll</code> || TableMagicPrinter || 1× TM_EA_Crystal_Fire, 8× Cloth || 1× TM_CastScroll_Fireball || TM_MagicScribing || 700
|-
| '''craft frost shard scroll''' || <code>TM_EA_MakeScroll_Frost</code> || TableMagicPrinter || 1× TM_EA_Crystal_Frost, 8× Cloth || 1× TM_EA_CastScroll_Frost || TM_MagicScribing || 700
|-
| '''craft gale burst scroll''' || <code>TM_EA_MakeScroll_Gale</code> || TableMagicPrinter || 1× TM_EA_Crystal_Gale, 8× Cloth || 1× TM_EA_CastScroll_Gale || TM_MagicScribing || 700
|-
| '''craft lightning scroll (storm crystal)''' || <code>TM_EA_AltLightningScroll</code> || TableMagicPrinter || 1× TM_EA_Crystal_Lightning, 8× Cloth || 1× TM_CastScroll_Lightning || TM_MagicScribing || 700
|-
| '''craft Staff of Blazing Power (pyro crystals)''' || <code>TM_EA_AltBlazingStaff</code> || TableArcaneForge || 3× TM_EA_Crystal_Fire, 80× RawMagicyte, 40× Steel, 10× Gold || 1× TM_BlazingPowerStaff || TM_ArcaneCrafting || 55000
|-
| '''craft Wand of Fire (pyro crystal)''' || <code>TM_EA_AltFireWand</code> || TableArcaneForge || 1× TM_EA_Crystal_Fire, 10× RawMagicyte, 20× WoodLog || 1× TM_FireWand || TM_ArcaneCrafting || 8000
|-
| '''craft Wand of Ice (cryo crystal)''' || <code>TM_EA_AltIceWand</code> || TableArcaneForge || 1× TM_EA_Crystal_Frost, 10× RawMagicyte, 20× WoodLog || 1× TM_IceWand || TM_ArcaneCrafting || 8000
|-
| '''craft Wand of Lightning (storm crystal)''' || <code>TM_EA_AltLightningWand</code> || TableArcaneForge || 1× TM_EA_Crystal_Lightning, 10× RawMagicyte, 20× WoodLog || 1× TM_LightningWand || TM_ArcaneCrafting || 8000
|-
| '''craft Winter's Reign (cryo crystals)''' || <code>TM_EA_AltWinterStaff</code> || TableArcaneForge || 4× TM_EA_Crystal_Frost, 120× RawMagicyte, 40× Steel, 15× Gold || 1× TM_WinterStaff || TM_ArcaneCrafting || 60000
|}


{{RWoM}}
[[Category:Addons]]
[[Category:RWoM: Elemental Aether]]
