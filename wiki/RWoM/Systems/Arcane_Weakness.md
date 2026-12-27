= Arcane Weakness &amp; Arcane Curse =

'''Arcane Weakness''' (<code>TM_ArcaneWeakness</code>) is the strain applied by sustained magical overexertion in '''[[RWoM Overview|A RimWorld of Magic: Aetheric]]'''.

{{Home Table|header = Changed from Legacy RWoM (Fandom)|body =
<span style="color:white;">The old single-cast thresholds (25% / 45% / 79% mana per spell) were replaced in Aetheric by a '''rolling daily mana budget''': mages can safely spend up to '''300 mana per in-game day''' (configurable in Mod Settings) without strain. Spending beyond that budget progressively accumulates Arcane Weakness (max severity 45.0, natural decay '''-12/day''').</span>
}}

== Stages (<code>TM_ArcaneWeakness</code>) ==
{| class="wikitable"
! Stage !! Min Severity !! Effects &amp; Capacity Penalties
|-
| '''Weakened''' || 0.1 || Sight -20%, Consciousness -10%, Moving -20%
|-
| '''Drained''' || 5.0 || Moving -25%, Manipulation -10%, Consciousness -15%, Sight -30%, Hunger ×1.2, Rest Fall ×1.2, Vomiting (MTB 0.5d)
|-
| '''Severely Ill''' || 10.0 || Moving -40%, Manipulation -40%, Consciousness -30%, Sight -50%, Talking -20%, Pain +10%, Hunger ×1.4, Rest Fall ×1.4, Vomiting (MTB 0.2d)
|-
| '''Catatonic''' || 20.0 || Moving/Manipulation/Consciousness capped at 10%, Sight -50%, Talking -40%, Eating -20%, Blood Filtration/Pumping -20%, Pain +40%, Hunger ×2.0, Rest Fall ×2.0 (non-lethal)
|-
| '''Near Death''' || 39.0 || Moving/Manipulation/Consciousness capped at 5%, Sight -60%, Talking -50%, Eating -30%, Blood Filtration -35%, Blood Pumping capped at 25%, Pain +55%, Hunger ×2.2, Rest Fall ×2.2 (non-lethal)
|}

== Related: Arcane Curse (<code>TM_CursedHD</code>) ==
Pawns with the '''Cursed''' trait (<code>TM_CursedTD</code>) suffer persistent Arcane Weakness offset by powerful arcane bonuses that scale with curse severity:
{| class="wikitable"
! Stage !! Min Severity !! Consciousness !! Arcane Bonuses
|-
| '''Faded''' || 0.01 || +15% || +50% MP Regen, -20% Cooldown, +20% Arcane Dmg, +20% Max MP
|-
| '''Moderate''' || 5.0 || +25% || +100% MP Regen, -30% Cooldown, +40% Arcane Dmg, +35% Max MP
|-
| '''Heightened''' || 10.0 || +50% || +200% MP Regen, -40% Cooldown, +75% Arcane Dmg, +60% Max MP
|}

== Relief &amp; Mitigation ==
* '''[[RWoM: Aether Medicine]]''' — the '''Aether Stabilization Pod''' steadily cleanses <code>TM_ArcaneWeakness</code> alongside Aether Overload, Necrotic Chill, Void Dread, and Mute.
* '''Mod Settings''' — adjust the daily safe mana threshold or severity rate.

{{RWoM}}
[[Category:RWoM]]
[[Category:Mechanics]]
[[Category:Miscellaneous]]
