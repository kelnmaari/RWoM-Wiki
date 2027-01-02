# -*- coding: utf-8 -*-
r"""
Authoritative extractor for ALL 3,000 Spell & Might Mastery specializations across 9 languages.
Reads live C# source + Keyed XMLs directly from D:\golang\RWoM\RWoM:
  - RimWorldOfMagic/RimWorldOfMagic/ClassProgression/SpellMastery.cs      (996 choices, 332 abilities)
  - RimWorldOfMagic/RimWorldOfMagic/ClassProgression/KureSpellMastery.cs  (2,004 choices, 668 abilities)
  - RimWorldOfMagic/RimWorldOfMagic/AetherFlow/AetherClassSynergy.cs      (runtime switch effects)
  - v1.7/Languages/<Lang>/Keyed/*.xml                                     (TM_Mastery_* in all 9 languages)
Writes two complete, searchable, 9-language wiki documents:
  - content/classes_shared/spell_mastery_catalog.json       (RWoM/Classes/Spell_Mastery_Catalog)
  - content/classes_shared/kure_spell_mastery_catalog.json  (RWoM/Classes/Kure_Spell_Mastery_Catalog)
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from collections import defaultdict, OrderedDict
from pathlib import Path

RWOM_ROOT = Path(r"D:\golang\RWoM\RWoM")
WIKI_ROOT = Path(r"D:\golang\RWoM\RWoM-Wiki")
DATA_DIR = WIKI_ROOT / "data"
PACKS_DIR = DATA_DIR / "i18n_packs"
OUT_DIR = WIKI_ROOT / "content" / "classes_shared"

CS_CORE = RWOM_ROOT / "RimWorldOfMagic" / "RimWorldOfMagic" / "ClassProgression" / "SpellMastery.cs"
CS_KURE = RWOM_ROOT / "RimWorldOfMagic" / "RimWorldOfMagic" / "ClassProgression" / "KureSpellMastery.cs"
CS_SYN = RWOM_ROOT / "RimWorldOfMagic" / "RimWorldOfMagic" / "AetherFlow" / "AetherClassSynergy.cs"

LANG_MAP = [
    ("English", "en"),
    ("Russian", "ru"),
    ("ChineseSimplified", "zh"),
    ("Japanese", "ja"),
    ("Portuguese", "pt"),
    ("PortugueseBrazilian", "pt-BR"),
    ("Spanish", "es"),
    ("Turkish", "tr"),
    ("Ukrainian", "uk"),
]

SLOT_LABELS = {
    0: {"en": "Necrotic Miasma", "ru": "Некротический миазм", "zh": "死灵瘴气", "ja": "ネクロ瘴気", "pt": "Miasma Necrótico", "pt-BR": "Miasma Necrótico", "es": "Miasma Necrótico", "tr": "Nekrotik Miyazma", "uk": "Некротичний міазм"},
    1: {"en": "Wild Surge", "ru": "Дикий всплеск", "zh": "狂野涌动", "ja": "野生の奔流", "pt": "Surto Selvagem", "pt-BR": "Surto Selvagem", "es": "Oleada Salvaje", "tr": "Vahşi Dalgalanma", "uk": "Дикий сплеск"},
    2: {"en": "Anima Grace", "ru": "Благодать Анимы", "zh": "灵树恩典", "ja": "アニマの恩寵", "pt": "Graça de Anima", "pt-BR": "Graça de Anima", "es": "Gracia de Anima", "tr": "Anima Lütfu", "uk": "Благодать Аніми"},
    3: {"en": "Void Haze", "ru": "Дымка Пустоты", "zh": "虚空薄雾", "ja": "虚無の霧", "pt": "Névoa do Vazio", "pt-BR": "Niebla del Vacío", "es": "Niebla del Vacío", "tr": "Hiçlik Sisi", "uk": "Серпанок Порожнечі"},
}
SLOT_LABELS[3]["pt-BR"] = "Névoa do Vazio"

SLOT_BY_CONST = {
    "SlotNecrotic": 0,
    "SlotWildSurge": 1,
    "SlotAnimaGrace": 2,
    "SlotVoidHaze": 3,
}

CLASS_NAMES = {
    "rwom.fire": "Fire Mage",
    "rwom.ice": "Ice Mage",
    "rwom.lightning": "Lightning Mage",
    "rwom.arcanist": "Arcanist",
    "rwom.geomancer": "Geomancer",
    "rwom.technomancer": "Technomancer",
    "rwom.bloodmage": "Blood Mage",
    "rwom.necromancer": "Necromancer",
    "rwom.summoner": "Summoner",
    "rwom.druid": "Druid",
    "rwom.shaman": "Shaman",
    "rwom.brightmage": "Brightmage",
    "rwom.chronomancer": "Chronomancer",
    "rwom.warlock": "Warlock",
    "rwom.succubus": "Demon Kin / Succubus",
    "rwom.chaos": "Chaos Mage",
    "rwom.golemancer": "Golemancer",
    "rwom.priest": "Priest",
    "rwom.paladin": "Paladin",
    "rwom.bard": "Bard",
    "rwom.enchanter": "Enchanter",
    "rwom.empath": "Empath",
    "rwom.possessed": "Possessed",
    "rwom.shadow": "Shadow (Magic)",
    "rwom.weather": "Weather Mage",
    "rwom.gladiator": "Gladiator",
    "rwom.bladedancer": "Bladedancer",
    "rwom.sniper": "Sniper",
    "rwom.ranger": "Ranger",
    "rwom.monk": "Monk",
    "rwom.psionic": "Psionic",
    "rwom.deathknight": "Death Knight",
    "rwom.apothecary": "Apothecary",
    "rwom.commander": "Commander",
    "rwom.supersoldier": "Super Soldier",
    "rwom.faceless": "Faceless",
    "rwom.fieldmedic": "Field Medic",
    "rwom.shadowwalker": "Shadow (Might)",
    "rwom.theshadow": "Shadow (Might)",
    "rwom.wanderer": "Wanderer",
    "rwom.wayfarer": "Wayfarer",
    "rwom.shared": "Shared / Scrolls / Cantrips",
    "rwom.odyssey": "Odyssey DLC (Shared)",
}

UI_STRINGS = {
    "core_title": {
        "en": "Spell & Might Mastery Catalog (996 Forks)",
        "ru": "Каталог специализаций способностей (996 веток)",
        "zh": "法术与武技专精目录（996 个分支）",
        "ja": "魔法・武技マスタリー一覧（996分岐）",
        "pt": "Catálogo de Maestria de Habilidades (996 Ramos)",
        "pt-BR": "Catálogo de Maestria de Habilidades (996 Ramos)",
        "es": "Catálogo de Maestría de Habilidades (996 Ramas)",
        "tr": "Büyü ve Güç Ustalık Kataloğu (996 Dal)",
        "uk": "Каталог спеціалізацій здібностей (996 гілок)",
    },
    "core_snip": {
        "en": "Complete code-verified reference of all 332 core RWoM, Scroll, Shared, and Odyssey DLC abilities and their 996 Classic / Tactical / Aether mastery branches.",
        "ru": "Полный справочник из кода: все 332 способности RWoM, свитков, общих умений и Odyssey DLC и их 996 веток специализации (Классика / Тактика / Эфир).",
        "zh": "完整源码验证参考：全部 332 个核心、卷轴、通用与 Odyssey DLC 技能及其 996 个经典 / 战术 / 以太专精分支。",
        "ja": "コード検証済みの全332コア・巻物・共通・Odyssey DLCアビリティと996のクラシック/戦術/エーテル分岐。",
        "pt": "Referência completa das 332 habilidades principais, pergaminhos e Odyssey DLC e seus 996 ramos.",
        "pt-BR": "Referência completa das 332 habilidades principais, pergaminhos e Odyssey DLC e seus 996 ramos.",
        "es": "Referencia completa de las 332 habilidades principales, pergaminos y Odyssey DLC y sus 996 ramas.",
        "tr": "Tüm 332 temel, parşömen ve Odyssey DLC yeteneği ile 996 ustalık dalının tam referansı.",
        "uk": "Повний довідник усіх 332 основних здібностей, сувоїв і Odyssey DLC та їхніх 996 гілок спеціалізації.",
    },
    "kure_title": {
        "en": "Kure's AROM Mastery Catalog (2,004 Forks)",
        "ru": "Каталог специализаций Kure's AROM (2 004 ветки)",
        "zh": "Kure's AROM 职业专精目录（2,004 个分支）",
        "ja": "Kure's AROM マスタリー一覧（2,004分岐）",
        "pt": "Catálogo de Maestria Kure's AROM (2.004 Ramos)",
        "pt-BR": "Catálogo de Maestria Kure's AROM (2.004 Ramos)",
        "es": "Catálogo de Maestría Kure's AROM (2.004 Ramas)",
        "tr": "Kure's AROM Ustalık Kataloğu (2.004 Dal)",
        "uk": "Каталог спеціалізацій Kure's AROM (2 004 гілки)",
    },
    "kure_snip": {
        "en": "Complete code-verified reference of all 668 Kure custom-class Magic & Might abilities (2,004 handcrafted Classic / Tactical / Aether branches, IDs 10001–12004).",
        "ru": "Полный справочник из кода: все 668 способностей кастомных классов Kure's AROM (2 004 ручных ветки Классика / Тактика / Эфир, ID 10001–12004).",
        "zh": "完整源码验证参考：Kure's AROM 全部 668 个自定义魔法与武技技能（2,004 个手工分支，ID 10001–12004）。",
        "ja": "コード検証済みの Kure's AROM 全668魔法・武技アビリティ（2,004分岐、ID 10001–12004）。",
        "pt": "Referência completa das 668 habilidades Kure's AROM (2.004 ramos, IDs 10001–12004).",
        "pt-BR": "Referência completa das 668 habilidades Kure's AROM (2.004 ramos, IDs 10001–12004).",
        "es": "Referencia completa de las 668 habilidades Kure's AROM (2.004 ramas, IDs 10001–12004).",
        "tr": "Kure's AROM'un tüm 668 yeteneğinin (2.004 dal, ID 10001–12004) tam referansı.",
        "uk": "Повний довідник усіх 668 здібностей Kure's AROM (2 004 гілки, ID 10001–12004).",
    },
    "hdr_ability": {"en": "Ability", "ru": "Способность", "zh": "技能", "ja": "アビリティ", "pt": "Habilidade", "pt-BR": "Habilidade", "es": "Habilidad", "tr": "Yetenek", "uk": "Здібність"},
    "hdr_classic": {"en": "Classic", "ru": "Классика", "zh": "经典", "ja": "クラシック", "pt": "Clássico", "pt-BR": "Clássico", "es": "Clásico", "tr": "Klasik", "uk": "Класика"},
    "hdr_tactical": {"en": "Tactical", "ru": "Тактика", "zh": "战术", "ja": "戦術", "pt": "Tático", "pt-BR": "Tático", "es": "Táctico", "tr": "Taktik", "uk": "Тактика"},
    "hdr_aether": {"en": "Aether", "ru": "Эфир", "zh": "以太", "ja": "エーテル", "pt": "Éter", "pt-BR": "Éter", "es": "Éter", "tr": "Eter", "uk": "Ефір"},
    "hdr_fx": {"en": "Exact Code Multipliers & Effects", "ru": "Точные множители и эффекты (из кода)", "zh": "精确倍率与以太效果", "ja": "コード倍率・効果", "pt": "Multiplicadores e Efeitos", "pt-BR": "Multiplicadores e Efeitos", "es": "Multiplicadores y Efectos", "tr": "Çarpanlar ve Etkiler", "uk": "Точні множники та ефекти"},
}

INTRO_CORE = {
    "en": (
        "Complete, code-extracted reference of **every single core specialization fork** in **A RimWorld of Magic: Aetheric v1.7.2.144** "
        "(`SpellMastery.cs`, IDs `1–996`): **332 unique abilities × 3 branches = 996 handcrafted choices**.\n\n"
        "- **How to unlock & swap:** Reach **Master / Ascended** stage (or **Level 10+** on legacy saves). The **first pick is free** directly inside the **Grimoire Tree** footer bar. Switching later uses a **Magic Circle ritual** (`200 Raw Magicyte` for class abilities, `100 Raw Magicyte + 1× scroll` for scroll-learned abilities, within `5` tiles).\n"
        "- **Full mechanics guide:** see [[RWoM/Systems/Class_Progression|Class Progression, Aether Synergy & Skill Tree]].\n"
        "- **Kure custom classes:** see [[RWoM/Classes/Kure_Spell_Mastery_Catalog|Kure's AROM Mastery Catalog (2,004 forks)]].\n"
    ),
    "ru": (
        "Полный справочник, извлечённый напрямую из кода **A RimWorld of Magic: Aetheric v1.7.2.144** "
        "(`SpellMastery.cs`, ID `1–996`): **332 уникальных способности × 3 ветки = 996 ручных специализаций**.\n\n"
        "- **Открытие и смена:** стадия **Мастер / Вознесённый** (или **ур. 10+** на старых сохранениях). **Первый выбор бесплатный** прямо в нижней панели **Дерева гримуара**. Повторная смена проводится **ритуалом на Магическом круге** (`200` сырого магицита для классовых, `100 + 1× свиток` для свитковых, в радиусе `5` клеток).\n"
        "- **Полный разбор механик:** [[RWoM/Systems/Class_Progression|Прогрессия классов, синергия с Эфиром и дерево скиллов]].\n"
        "- **Кастомные классы Kure:** [[RWoM/Classes/Kure_Spell_Mastery_Catalog|Каталог специализаций Kure's AROM (2 004 ветки)]].\n"
    ),
    "zh": (
        "由 **A RimWorld of Magic: Aetheric v1.7.2.144** 源码（`SpellMastery.cs`，ID `1–996`）直接提取：**332 个技能 × 3 分支 = 996 个专精**。达到 **Master / Ascended**（旧存档 **10 级+**）即可在魔导书技能树底部**免费首次选择**；更换需在魔法阵举行仪式（职业技能 `200` 魔晶，卷轴技能 `100 + 1× 卷轴`，半径 `5` 格）。\n\n"
        "- [[RWoM/Systems/Class_Progression|职业进阶与以太协同]] · [[RWoM/Classes/Kure_Spell_Mastery_Catalog|Kure's AROM 专精目录 (2,004)]]\n"
    ),
    "ja": (
        "**A RimWorld of Magic: Aetheric v1.7.2.144**（`SpellMastery.cs`、ID `1–996`）から直接抽出：**332スキル × 3分岐 = 996種類**。**Master / Ascended**（旧セーブ **Lv.10+**）で**初回無料**選択、変更は魔法陣儀式（クラス `200` 魔晶 / 巻物 `100 + 巻物×1`、半径 `5` マス）。\n\n"
        "- [[RWoM/Systems/Class_Progression|クラス進行・エーテル共鳴]] · [[RWoM/Classes/Kure_Spell_Mastery_Catalog|Kure's AROM 一覧 (2,004)]]\n"
    ),
    "pt": (
        "Referência extraída do código de **A RimWorld of Magic: Aetheric v1.7.2.144** (`SpellMastery.cs`, IDs `1–996`): **332 habilidades × 3 ramos = 996 especializações**. Desbloqueia em **Master / Ascended** (ou **Nív. 10+** em saves antigos). **1.ª escolha grátis** na árvore do Grimório; troca via ritual no Círculo Mágico (`200` / `100 + pergaminho`, raio `5`).\n\n"
        "- [[RWoM/Systems/Class_Progression|Progressão e Sinergia Etérea]] · [[RWoM/Classes/Kure_Spell_Mastery_Catalog|Catálogo Kure's AROM (2.004)]]\n"
    ),
    "pt-BR": (
        "Referência extraída do código de **A RimWorld of Magic: Aetheric v1.7.2.144** (`SpellMastery.cs`, IDs `1–996`): **332 habilidades × 3 ramos = 996 especializações**. Desbloqueia em **Master / Ascended** (ou **Nív. 10+** em saves antigos). **1ª escolha grátis** na árvore do Grimório; troca via ritual no Círculo Mágico (`200` / `100 + pergaminho`, raio `5`).\n\n"
        "- [[RWoM/Systems/Class_Progression|Progressão e Sinergia Etérea]] · [[RWoM/Classes/Kure_Spell_Mastery_Catalog|Catálogo Kure's AROM (2.004)]]\n"
    ),
    "es": (
        "Referencia extraída de **A RimWorld of Magic: Aetheric v1.7.2.144** (`SpellMastery.cs`, IDs `1–996`): **332 habilidades × 3 ramas = 996 especializaciones**. Se desbloquea en **Master / Ascended** (o **Niv. 10+** en guardados antiguos). **Primera elección gratis** en el árbol del Grimorio; cambiar usa ritual (`200` / `100 + pergamino`, radio `5`).\n\n"
        "- [[RWoM/Systems/Class_Progression|Progresión y Sinergia Etérea]] · [[RWoM/Classes/Kure_Spell_Mastery_Catalog|Catálogo Kure's AROM (2.004)]]\n"
    ),
    "tr": (
        "**A RimWorld of Magic: Aetheric v1.7.2.144** (`SpellMastery.cs`, ID `1–996`) kodundan çıkarıldı: **332 yetenek × 3 dal = 996 uzmanlık**. **Master / Ascended** (eski kayıtlarda **Sv. 10+**) aşamasında açılır. **İlk seçim ücretsiz**; değişim Büyü Çemberi ritüeliyle yapılır (`200` / `100 + parşömen`, yarıçap `5`).\n\n"
        "- [[RWoM/Systems/Class_Progression|Sınıf İlerlemesi ve Eter Sinerjisi]] · [[RWoM/Classes/Kure_Spell_Mastery_Catalog|Kure's AROM Kataloğu (2.004)]]\n"
    ),
    "uk": (
        "Повний довідник із коду **A RimWorld of Magic: Aetheric v1.7.2.144** (`SpellMastery.cs`, ID `1–996`): **332 здібності × 3 гілки = 996 спеціалізацій**. Відкривається на етапі **Master / Ascended** (або **рів. 10+** на старих збереженнях). **Перший вибір безкоштовний** у дереві Гримуара; зміна — ритуал на Магічному колі (`200` / `100 + сувій`, радіус `5`).\n\n"
        "- [[RWoM/Systems/Class_Progression|Прогресія та синергія з Ефіром]] · [[RWoM/Classes/Kure_Spell_Mastery_Catalog|Каталог Kure's AROM (2 004)]]\n"
    ),
}

INTRO_KURE = {
    "en": (
        "Complete, code-extracted reference of **all 668 handcrafted Kure's AROM custom-class ability forks** (`KureSpellMastery.cs`, IDs `10001–12004`): "
        "**668 abilities × 3 branches = 2,004 specializations**. Kept separate from core numbering (`1–996`) so core saves never shift when Kure is absent or updated.\n\n"
        "> [!NOTE] **Where these live:** *Kure's AROM 1.7 (Unofficial)* itself is not modified — all 2,004 forks and their 9-language strings ship directly inside **A RimWorld of Magic: Aetheric** (`KureSpellMastery.cs` + `TM_KureMastery.xml`).\n\n"
        "- **Runtime support:** executed via data-driven fields in `AetherClassSynergy.NotifyAbilityCast`, `ActualManaCost`, `ActualStaminaCost`, cooldown multipliers, and `Patch_GenExplosion_DoExplosion_KureMasteryRadius`.\n"
        "- **Core RWoM catalog:** see [[RWoM/Classes/Spell_Mastery_Catalog|Spell & Might Mastery Catalog (996 forks)]].\n"
    ),
    "ru": (
        "Полный справочник всех **668 ручных развилок для кастомных классов Kure's AROM** (`KureSpellMastery.cs`, ID `10001–12004`): "
        "**668 способностей × 3 ветки = 2 004 специализации**. Хранятся отдельно от основной нумерации (`1–996`), чтобы сохранения не сдвигались при отсутствии или обновлении Kure.\n\n"
        "> [!NOTE] **Где находятся:** сам мод *Kure's AROM 1.7 (Unofficial)* **не изменялся** — все 2 004 специализации и их переводы на 9 языков встроены в основной **A RimWorld of Magic: Aetheric** (`KureSpellMastery.cs` + `TM_KureMastery.xml`).\n\n"
        "- **Исполнение в бою:** полностью реальные эффекты через `AetherClassSynergy.NotifyAbilityCast`, стоимость маны/выносливости, множители КД и патч радиуса взрывов `Patch_GenExplosion_DoExplosion_KureMasteryRadius`.\n"
        "- **Основной каталог RWoM:** [[RWoM/Classes/Spell_Mastery_Catalog|Каталог специализаций способностей (996 веток)]].\n"
    ),
    "zh": (
        "Kure's AROM 全部 **668 个自定义技能 × 3 分支 = 2,004 个专精**（`KureSpellMastery.cs`，ID `10001–12004`）。*Kure's AROM* 本体未被修改，全部分支均内置于主模组 **A RimWorld of Magic: Aetheric**。\n\n"
        "- [[RWoM/Classes/Spell_Mastery_Catalog|核心专精目录 (996)]]\n"
    ),
    "ja": (
        "Kure's AROM の全 **668スキル × 3分岐 = 2,004分岐**（`KureSpellMastery.cs`、ID `10001–12004`）。*Kure's AROM* 本体は未改変で、すべて **A RimWorld of Magic: Aetheric** 本体に内蔵されています。\n\n"
        "- [[RWoM/Classes/Spell_Mastery_Catalog|コアマスタリー一覧 (996)]]\n"
    ),
    "pt": (
        "Todas as **668 habilidades Kure's AROM × 3 ramos = 2.004 especializações** (`KureSpellMastery.cs`, IDs `10001–12004`). O mod *Kure's AROM* não foi alterado — tudo vem integrado em **A RimWorld of Magic: Aetheric**.\n\n"
        "- [[RWoM/Classes/Spell_Mastery_Catalog|Catálogo Principal (996)]]\n"
    ),
    "pt-BR": (
        "Todas as **668 habilidades Kure's AROM × 3 ramos = 2.004 especializações** (`KureSpellMastery.cs`, IDs `10001–12004`). O mod *Kure's AROM* não foi alterado — tudo vem integrado em **A RimWorld of Magic: Aetheric**.\n\n"
        "- [[RWoM/Classes/Spell_Mastery_Catalog|Catálogo Principal (996)]]\n"
    ),
    "es": (
        "Las **668 habilidades de Kure's AROM × 3 ramas = 2.004 especializaciones** (`KureSpellMastery.cs`, IDs `10001–12004`). El mod *Kure's AROM* no fue modificado: todo reside en **A RimWorld of Magic: Aetheric**.\n\n"
        "- [[RWoM/Classes/Spell_Mastery_Catalog|Catálogo Principal (996)]]\n"
    ),
    "tr": (
        "Tüm **668 Kure's AROM yeteneği × 3 dal = 2.004 uzmanlık** (`KureSpellMastery.cs`, ID `10001–12004`). *Kure's AROM* modu değiştirilmedi — hepsi **A RimWorld of Magic: Aetheric** içinde yer alır.\n\n"
        "- [[RWoM/Classes/Spell_Mastery_Catalog|Ana Ustalık Kataloğu (996)]]\n"
    ),
    "uk": (
        "Усі **668 здібностей Kure's AROM × 3 гілки = 2 004 спеціалізації** (`KureSpellMastery.cs`, ID `10001–12004`). Сам мод *Kure's AROM* не змінювався — усе вбудовано в **A RimWorld of Magic: Aetheric**.\n\n"
        "- [[RWoM/Classes/Spell_Mastery_Catalog|Основний каталог (996)]]\n"
    ),
}

def load_mastery_strings() -> dict[str, dict[str, str]]:
    res: dict[str, dict[str, str]] = {}
    for rim_lang, code in LANG_MAP:
        d: dict[str, str] = {}
        keyed_dir = RWOM_ROOT / "v1.7" / "Languages" / rim_lang / "Keyed"
        for xp in sorted(keyed_dir.glob("*.xml")):
            try:
                root = ET.fromstring(xp.read_text(encoding="utf-8-sig"))
            except Exception:
                continue
            for el in root:
                if el.tag.startswith("TM_Mastery_") and el.text:
                    d[el.tag[len("TM_Mastery_"):]] = el.text.strip()
        res[code] = d
    return res

def load_ability_labels() -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = defaultdict(dict)
    labels_path = DATA_DIR / "labels.json"
    if labels_path.exists():
        raw = json.loads(labels_path.read_text(encoding="utf-8"))
        for dn, m in raw.items():
            if isinstance(m, dict):
                out[dn].update(m)
    ab_full_path = DATA_DIR / "abilities_full.json"
    if ab_full_path.exists():
        af = json.loads(ab_full_path.read_text(encoding="utf-8"))
        if isinstance(af, dict):
            for dn, entry in af.items():
                if isinstance(entry, dict) and entry.get("label"):
                    out[dn].setdefault("en", entry["label"])
    for _, code in LANG_MAP:
        if code == "en":
            continue
        pp = PACKS_DIR / f"abilities_{code}.json"
        if pp.exists():
            pk = json.loads(pp.read_text(encoding="utf-8"))
            if isinstance(pk, dict):
                for dn, val in pk.items():
                    if isinstance(val, dict) and val.get("label"):
                        out[dn][code] = val["label"]
                    elif isinstance(val, list) and val and val[0]:
                        out[dn][code] = str(val[0])
    return out

def parse_switch_effects() -> dict[str, dict]:
    txt = CS_SYN.read_text(encoding="utf-8")
    effects: dict[str, dict] = {}
    # Find switch (active.Id) block inside NotifyAbilityCast
    m = re.search(r"switch \(active\.Id\)\s*\{(.*?)^\s*\}", txt, re.S | re.M)
    if not m:
        return effects
    body = m.group(1)
    for cm in re.finditer(r'case "([^"]+)":(.*?)(?=case "|\Z)', body, re.S):
        cid = cm.group(1)
        stmt = cm.group(2)
        fx: dict = {}
        sm = re.search(r"burstSlot\s*=\s*TMAetherImpurityRegistry\.(\w+)", stmt)
        if sm and sm.group(1) in SLOT_BY_CONST:
            fx["burstSlot"] = SLOT_BY_CONST[sm.group(1)]
        if "prismatic_flux" == cid:
            fx["prismatic"] = True
        am = re.search(r"burstAmount\s*=\s*([0-9.]+)f?", stmt)
        if am:
            fx["burstAmount"] = float(am.group(1))
        if "burstAtCaster = true" in stmt:
            fx["atCaster"] = True
        cons = re.search(r"consumeAtCaster\s*=\s*([0-9.]+)f?", stmt)
        if cons:
            fx["consume"] = float(cons.group(1))
        mr = re.search(r"manaRefundPct\s*=\s*([0-9.]+)f?", stmt)
        if mr:
            fx["manaRefundPct"] = float(mr.group(1))
        mrf = re.search(r"RefundMana\(caster,\s*([0-9.]+)f?\)", stmt)
        if mrf:
            fx["manaRefundFlat"] = float(mrf.group(1))
        sr = re.search(r"staminaRefund\s*=\s*([0-9.]+)f?", stmt)
        if sr:
            fx["staminaRefund"] = float(sr.group(1))
        ley = re.search(r"Density\s*>=\s*([0-9.]+)f?", stmt)
        if ley:
            fx["leyThreshold"] = float(ley.group(1))
        if "CanHealNaturally" in stmt:
            hm = re.search(r"Heal\(([0-9.]+)f?\)", stmt)
            if hm:
                fx["heal"] = float(hm.group(1))
        if "TM_ApothecaryHerbsHD" in stmt:
            fx["special"] = "+5 Herbs stock"
        if "TM_HateHD" in stmt:
            fx["special"] = "Boosts Hate"
        if "TM_ChiHD" in stmt:
            fx["special"] = "Boosts Chi"
        if "TM_PsionicHD" in stmt:
            fx["special"] = "Boosts Psionic Energy"
        effects[cid] = fx
    # Pre-switch special cases
    effects.setdefault("palshield_bulwark", {})["special"] = "+0.20 Shield severity"
    effects.setdefault("bestow_vigour", {})["special"] = "+15% rest, +10% food"
    effects.setdefault("resonant_anthem", {})["special"] = "+10% joy, +6% rest"
    effects.setdefault("gentle_ballad", {})["special"] = "Heal 2 injury"
    return effects

def parse_choices_file(path: Path, switch_fx: dict[str, dict]) -> list[dict]:
    choices: list[dict] = []
    text = path.read_text(encoding="utf-8")
    current_section = ""
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("// ==="):
            current_section = s.strip("/= ").strip()
            continue
        m = re.match(
            r'^new\(\s*(\d+)\s*,\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*(null|"[^"]*")\s*,\s*([^,]+?)\s*,\s*(null|"[^"]*")(.*)\)\s*,?\s*$',
            s,
        )
        if not m:
            continue
        num = int(m.group(1))
        cid = m.group(2)
        spell = m.group(3)
        scroll = None if m.group(4) == "null" else m.group(4).strip('"')
        class_raw = m.group(5).strip()
        class_id = None if class_raw == "null" else (
            "rwom.weather" if "WeatherMageProgression" in class_raw else class_raw.strip('"')
        )
        ab_def = None if m.group(6) == "null" else m.group(6).strip('"')
        rest = m.group(7)

        def grab_float(name: str, default: float = 0.0) -> float:
            fm = re.search(rf"\b{name}\s*:\s*([0-9.]+)f?", rest)
            return float(fm.group(1)) if fm else default

        def grab_int(name: str, default: int = -1) -> int:
            im = re.search(rf"\b{name}\s*:\s*(-?\d+)", rest)
            return int(im.group(1)) if im else default

        dmg = grab_float("damageFactor", 1.0)
        rad = grab_float("radiusFactor", 1.0)
        mana = grab_float("manaCostFactor", 1.0)
        cd = grab_float("cooldownFactor", 1.0)
        stam = grab_float("staminaCostFactor", 1.0)
        is_aether = bool(re.search(r"\bisAetherBranch\s*:\s*true", rest))
        is_uni = bool(re.search(r"\bisUniversal\s*:\s*true", rest))
        is_might = bool(re.search(r"\bdomain\s*:\s*(?:DisciplineDomain|D)\.Might", rest))
        bm = re.search(r"\bbranch\s*:\s*(?:MasteryBranch|B)\.(\w+)", rest)
        branch = bm.group(1) if bm else ("Aether" if is_aether else ("Classic" if dmg > 1.0 else "Tactical"))

        burst_slot = grab_int("aetherBurstSlot", -1)
        burst_amt = grab_float("aetherBurstAmount", 0.0)
        at_caster = bool(re.search(r"\baetherAtCaster\s*:\s*true", rest))
        consume = grab_float("aetherConsume", 0.0)
        mana_ref_flat = grab_float("manaRefundFlat", 0.0)
        mana_ref_pct = grab_float("manaRefundPct", 0.0)
        stam_ref = grab_float("staminaRefund", 0.0)
        ley_thr = grab_float("leyThreshold", 0.0)
        ley_mana = grab_float("leyManaRefundPct", 0.0)
        ley_stam = grab_float("leyStaminaRefund", 0.0)

        # Merge switch-based runtime effects if data fields not set
        sfx = switch_fx.get(cid, {})
        if burst_slot < 0 and "burstSlot" in sfx:
            burst_slot = sfx["burstSlot"]
            burst_amt = sfx.get("burstAmount", 0.0)
            at_caster = sfx.get("atCaster", at_caster)
        if consume <= 0 and "consume" in sfx:
            consume = sfx["consume"]
        if mana_ref_pct <= 0 and "manaRefundPct" in sfx:
            mana_ref_pct = sfx["manaRefundPct"]
        if mana_ref_flat <= 0 and "manaRefundFlat" in sfx:
            mana_ref_flat = sfx["manaRefundFlat"]
        if stam_ref <= 0 and "staminaRefund" in sfx:
            stam_ref = sfx["staminaRefund"]
        if ley_thr <= 0 and "leyThreshold" in sfx:
            ley_thr = sfx["leyThreshold"]

        choices.append({
            "number": num,
            "id": cid,
            "spell": spell,
            "scroll": scroll,
            "classId": class_id,
            "abilityDef": ab_def,
            "domain": "Might" if is_might else "Magic",
            "branch": branch,
            "isAether": is_aether,
            "isUniversal": is_uni,
            "dmg": dmg,
            "rad": rad,
            "mana": mana,
            "cd": cd,
            "stam": stam,
            "burstSlot": burst_slot,
            "burstAmt": burst_amt,
            "atCaster": at_caster,
            "consume": consume,
            "manaRefFlat": mana_ref_flat,
            "manaRefPct": mana_ref_pct,
            "stamRef": stam_ref,
            "leyThr": ley_thr,
            "leyMana": ley_mana,
            "leyStam": ley_stam,
            "prismatic": sfx.get("prismatic", False),
            "heal": sfx.get("heal", 0.0),
            "special": sfx.get("special", ""),
            "section": current_section,
        })
    return choices

def fmt_pct(factor: float, word: str) -> str | None:
    if abs(factor - 1.0) < 0.001:
        return None
    pct = round((factor - 1.0) * 100)
    sign = "+" if pct > 0 else ""
    return f"{sign}{pct}% {word}"

def format_effects_compact(c: dict, lang: str) -> str:
    parts: list[str] = []
    for k, w in (
        ("dmg", "dmg"),
        ("rad", "rad"),
        ("mana", "mana"),
        ("stam", "stam"),
        ("cd", "CD"),
    ):
        s = fmt_pct(c[k], w)
        if s:
            parts.append(s)
    if c["prismatic"]:
        parts.append("shifting burst")
    elif c["burstSlot"] >= 0 and c["burstAmt"] > 0:
        sname = SLOT_LABELS.get(c["burstSlot"], {}).get(lang, f"slot {c['burstSlot']}")
        where = " @self" if c["atCaster"] else ""
        parts.append(f"+{c['burstAmt']:.2f} {sname}{where}")
    if c["consume"] > 0:
        parts.append(f"-{c['consume']:.2f} Aether")
    if c["manaRefPct"] > 0:
        thr = f" @≥{round(c['leyThr']*100)}%" if c["leyThr"] > 0 else ""
        parts.append(f"ref {round(c['manaRefPct']*100)}% mana{thr}")
    if c["leyMana"] > 0:
        parts.append(f"ref {round(c['leyMana']*100)}% mana @≥{round(c['leyThr']*100)}%")
    if c["manaRefFlat"] > 0:
        parts.append(f"+{c['manaRefFlat']:.2f} mana")
    if c["stamRef"] > 0:
        thr = f" @≥{round(c['leyThr']*100)}%" if c["leyThr"] > 0 else ""
        parts.append(f"+{c['stamRef']:.2f} stam{thr}")
    if c["leyStam"] > 0:
        parts.append(f"+{c['leyStam']:.2f} stam @≥{round(c['leyThr']*100)}%")
    if c["heal"] > 0:
        parts.append(f"heal {c['heal']:g}")
    if c["special"]:
        parts.append(c["special"])
    return ", ".join(parts) if parts else "—"

def esc_cell(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()

def build_group_table(spell_groups: list[list[dict]], m_strings: dict[str, str], ab_labels: dict[str, dict[str, str]], lang: str, include_class: bool = False) -> str:
    h_ab = UI_STRINGS["hdr_ability"][lang]
    h_cl = UI_STRINGS["hdr_classic"][lang]
    h_ta = UI_STRINGS["hdr_tactical"][lang]
    h_ae = UI_STRINGS["hdr_aether"][lang]
    h_fx = UI_STRINGS["hdr_fx"][lang]

    lines = [
        f"| {h_ab} | `DefName` | {h_cl} | {h_ta} | {h_ae} | {h_fx} |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for grp in spell_groups:
        first = grp[0]
        dn = first["abilityDef"] or first["spell"]
        lbl = ab_labels.get(dn, {}).get(lang) or ab_labels.get(dn, {}).get("en") or dn
        lbl_str = f"**{esc_cell(lbl)}**"
        if first["scroll"]:
            lbl_str += f" *(scroll: `{first['scroll']}`)*"
        by_b = {"Classic": [], "Tactical": [], "Aether": []}
        for c in grp:
            by_b.setdefault(c["branch"], []).append(c)

        def cell_for(bname: str) -> str:
            items = by_b.get(bname, [])
            if not items:
                return "—"
            texts = []
            for c in items:
                t = m_strings.get(c["id"]) or c["id"]
                texts.append(esc_cell(t))
            return "<br/>".join(texts)

        fx_parts = []
        for bname, short_tag in (("Classic", "C"), ("Tactical", "T"), ("Aether", "A")):
            for c in by_b.get(bname, []):
                f = format_effects_compact(c, lang)
                if f != "—":
                    fx_parts.append(f"**{short_tag}:** {f}")
        fx_str = esc_cell("; ".join(fx_parts)) if fx_parts else "—"
        lines.append(f"| {lbl_str} | `{dn}` | {cell_for('Classic')} | {cell_for('Tactical')} | {cell_for('Aether')} | {fx_str} |")
    return "\n".join(lines)

def generate_core_doc(choices: list[dict], mastery_strings: dict[str, dict[str, str]], ab_labels: dict[str, dict[str, str]]) -> dict:
    # Group by spell keeping declaration order of first appearance
    by_spell: OrderedDict[str, list[dict]] = OrderedDict()
    for c in choices:
        by_spell.setdefault(c["spell"], []).append(c)

    # Group spells by logical category (Class / Domain / Odyssey / Shared)
    groups: OrderedDict[str, list[list[dict]]] = OrderedDict()
    for spell, grp in by_spell.items():
        first = grp[0]
        if first["number"] >= 991:
            gkey = "rwom.odyssey"
        elif first["classId"]:
            gkey = first["classId"]
        elif first["isUniversal"] or first["scroll"]:
            gkey = "rwom.shared"
        else:
            gkey = "rwom.shared"
        groups.setdefault(gkey, []).append(grp)

    # Sort classes neatly: Magic first, then Might, then Shared/Odyssey
    def sort_key(item):
        gk, gl = item
        if gk == "rwom.shared":
            return (2, gk)
        if gk == "rwom.odyssey":
            return (3, gk)
        dom = gl[0][0]["domain"]
        return (0 if dom == "Magic" else 1, CLASS_NAMES.get(gk, gk))

    ordered_groups = sorted(groups.items(), key=sort_key)

    locales = {}
    for _, code in LANG_MAP:
        ms = mastery_strings[code]
        intro = INTRO_CORE.get(code, INTRO_CORE["en"])
        sections = [intro]
        for gk, s_groups in ordered_groups:
            cname = CLASS_NAMES.get(gk, gk)
            dom_tag = s_groups[0][0]["domain"]
            if gk in ("rwom.shared", "rwom.odyssey"):
                sections.append(f"\n## {cname} ({len(s_groups)})\n")
            else:
                sections.append(f"\n## {cname} · {dom_tag} ({len(s_groups)})\n")
            sections.append(build_group_table(s_groups, ms, ab_labels, code))
        locales[code] = {
            "title": UI_STRINGS["core_title"][code],
            "snippet": UI_STRINGS["core_snip"][code],
            "body": "\n".join(sections),
        }

    return {
        "id": "RWoM/Classes/Spell_Mastery_Catalog",
        "section": "Classes",
        "sidebarOrder": 1,
        "sources": [
            {"label": "RWoM/ClassProgression/SpellMastery.cs", "url": "https://github.com/kelnmaari/RWoM/blob/main/RimWorldOfMagic/RimWorldOfMagic/ClassProgression/SpellMastery.cs"},
            {"label": "RWoM/AetherFlow/AetherClassSynergy.cs", "url": "https://github.com/kelnmaari/RWoM/blob/main/RimWorldOfMagic/RimWorldOfMagic/AetherFlow/AetherClassSynergy.cs"},
            {"label": "RWoM/v1.7/Languages/English/Keyed/TM_AetherClassSynergy.xml", "url": "https://github.com/kelnmaari/RWoM/blob/main/v1.7/Languages/English/Keyed/TM_AetherClassSynergy.xml"},
        ],
        "locales": locales,
    }

def generate_kure_doc(choices: list[dict], mastery_strings: dict[str, dict[str, str]], ab_labels: dict[str, dict[str, str]]) -> dict:
    by_spell: OrderedDict[str, list[dict]] = OrderedDict()
    for c in choices:
        by_spell.setdefault(c["spell"], []).append(c)

    groups: OrderedDict[str, list[list[dict]]] = OrderedDict()
    for spell, grp in by_spell.items():
        sec = grp[0]["section"] or f"Kure {grp[0]['domain']}"
        # Friendly short section header
        sec_clean = re.sub(r"\s*\([^)]*\)\s*", "", sec).strip()
        groups.setdefault(sec_clean, []).append(grp)

    locales = {}
    for _, code in LANG_MAP:
        ms = mastery_strings[code]
        intro = INTRO_KURE.get(code, INTRO_KURE["en"])
        sections = [intro]
        for sname, s_groups in groups.items():
            sections.append(f"\n## {sname} ({len(s_groups)})\n")
            sections.append(build_group_table(s_groups, ms, ab_labels, code))
        locales[code] = {
            "title": UI_STRINGS["kure_title"][code],
            "snippet": UI_STRINGS["kure_snip"][code],
            "body": "\n".join(sections),
        }

    return {
        "id": "RWoM/Classes/Kure_Spell_Mastery_Catalog",
        "section": "Classes",
        "sidebarOrder": 2,
        "sources": [
            {"label": "RWoM/ClassProgression/KureSpellMastery.cs", "url": "https://github.com/kelnmaari/RWoM/blob/main/RimWorldOfMagic/RimWorldOfMagic/ClassProgression/KureSpellMastery.cs"},
            {"label": "RWoM/v1.7/Languages/English/Keyed/TM_KureMastery.xml", "url": "https://github.com/kelnmaari/RWoM/blob/main/v1.7/Languages/English/Keyed/TM_KureMastery.xml"},
        ],
        "locales": locales,
    }

def main():
    switch_fx = parse_switch_effects()
    mastery_strings = load_mastery_strings()
    ab_labels = load_ability_labels()

    core = parse_choices_file(CS_CORE, switch_fx)
    kure = parse_choices_file(CS_KURE, switch_fx)

    missing_en_core = [c["id"] for c in core if c["id"] not in mastery_strings["en"]]
    missing_en_kure = [c["id"] for c in kure if c["id"] not in mastery_strings["en"]]
    print(f"Parsed core={len(core)} choices ({len({c['spell'] for c in core})} spells), missing EN keys={len(missing_en_core)}")
    if missing_en_core:
        print("  missing core EN:", missing_en_core[:10])
    print(f"Parsed kure={len(kure)} choices ({len({c['spell'] for c in kure})} spells), missing EN keys={len(missing_en_kure)}")
    if missing_en_kure:
        print("  missing kure EN:", missing_en_kure[:10])

    # Check parity across all 9 languages
    for _, code in LANG_MAP:
        ms = mastery_strings[code]
        miss = sum(1 for c in core + kure if c["id"] not in ms)
        print(f"  lang {code:5}: total keys={len(ms)}, missing across 3000={miss}")

    core_doc = generate_core_doc(core, mastery_strings, ab_labels)
    kure_doc = generate_kure_doc(kure, mastery_strings, ab_labels)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    p_core = OUT_DIR / "spell_mastery_catalog.json"
    p_kure = OUT_DIR / "kure_spell_mastery_catalog.json"
    p_core.write_text(json.dumps(core_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    p_kure.write_text(json.dumps(kure_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {p_core} ({p_core.stat().st_size:,} bytes)")
    print(f"Wrote {p_kure} ({p_kure.stat().st_size:,} bytes)")

if __name__ == "__main__":
    main()
