= Magic Circles &amp; Rituals =

The '''Magic Circle''' (<code>TableMagicCircle</code>) and '''Focus Point''' (<code>TableSmallMagicCircle</code>) allow up to 6 mages (3 for Focus Point) to channel combined mana into map-wide or colony-wide rituals.

== Material Bonuses (TableMagicCircle) ==
* '''Stone / Steel / Wood:''' No bonuses
* '''Jade:''' +30% success chance
* '''Silver:''' Refunds 25% of material cost
* '''Plasteel:''' +15% event points, +10% duration
* '''Gold:''' +20% event points, +20% duration, refunds 15% material cost
* '''Uranium:''' +20% duration and success chance
* '''Arcalleum:''' +15% success chance, refunds 25% mana cost

== All Rituals (20) ==
{| class="wikitable sortable"
! Ritual !! DefName !! Circle !! Mages !! Mana Cost !! Fail % !! Work !! Ingredients !! Description
|-
| '''Alteration: call of the wild''' || <code>TM_CallOfTheWildMR</code> || TableSmallMagicCircle || 2 || 1.2 || .20 || 50000 || 200× RawMagicyte, 3× Gold || Draws the attention of wild animals<br/>Casters: 2<br/>Mana: 60 ea.<br/>Fail chance: 20%<br/>Fail backlash: 12
|-
| '''Alteration: cold snap''' || <code>TM_ColdSnapMR</code> || — || 3 || 1.5 || .05 || 30000 || 100× RawMagicyte, 200× Steel || A cold snap envelops the map<br/>Casters: 3<br/>Mana: 50 ea.<br/>Fail chance: 5%<br/>Fail backlash: 0
|-
| '''Alteration: healing rain''' || <code>TM_HealingRainMR</code> || TableSmallMagicCircle || 1 || .6 || .20 || 80000 || 150× RawMagicyte, 25× Silver || The map is washed in healing rain<br/>Casters: 1<br/>Mana: 60 ea.<br/>Fail chance: 20%<br/>Fail backlash: 10
|-
| '''Alteration: heatwave''' || <code>TM_HeatWaveMR</code> || — || 3 || 1.5 || .05 || 30000 || 100× RawMagicyte, 200× WoodLog || A heat wave envelops the map<br/>Casters: 3<br/>Mana: 50 ea.<br/>Fail chance: 5%<br/>Fail backlash: 0
|-
| '''Alteration: name of the wind''' || <code>TM_NameWindMR</code> || TableSmallMagicCircle || 1 || .4 || .1 || 45000 || 50× RawMagicyte, 100× WoodLog, 50× Steel || causes high wind speeds across the map for several days<br/>Casters: 1<br/>Mana: 40 ea.<br/>Fail chance: 10%<br/>Fail backlash: 6
|-
| '''Alteration: nature's gift''' || <code>TM_NaturesGiftMR</code> || TableSmallMagicCircle || 3 || 1.2 || .25 || 60000 || 250× RawMagicyte, 30× Silver || Causes random events to occur<br/>Casters: 3<br/>Mana: 40 ea.<br/>Fail chance: 25%<br/>Fail backlash: 12
|-
| '''Alteration: psychic soothe''' || <code>TM_PsychicSootheMR</code> || — || 3 || 1.5 || .25 || 50000 || 125× RawMagicyte, 50× Silver || Create soothing psychic emanations<br/>Casters: 3<br/>Mana: 50 ea.<br/>Fail chance: 25%<br/>Fail backlash: 10
|-
| '''Alteration: terrestrial beacon''' || <code>TM_TerrestrialBeaconMR</code> || TableSmallMagicCircle || 2 || 1.2 || .25 || 50000 || 150× RawMagicyte, 20× Silver, 70× Steel || Alters the flight path of falling objects to land nearby<br/>Casters: 2<br/>Mana: 60 ea.<br/>Fail chance: 25%<br/>Fail backlash: 12
|-
| '''Conjuration: attract meteors''' || <code>TM_MeteorFallMR</code> || — || 3 || 1.8 || .12 || 50000 || 150× RawMagicyte, 150× Steel, 40× Silver || Causes multiple meteors to impact nearby<br/>Casters: 3<br/>Mana: 60 ea.<br/>Fail chance: 15%<br/>Fail backlash: 0
|-
| '''Conjuration: giant skeleton''' || <code>TM_CreateGiantSkeletonMR</code> || — || 4 || 2 || .25 || 80000 || — || Creates a giant, animated skeleton from a pile of corpses; the skeleton will defend the colony for 5 days or until destroyed.<br/>Casters: 4<br/>Mana: 50 ea.<br/>Fail chance: 25%<br/>Fail backlash: 12
|-
| '''Conjuration: mystic weapon''' || <code>TM_RuunbledMR</code> || — || 3 || 1.8 || .5 || 80000 || 500× RawMagicyte, 1× TM_ThrumboAxe, 1× TM_ThrumboSaber || Summons a mystic weapon<br/>Casters: 3<br/>Mana: 60 ea.<br/>Fail chance: 50%<br/>Fail backlash: 10
|-
| '''Conjuration: possessor spirit''' || <code>TM_SummonSpiritMR</code> || TableSmallMagicCircle || 3 || 1.2 || .25 || 100000 || 300× RawMagicyte, 50× Silver || Summons a wandering spirit.<br/>Casters: 3<br/>Mana: 40 ea.<br/>Fail chance: 25%<br/>Fail backlash: 15
|-
| '''Conjuration: skeleton''' || <code>TM_CreateSkeletonMR</code> || TableSmallMagicCircle || 1 || .5 || .10 || 40000 || — || Creates an animated skeleton from a single corpses; the skeleton will defend the colony for 5 days or until destroyed.<br/>Casters: 1<br/>Mana: 50 ea.<br/>Fail chance: 10%<br/>Fail backlash: 8
|-
| '''Conjuration: summon demon *challenge*''' || <code>TM_SummonDemonMR</code> || — || 6 || 2.4 || .2 || 100000 || 1× GemstoneOfInsight_Might, 100× DevilstrandCloth, 100× TM_Manaweave || Combat a demonic enemy<br/>Casters: 6<br/>Mana: 40 ea.<br/>Fail chance: 20%<br/>Fail backlash: 20
|-
| '''Conjuration: summon wandering lich *challenge*''' || <code>TM_SummonWanderingLichMR</code> || — || 6 || 2.4 || .2 || 100000 || 1× GemstoneOfInsight_Magic, 250× TM_Arcalleum || Draw the attention of a wandering lich<br/>Casters: 6<br/>Mana: 40 ea.<br/>Fail chance: 20%<br/>Fail backlash: 20
|-
| '''Enchantment: arcane augmentation''' || <code>TM_ArcaneAugmentationMR</code> || — || 3 || 1.2 || .15 || 80000 || 150× RawMagicyte || Applies numerous arcane buffs to colonists.<br/>Casters: 3<br/>Target max: 10<br/>Mana: 40 ea.<br/>Fail chance: 15%<br/>Fail backlash: 6
|-
| '''Enchantment: arcane inspiration''' || <code>TM_ArcaneInspirationMR</code> || TableSmallMagicCircle || 1 || .5 || .15 || 10000 || 100× RawMagicyte, 40× Jade || searches arcane revelations for inspiration<br/>Casters: 1<br/>Mana: 50 ea.<br/>Fail chance: 15%<br/>Fail backlash: 6
|-
| '''Enchantment: blight wildlife''' || <code>TM_BlightWildlifeMR</code> || — || 3 || 1.2 || .15 || 80000 || 150× RawMagicyte || Blights all wildlife with the plague.<br/>Casters: 3<br/>Mana: 40 ea.<br/>Fail chance: 15%<br/>Fail backlash: 6
|-
| '''Enchantment: divine blessing''' || <code>TM_DivineBlessingMR</code> || TableSmallMagicCircle || 3 || 1.8 || .40 || 60000 || 100× RawMagicyte, 40× Uranium, 30× Silver || Beseech a higher power to show mercy to ailing pawns<br/>Casters: 3<br/>Mana: 60 ea.<br/>Fail chance: 40%<br/>Fail backlash: 0
|-
| '''Enchantment: predator's rage''' || <code>TM_BeastialRageMR</code> || TableSmallMagicCircle || 2 || .8 || .35 || 60000 || 100× RawMagicyte, 50× DevilstrandCloth || Enrage predator beasts on the map and nudge their rage towards your enemies.<br/>Casters: 2<br/>Mana: 40 ea.<br/>Fail chance: 35%<br/>Fail backlash: 10
|}

{{RWoM}}
[[Category:RWoM]]
[[Category:Rituals]]
[[Category:Mechanics]]
