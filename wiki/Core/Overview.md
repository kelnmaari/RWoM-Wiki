{{Infobox Addon
|title=RWoM Core: Aetheric
|image=Core_Preview.png
|packageId=huginn.rwom.core
|version=1.7.2.6
|gameVersion=1.7
|requires=Harmony
|workshop=https://steamcommunity.com/sharedfiles/filedetails/?id=3833946439
|github=https://github.com/kelnmaari/RWOM-Core
}}

Shared, vendor-neutral '''Ability Framework &amp; integration API''' for '''[[RWoM Overview|A RimWorld of Magic: Aetheric]]''' and third-party addons. Contains zero third-party assembly references.

== Key API Surfaces ==
* '''Stable Spell IDs''' (<code>AbilityCore</code>, <code>SpellIdentityExtension</code>) — identify abilities independently of display names or defName renames.
* '''Unified Resource Access''' (<code>TMResource</code>) — read, spend, and restore Mana, Stamina, Spirit, Chi, Blood, Psionic, Hate, Light, Herbs, and custom addon resources.
* '''Read-Only Spell &amp; Class Queries''' (<code>PawnSpellKnowledge</code>, <code>PawnDisciplines</code>) — inspect learned abilities, ranks, upgrades, autocast, and progression paths.
* '''Cast Eligibility &amp; Ownership''' (<code>AbilityCasting</code>, <code>CastOwnership</code>) — yield autocast cleanly to external AI mods (e.g., Ability AI).
* '''Lifecycle Event Bus''' (<code>RWoMEvents</code>) — exception-isolated events: <code>SpellCast</code>, <code>ClassChanged</code>, <code>AtlasNodeChanged</code>, and <code>AetherSilenceDetonated</code>.
* '''Aether Pipe Consumer Contract''' (<code>IAetherPipeConsumer</code>) — connect addon buildings to <code>AetherPipeNetwork</code> (Pure Mana <code>-1</code> and impurities <code>0..3</code>) depending on Core only.
* '''Colony Atlas Satellite Cluster API''' (<code>AtlasClusterBuilder</code>, <code>AtlasClusterRegistry</code>) — attach external sub-constellations to the Atlas rim.

== What Core Does Not Do ==
Core does not grant classes, abilities, or mana on its own; always pair it with '''[[RWoM Overview|A RimWorld of Magic: Aetheric]]'''.

{{RWoM}}
[[Category:Core]]
[[Category:API]]
