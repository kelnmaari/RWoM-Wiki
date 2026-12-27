= Crafting &amp; Production =

[[File:RWOMA_Slide_Crafting_Stations.png|center|820px|RWoM: Aetheric Crafting Stations]]

== Primary Workbenches ==
{| class="wikitable"
! Station !! DefName !! Work Type !! Who Can Work It !! Key Purpose
|-
| '''Gemcutting Table''' || <code>TableGemcutting</code> || Crafting || Any colonist || Cuts minor/major enchanting gemstones.
|-
| '''Scribing Table''' || <code>TableMagicPrinter</code> || Crafting || Any colonist || Scribes spell scrolls, tomes, and manuals (flexible arcane textile alternatives available without Devilstrand).
|-
| '''Arcane Forge''' || <code>TableArcaneForge</code> || '''Magic''' (<code>TM_Magic</code>) || Non-Faceless, non-Spirit mage with ≥50 mana || High-speed arcane forging (25× work speed factor), Manaweave, Arcalleum, alternate weapons, and '''item replication'''.
|-
| '''Memory Crystal Node''' || <code>TM_MemoryCrystalNode</code> || Crafting (<code>DoBillsMemoryCrystalNode</code>) || Any colonist (uses Intellectual) || Condenses memory crystals via standard Bills tab (fixed in 1.7.2.121–1.7.2.122).
|-
| '''Arcane Stove''' || <code>TM_ArcaneStove</code> || Cooking / Crafting || Any colonist || Simmers Mana Potions, Stamina/Chi/Blood elixirs, and Pomana Feasts.
|}

== Arcane Forge Requirements Note ==
Unlike Gemcutting, Scribing, and Memory Crystal Nodes, <code>TableArcaneForge</code> uses <code>WorkGiver_DoMagicBill</code> under the <code>TM_Magic</code> work type (which starts '''disabled''' by default). To see ''Prioritize'' on right-click:
# Select a '''Mage''' (not Faceless, not a Spirit) with <code>MagicManipulation &gt; 0</code>.
# Enable '''Magic''' in the Work tab.
# Ensure the mage has at least '''50 mana'''.

== All Recipes (70) ==
{| class="wikitable sortable"
! Recipe !! DefName !! Workbench !! Ingredients !! Products !! Skills / Research !! Work
|-
| '''arcalleum''' || <code>TM_MakeArcalleum</code> || — || 25× RawMagicyte, 25× Steel, 5× Jade, 5× Silver || 50× TM_Arcalleum || Intellectual 4 || 6000
|-
| '''bind unfinished arcane book (arcane textiles)''' || <code>TM_Make_UnfinishedAdvArcane_ArcaneTextile</code> || TableMagicPrinter || 360× RawMagicyte, 60× TM_Manaweave / TM_Demonhide / Hyperweave / Synthread || 1× UnfinishedAdvArcane || Crafting 6, Intellectual 8; TM_AdvancedScribing || 3200
|-
| '''bind unfinished combat manual (arcane textiles)''' || <code>TM_Make_UnfinishedMartial_ArcaneTextile</code> || TableMagicPrinter || 200× RawMagicyte, 50× TM_Manaweave / TM_Demonhide / Hyperweave / Synthread || 1× UnfinishedMartial || Crafting 5, Intellectual 6; TM_MagicScribing || 2800
|-
| '''bind unfinished master tome (arcane textiles)''' || <code>TM_Make_UnfinishedMasterTome_ArcaneTextile</code> || TableMagicPrinter || 360× RawMagicyte, 60× TM_Manaweave / TM_Demonhide / Hyperweave / Synthread || 1× TM_UnfinishedMasterTome || Crafting 6, Intellectual 8; TM_AdvancedScribing || 3400
|-
| '''boil crude mana infusion''' || <code>TM_BrewManaPotion_Campfire</code> || Campfire, FueledStove, ElectricStove || 30× RawMagicyte, 3× MedicineHerbal || 1× ManaPotion || Cooking 3 || 1400
|-
| '''brew meridian chi elixir''' || <code>TM_Brew_ChiElixir</code> || Campfire, DrugLab, TableArcaneForge, TM_ArcaneStove || 15× RawMagicyte, 3× MedicineHerbal / TM_RawPomanaMash || 1× TM_ChiElixir || — || 850
|-
| '''brew psionic focus draught''' || <code>TM_Brew_PsiDraught</code> || DrugLab, TableArcaneForge || 18× RawMagicyte, 4× PsychoidLeaves / MedicineHerbal || 1× TM_PsiDraught || — || 900
|-
| '''brew refined mana potion''' || <code>TM_BrewManaPotion_RefiningStove</code> || FueledStove, ElectricStove, TM_ArcaneStove || 20× RawMagicyte, 2× MedicineHerbal || 1× ManaPotion || Cooking 4; TM_MagicyteRefining || 1000
|-
| '''brew vigor stamina tonic''' || <code>TM_Brew_StaminaTonic</code> || Campfire, DrugLab, TableArcaneForge, TM_ArcaneStove || 12× RawMagicyte, 4× TM_RawPomanaMash / MedicineHerbal || 1× TM_StaminaTonic || — || 750
|-
| '''cook glazed pomana feast''' || <code>TM_Cook_MealPomanaLavish</code> || TM_ArcaneStove, ElectricStove, FueledStove || 10× TM_RawPomanaMash, 0.5× FoodRaw || 1× TM_MealPomanaLavish || Cooking 6 || 750
|-
| '''craft shroud of soulreaper''' || <code>TM_ShroudOfUndeath_Recipe</code> || — || 3× CorpsesHumanlike || — || TM_ArcaneCrafting || 40
|-
| '''distill crimson blood phial''' || <code>TM_Brew_BloodVessel</code> || DrugLab, TableArcaneForge, TM_ArcaneStove || 15× RawMagicyte, 2× MedicineHerbal || 1× TM_BloodVessel || — || 800
|-
| '''elephant bow''' || <code>ArcaneForge_ElephantBow</code> || TableArcaneForge || 20× Steel, 100× WoodLog, 100× RawMagicyte, 2× ElephantTusk || 1× TM_ElephantBow || Intellectual 7; TM_ArcaneApparel || 12000
|-
| '''elephant spear''' || <code>ArcaneForge_ElephantSpear</code> || TableArcaneForge || 20× Steel, 60× WoodLog, 80× RawMagicyte, 2× ElephantTusk || 1× TM_ElephantSpear || Intellectual 6; TM_ArcaneApparel || 20000
|-
| '''Forge replication''' || <code>ArcaneForge_Replication</code> || TableArcaneForge || 2× RawMagicyte || — || Intellectual 8; TM_ForgeReplication || 50000
|-
| '''Forge replication''' || <code>ArcaneForge_Replication_Restore</code> || — || 2× RawMagicyte || — || Intellectual 8; TM_ForgeReplication || 50000
|-
| '''forge sovereign arcane implanter (shard)''' || <code>TM_Forge_ImplanterFromShard</code> || TableArcaneForge || 1× Shard, 60× Bioferrite, 40× RawMagicyte || 1× TM_ArcaneImplanter || Crafting 8, Intellectual 8 || 5500
|-
| '''gem of acceleration''' || <code>CutCoolDownGem</code> || TableGemcutting || 40× RawMagicyte, 30× Jade || 1× TM_EStone_coolDown || Crafting 10, Intellectual 4; TM_AdvancedEnchanting || 4000
|-
| '''gem of conservation''' || <code>CutMPCostGem</code> || TableGemcutting || 40× RawMagicyte, 30× Jade || 1× TM_EStone_mpCost || Crafting 10, Intellectual 4; TM_AdvancedEnchanting || 4000
|-
| '''gem of force''' || <code>CutArcaneDmgGem</code> || TableGemcutting || 40× RawMagicyte, 30× Jade || 1× TM_EStone_arcaneDmg || Crafting 10, Intellectual 4; TM_AdvancedEnchanting || 4000
|-
| '''gem of holding''' || <code>CutMPGem</code> || TableGemcutting || 40× RawMagicyte, 30× Jade || 1× TM_EStone_maxMP || Crafting 10, Intellectual 4; TM_AdvancedEnchanting || 4000
|-
| '''gem of learning''' || <code>CutXPGainGem</code> || TableGemcutting || 40× RawMagicyte, 30× Jade || 1× TM_EStone_xpGain || Crafting 10, Intellectual 4; TM_AdvancedEnchanting || 4000
|-
| '''gem of regeneration''' || <code>CutMPRegenRateGem</code> || TableGemcutting || 40× RawMagicyte, 30× Jade || 1× TM_EStone_mpRegenRate || Crafting 10, Intellectual 4; TM_AdvancedEnchanting || 4000
|-
| '''gem of resistance''' || <code>CutArcaneResGem</code> || TableGemcutting || 40× RawMagicyte, 30× Jade || 1× TM_EStone_arcaneRes || Crafting 10, Intellectual 4; TM_AdvancedEnchanting || 4000
|-
| '''gem of wonder''' || <code>CutArcaneWonderGem</code> || TableGemcutting || 250× RawMagicyte, 240× Jade || 1× TM_EStone_wonder || Crafting 10, Intellectual 4, Artistic 3; TM_AdvancedEnchanting || 20000
|-
| '''Infuse chunk''' || <code>ArcaneForge_ChunkToMagicyte</code> || TableArcaneForge || 1× StoneChunks || 16× RawMagicyte || Intellectual 2, Crafting 4 || 4000
|-
| '''install aether lung''' || <code>TM_InstallAetherLung</code> || — || 2× Medicine, 1× TM_AetherLung || — || — || —
|-
| '''install aether mage-arm''' || <code>TM_InstallAetherMageArm</code> || — || 2× Medicine, 1× TM_AetherMageArm || — || — || —
|-
| '''install aether strider leg''' || <code>TM_InstallAetherStriderLeg</code> || — || 2× Medicine, 1× TM_AetherStriderLeg || — || — || —
|-
| '''install alchemical liver''' || <code>TM_InstallAlchemicalLiver</code> || — || 2× Medicine, 1× TM_AlchemicalLiver || — || — || —
|-
| '''install arcane oculus''' || <code>TM_InstallArcaneOculus</code> || — || 2× Medicine, 1× TM_ArcaneOculus || — || — || —
|-
| '''install leyline mana-heart''' || <code>TM_InstallLeylineHeart</code> || — || 2× Medicine, 1× TM_LeylineHeart || — || — || —
|-
| '''install purifier kidney''' || <code>TM_InstallPurifierKidney</code> || — || 2× Medicine, 1× TM_PurifierKidney || — || — || —
|-
| '''install runic mage-arm''' || <code>TM_InstallRunicMageArm</code> || — || 2× Medicine, 1× TM_RunicMageArm || — || — || —
|-
| '''install runic mana-heart''' || <code>TM_InstallRunicHeart</code> || — || 2× Medicine, 1× TM_RunicHeart || — || — || —
|-
| '''install runic spine''' || <code>TM_InstallRunicSpine</code> || — || 2× Medicine, 1× TM_RunicSpine || — || — || —
|-
| '''install runic strider leg''' || <code>TM_InstallRunicStriderLeg</code> || — || 2× Medicine, 1× TM_RunicStriderLeg || — || — || —
|-
| '''install sovereign arcalleum arm''' || <code>TM_InstallSovereignMageArm</code> || — || 2× Medicine, 1× TM_SovereignMageArm || — || — || —
|-
| '''install sovereign ley-spine''' || <code>TM_InstallSovereignSpine</code> || — || 2× Medicine, 1× TM_SovereignSpine || — || — || —
|-
| '''install sovereign seer oculus''' || <code>TM_InstallSovereignOculus</code> || — || 2× Medicine, 1× TM_SovereignOculus || — || — || —
|-
| '''install sovereign strider leg''' || <code>TM_InstallSovereignStriderLeg</code> || — || 2× Medicine, 1× TM_SovereignStriderLeg || — || — || —
|-
| '''major gem of acceleration''' || <code>CutMajorCoolDownGem</code> || TableGemcutting || 100× RawMagicyte, 75× Jade || 1× TM_EStone_coolDown_major || Crafting 12, Intellectual 6; TM_ExpertEnchanting || 8000
|-
| '''major gem of conservation''' || <code>CutMajorMPCostGem</code> || TableGemcutting || 100× RawMagicyte, 75× Jade || 1× TM_EStone_mpCost_major || Crafting 12, Intellectual 6; TM_ExpertEnchanting || 8000
|-
| '''major gem of force''' || <code>CutMajorArcaneDmgGem</code> || TableGemcutting || 100× RawMagicyte, 75× Jade || 1× TM_EStone_arcaneDmg_major || Crafting 12, Intellectual 6; TM_ExpertEnchanting || 8000
|-
| '''major gem of holding''' || <code>CutMajorMPGem</code> || TableGemcutting || 100× RawMagicyte, 75× Jade || 1× TM_EStone_maxMP_major || Crafting 12, Intellectual 6; TM_ExpertEnchanting || 8000
|-
| '''major gem of learning''' || <code>CutMajorXPGainGem</code> || TableGemcutting || 100× RawMagicyte, 75× Jade || 1× TM_EStone_xpGain_major || Crafting 12, Intellectual 6; TM_ExpertEnchanting || 8000
|-
| '''major gem of regeneration''' || <code>CutMajorMPRegenRateGem</code> || TableGemcutting || 100× RawMagicyte, 75× Jade || 1× TM_EStone_mpRegenRate_major || Crafting 12, Intellectual 6; TM_ExpertEnchanting || 8000
|-
| '''major gem of resistance''' || <code>CutMajorArcaneResGem</code> || TableGemcutting || 100× RawMagicyte, 75× Jade || 1× TM_EStone_arcaneRes_major || Crafting 12, Intellectual 6; TM_ExpertEnchanting || 8000
|-
| '''major gem of wonder''' || <code>CutMajorArcaneWonderGem</code> || TableGemcutting || 650× RawMagicyte, 600× Jade || 1× TM_EStone_wonder_major || Crafting 12, Intellectual 6, Artistic 4; TM_ExpertEnchanting || 30000
|-
| '''mana potion''' || <code>ManaPotion_Refined</code> || TableGemcutting || 8× RawMagicyte, 8× SmokeleafLeaves, 4× PsychoidLeaves || 2× ManaPotion || Crafting 6, Intellectual 2; TM_MagicyteRefining || 1000
|-
| '''manaweave''' || <code>TM_MakeManaweave</code> || — || 25× RawMagicyte, 25× Cloth || 25× TM_Manaweave || Intellectual 4 || 6000
|-
| '''minor gem of acceleration''' || <code>CutMinorCoolDownGem</code> || — || 15× RawMagicyte, 15× Jade || 1× TM_EStone_coolDown_minor || Crafting 6, Intellectual 2 || 2000
|-
| '''minor gem of conservation''' || <code>CutMinorMPCostGem</code> || — || 15× RawMagicyte, 15× Jade || 1× TM_EStone_mpCost_minor || Crafting 6, Intellectual 2 || 2000
|-
| '''minor gem of force''' || <code>CutMinorArcaneDmgGem</code> || — || 15× RawMagicyte, 15× Jade || 1× TM_EStone_arcaneDmg_minor || Crafting 6, Intellectual 2 || 2000
|-
| '''minor gem of holding''' || <code>CutMinorMPGem</code> || — || 15× RawMagicyte, 15× Jade || 1× TM_EStone_maxMP_minor || Crafting 6, Intellectual 2 || 2000
|-
| '''minor gem of learning''' || <code>CutMinorXPGainGem</code> || — || 15× RawMagicyte, 15× Jade || 1× TM_EStone_xpGain_minor || Crafting 6, Intellectual 2 || 2000
|-
| '''minor gem of regeneration''' || <code>CutMinorMPRegenRateGem</code> || — || 15× RawMagicyte, 15× Jade || 1× TM_EStone_mpRegenRate_minor || Crafting 6, Intellectual 2 || 2000
|-
| '''minor gem of resistance''' || <code>CutMinorArcaneResGem</code> || — || 15× RawMagicyte, 15× Jade || 1× TM_EStone_arcaneRes_minor || Crafting 6, Intellectual 2 || 2000
|-
| '''minor gem of wonder''' || <code>CutMinorArcaneWonderGem</code> || TableGemcutting || 100× RawMagicyte, 125× Jade || 1× TM_EStone_wonder_minor || Crafting 6, Intellectual 2, Artistic 2 || 6500
|-
| '''refine chemfuel from pomana mash''' || <code>TM_Make_ChemfuelFromPomanaMash</code> || BiofuelRefinery || 45× TM_RawPomanaMash || 35× Chemfuel || — || 2000
|-
| '''regrow body part (Druid only, 90% mana required)''' || <code>Regrowth</code> || — || 3× Medicine, 1× SeedofRegrowth, 4× ManaPotion || — || — || 750
|-
| '''regrow body part (Druid only, 90% mana required)''' || <code>UniversalRegrowth</code> || — || 2× Medicine, 1× SeedofRegrowth, 1× ManaPotion || — || — || 2000
|-
| '''rune carving''' || <code>TM_RuneCarveBodyPart</code> || — || 1× Medicine, 1× ManaPotion, 100× RawMagicyte || — || — || 5000
|-
| '''simmer mana potion''' || <code>TM_BrewManaPotion_ArcaneStove</code> || TM_ArcaneStove || 20× RawMagicyte, 2× MedicineHerbal || 1× ManaPotion || Cooking 5; TM_Enchanting || 900
|-
| '''spin bioferrite manaweave''' || <code>TM_Forge_ManaweaveFromBioferrite</code> || TableArcaneForge || 30× Bioferrite, 25× Cloth, 15× RawMagicyte || 40× TM_Manaweave || Crafting 6, Intellectual 4 || 3600
|-
| '''Thrum Bow''' || <code>ArcaneForge_ThrumBow</code> || TableArcaneForge || 50× Steel, 250× WoodLog, 250× RawMagicyte, 50× Jade, 2× Gold, 20× Silver, 1× ThrumboHorn || 1× TM_ThrumBow || Intellectual 10; TM_ArcaneArtifacts || 77700
|-
| '''thrumbo axe''' || <code>ArcaneForge_ThrumboAxe</code> || TableArcaneForge || 200× Steel, 50× WoodLog, 200× RawMagicyte, 50× Jade, 20× Silver, 2× ThrumboHorn || 1× TM_ThrumboAxe || Intellectual 8; TM_ArcaneApparel || 60000
|-
| '''thrumbo saber''' || <code>ArcaneForge_ThrumboSaber</code> || TableArcaneForge || 100× Steel, 200× RawMagicyte, 50× Jade, 200× Silver, 1× ThrumboHorn || 1× TM_ThrumboSaber || Intellectual 10; TM_ArcaneArtifacts || 40000
|-
| '''transmute bioferrite into arcalleum''' || <code>TM_Forge_ArcalleumFromBioferrite</code> || TableArcaneForge || 40× Bioferrite, 20× RawMagicyte || 10× TM_Arcalleum || Crafting 6, Intellectual 5 || 4200
|-
| '''upgrade rune engraving''' || <code>TM_UpgradeRuneCarvedPart</code> || — || 1× Medicine, 1× ManaPotion, 40× RawMagicyte || — || — || 3500
|}


{{RWoM}}
[[Category:RWoM]]
[[Category:Crafting]]
[[Category:Mechanics]]
