= Colony Atlas &amp; Tree of Knowledge =

The Colony Atlas is a colony-wide passive constellation powered by the Heart of the Colony and up to 18 Atlas Sub-Cores within 8.9 tiles.

With Aether Flow enabled, growing more Trees of Knowledge scales their mana appetite non-linearly. Starving trees wither and die without dropping free wood. Tune tree/undead Aether consumption and personal mana ratio in Mod Settings.

Notes of Development and Ancient Axiom Fragments also appear as rewards in vanilla quests.

* '''TM_ColonyHeart'''

* '''TM_TreeOfKnowledge'''

* '''TM_KnowledgeWood'''

* '''TM_DevelopmentNotes'''

== What to Craft from Wood of Knowledge (<code>TM_KnowledgeWood</code>) ==
Loose raw stacks do '''not''' emit Aether on their own — its resonance activates when crafted into items and structures:
* '''Sculptures &amp; Artistic Furniture (<code>CompArt</code>):''' With Aether Flow enabled, radiates ambient '''Aether''' + '''Anima Grace''' and spreads to the 4 cardinal adjacent tiles ('''42%''' Aether / '''35%''' Anima Grace). '''Occupied footprint affects output, not the sculpture label''' (Normal quality; in vanilla RimWorld both Small and Large sculptures are <code>1×1</code>!): '''1×1 (Small &amp; Large)''' <code>×1.0</code> (<code>4.2%/s</code> + <code>2.6%/s</code> — Large costs 2× wood with the same output), '''2×2 (Grand)''' <code>×2.2</code> (<code>9.2%/s</code> + <code>5.7%/s</code>), '''3×3+ (modded area ≥ 5)''' <code>×4.0</code> (<code>16.8%/s</code> + <code>10.4%/s</code>). Quality scales from <code>0.60×</code> (Awful) to <code>2.00×</code> (Legendary, up to <code>33.6%/s</code> + <code>20.8%/s</code> for a 3×3 Legendary). Passive ceiling is '''142%–162%''' (safely below the 215% overload threshold) — in small enclosed rooms, even a 1×1 sculpture can quickly reach the 142% cap.
* '''Notes of Development (<code>TM_DevelopmentNotes</code>):''' At a Scribing Table (<code>TableMagicPrinter</code>, research <code>TM_TreeOfKnowledge</code>) — <code>25</code> wood + <code>3 RawMagicyte</code> → <code>1</code> (Int 5), or <code>100</code> + <code>10</code> → <code>4</code> (Int 7).
* '''Walls, Doors &amp; Furniture (<code>Woody</code>):''' Conducts '''72%''' (walls) / '''85%''' (doors) of ambient Aether; Beauty <code>+3</code> (<code>×1.45</code>), Max HP <code>×1.15</code>, Flammability <code>×0.5</code>, Door Open Speed <code>×1.2</code>, Work To Make/Build <code>×0.95</code>, Arcane Resistance <code>+8%</code>.
* '''Atlas Structures &amp; Fuel:''' <code>TM_ColonyHeart</code> (<code>150</code>), <code>TM_ColonySubCore</code> (<code>200</code>), and fuel for <code>TM_AetherDraftBrazier</code> (<code>+4.0%/s</code> Pure Aether up to 115%, 5-tile draft stream).

== Addon Satellite Clusters ==
External addons can register sub-constellations on the Atlas rim using [[RWoM Core]]'s <code>AtlasClusterBuilder</code> and <code>AtlasClusterRegistry</code> APIs.

{{RWoM}}
[[Category:RWoM]]
[[Category:Mechanics]]
