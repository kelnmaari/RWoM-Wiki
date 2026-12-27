= RWoM: Aetheric Bestiary =

[[File:ABst_Preview.png|center|640px|RWoM: Aetheric Bestiary]]

'''RWoM: Aetheric Bestiary''' adds '''50 mythic and fantasy creatures''' across all 5 Aether affinities (Pure, Anima, Wild, Necrotic, Void) with Vanilla RimWorld-style directional sprites (<code>E / N / S</code>, 150 PNG total), native biome spawning with modded-biome fallback, diverse reproduction systems, lootable parts, a '''1x1 Bestiary Stand''' linked to the internal RWoM Grimoire Wiki, and optional guild contract integration with '''[[RWoM: Aether Trade & Guilds]]'''.

== Key Systems ==
* '''50 Creatures (10 per Affinity):''' Pure (Pegasus, Unicorn, Griffin, Hippogriff, Qilin, Simurgh, Riftstrider Steed, Kitsune, Alkonost, Cloud Manta), Anima (Leshy-Stag, Jackalope, Phoenix, Sphinx, Briarback Boar, Mandragora Hound, Grove Tortoise, Owlbear, Moon-Hare, Selkie-Otter), Wild (Wyvern, Ember Drake, Frost Lindworm, Chimera, Manticore, Basilisk, Cockatrice, Thunderbird, Hydra, Giant Roc), Necrotic (Hellhound, Barrow-Bear, Carrion Beetle, Wendigo, Plague Raven, Ghoul Hyena, Kelpie, Chupacabra, Banshee Moth, Crypt Scolopendra), and Void (Void Displacer, Eye-Beast, Rift Mimic, Null Serpent, Phase Mantis, Void Jelly, Angle-Hound, Abyssal Ooze, Void Weaver, Void Dragonet).
* '''Diverse Reproduction Modes:'''
** '''Viviparous (21):''' natural live birth via vanilla gestation.
** '''Oviparous (19):''' lays fertilized species eggs (including '''Phoenix ash-egg rebirth''' on death with a 15-day cooldown).
** '''Corpse Parasite (5):''' implants dormant eggs into fresh non-dessicated corpses nearby (<code>CompCorpseParasite</code> + <code>CompCorpseBrood</code>, capped to prevent runaway swarms).
** '''Budding / Fission (4):''' splits into a newborn copy when well fed and ambient Aether meets threshold (<code>CompAetherBudding</code>).
** '''Spore Bloom (1):''' Mandragora Hound drops a <code>TM_AB_MandrakePod</code> on death that sprouts into a pup on fertile soil.
* '''Natural Biome Spawning + Modded Fallback:''' Every species registers in Core &amp; Odyssey biomes via RimWorld's native <code>wildBiomes</code> (<code>CommonalityOfAnimal</code>). At startup, <code>ModdedBiomeFallback</code> classifies non-vanilla biomes (Underground, Swamp, Cold, Arid, Tropical, Temperate) and clears <code>cachedAnimalCommonalities</code> so modded maps populate cleanly.
* '''Drops &amp; Crafting:''' 5 affinity meats, 5 hides/scales/chitin with Arcane Resistance, heavy Aether bones for large/colossal creatures, 18 fertilized species eggs, and rare guild trophies (Unicorn Horn, Phoenix Ash, Hydra Blood, Void Silk, Eclipse Dragon Heart).
* '''Bestiary Stand (<code>TM_AB_BestiaryStand</code>, 1x1):''' Interactive podium displaying all 50 creatures, real portraits, drops with Info Card buttons, dynamic "Used For" recipe lookup, biome weights, reproduction rules, and a direct '''Open in Wiki''' link to <code>Window_TMGrimoire+PathGuide</code> (<code>WikiSection.Bestiary</code>).
* '''Optional Guild Integration:''' When '''RWoM: Aether Trade &amp; Guilds''' is active, ~45% of <code>Building_GuildContractBoard</code> refreshes request creature parts matching the active planetary Aether front.

== Scale Formula ==
Adult <code>drawSize</code> follows vanilla RimWorld creature scaling: <code>min(4.6, (1.05 + 1.05 * baseBodySize) * aspect_mult)</code>, with explicit heroic overrides for dragons, wyverns, hydra, and carrion beetle (<code>AB_Wyvern 5.40</code>, <code>AB_Drake 5.30</code>, <code>AB_FrostWyrm 5.50</code>, <code>AB_UmbralDrake 5.65</code>, <code>AB_Hydra 4.40</code>, <code>AB_CarrionBeetle 2.55</code>).

== Screenshots ==
[[File:ABst_Showcase.png|center|760px|Dragons, Wyvern, Hydra, Banshee Moth, and vanilla Thrumbo/Muffalo/Horse]]
[[File:ABst_Dialog.png|center|760px|In-game Aetheric Bestiary Stand dialog]]
[[File:ABst_Wiki.png|center|760px|Internal RWoM Grimoire Wiki Bestiary tab]]

== Interactive Catalog ==
Open the '''Bestiary (50)''' tab in the top navigation bar to filter all 50 creatures by affinity, reproduction mode, name, or biome — with all 3 directional sprites (<code>E / N / S</code>) in all 9 languages.

{{RWoM}}
[[Category:Addons]]
[[Category:Bestiary]]
