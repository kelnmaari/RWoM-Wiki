# -*- coding: utf-8 -*-
r"""
Backfills missing English and Russian item descriptions in data/item_descs/{en,ru}.json
for playable RWoM items that lacked localized XML text (golems, Mage Tower entrances,
Aetheric Crystalloid defs, brand scrolls, teleport pods, etc.).
Runs cleanly after extract_items_recipes.py.
"""
from __future__ import annotations
import json
from pathlib import Path

DATA_DIR = Path(r"D:\golang\RWoM\RWoM-Wiki\data")
DESCS_DIR = DATA_DIR / "item_descs"

EN_FILL = {
    "TM_GraniteGolem": "A heavy granite construct animated by a Golemancer. Extremely durable tank and tireless stoneworker/hauler.",
    "TM_LimestoneGolem": "A sturdy limestone construct animated by a Golemancer. Balances durability and construction speed for colony labor.",
    "TM_MarbleGolem": "A refined marble construct animated by a Golemancer. Enhances room beauty while performing colony labor and defense.",
    "TM_SandstoneGolem": "A fast, lighter sandstone construct animated by a Golemancer. Quick to build and agile for hauling and early defense.",
    "TM_SlateGolem": "A dark slate construct animated by a Golemancer. Reliable frontline blocker and mason suited to harsh biomes.",
    "TM_StoneGolem": "A stone construct animated by a Golemancer. Powered by mana/energy cores; performs heavy hauling, mining, and melee defense.",
    "TM_MageTowerEntrance": "Portal entrance leading into the instanced Mage Tower dungeon. Interact with drafted or selected colonists to explore, solve clues, and claim arcane loot.",
    "TM_MageTowerLibraryStair": "Stairwell inside the Mage Tower connecting floor levels and granting access to upper library archives and rare spellbooks.",
}

RU_FILL = {
    "TM_GraniteGolem": "Тяжёлый гранитный голем, созданный Големантом. Очень живучий танк и неутомимый строитель/носильщик.",
    "TM_LimestoneGolem": "Прочный известняковый голем Големанта. Баланс живучести и скорости для хозяйственных работ колонии.",
    "TM_MarbleGolem": "Изящный мраморный голем Големанта. Повышает красоту помещений, помогает в труде и защите.",
    "TM_SandstoneGolem": "Быстрый лёгкий голем из песчаника. Дёшев в создании, шустрый носильщик и ранний защитник.",
    "TM_SlateGolem": "Тёмный сланцевый голем Големанта. Надёжный боец передовой и каменщик для суровых биомов.",
    "TM_StoneGolem": "Каменный голем, созданный Големантом. Работает от энергоядра маны: переносит грузы, копает и держит удар.",
    "TM_MageTowerEntrance": "Вход-портал в отдельную локацию Башни Мага. Отправьте отряд для исследования этажей, разгадывания подсказок и добычи редких артефактов.",
    "TM_MageTowerLibraryStair": "Лестница внутри Башни Мага, ведущая между этажами к архивам библиотеки и редким книгам заклинаний.",
    "SpellOf_BrandArcane": "Свиток заклинания «Арканное клеймо». Позволяет изучить способность нанесения магического клейма, ослабляющего цель к магии.",
    "SpellOf_BrandMelee": "Свиток навыка «Боевое клеймо». Позволяет изучить метку ближнего боя, усиливающую урон по цели.",
    "TM_BoneGolem": "Костяной голем Големанта, собранный из костей и магии. Лёгкий и быстрый помощник и боец.",
    "TM_BoneGolem_Workstation": "Верстак и место отдыха для Костяного голема. Здесь голем заряжается и получает улучшения.",
    "TM_CrabHaulerGolem": "Крабообразный голем-носильщик. Специализируется на быстрой переноске ресурсов по колонии.",
    "TM_CrabHauler_Workstation": "Верстак и зарядная станция для Голема-краба.",
    "TM_GhostGolem": "Призрачный голем Големанта. Быстрый эфирный слуга для разведки и поддержки.",
    "TM_GhostGolem_Workstation": "Станция привязки и подзарядки Призрачного голема.",
    "TM_WardSphereGolem": "Защитная сфера-голем. Патрулирует территорию и поддерживает союзников магическим прикрытием.",
    "TM_WardSphere_Workstation": "Станция зарядки и настройки Защитной сферы.",
    "TM_GolemEnergyCore": "Энергетическое ядро для питания и усиления големов Големанта.",
    "TM_GolemancerWand": "Жезл Големанта — ускоряет управление големами, их ремонт и усиливает магический фокус.",
    "TM_InfernalRift": "Инфернальный разлом — опасная аномалия/призыв, из которой появляются демонические существа.",
    "TM_TeleportPod_IV": "Капсула телепортации IV уровня — увеличенная дальность и вместимость переброски по карте мира.",
    "TM_TeleportPod_V": "Капсула телепортации V уровня — максимальная дальность и эффективность мгновенной переброски.",
    "TM_MagicSphere_Workstation": "Станция зарядки и обслуживания Магической сферы.",
    "TM_ManaSphereGolem": "Магическая сфера-голем — парящий помощник и стрелок, питающийся маной.",
    "TM_ManaSphere_Workstation": "Станция зарядки Магической сферы.",
    "TM_ManaConcentrator": "Концентратор маны — аккумулирует и стабилизирует поток маны для магической инфраструктуры колонии.",
    "TM_AR_CrystalOutcrop": "Светящееся скопление кристаллов в карманных измерениях Aether Realms. Добыча даёт сырой магоцит и 1 аспектный манакристалл.",
    "TM_AR_Reliquary": "Запечатанный эфирный реликварий Северного Святилища (Aether Realms). Открывается после победы над боссом измерения: гарантированная реликвия + шанс редкой книги.",
    "TM_AR_RiftExit": "Обратный портал внутри карманного измерения Aether Realms. Разблокируется только после убийства всех боссов измерения!",
    "TM_AR_RiftGate": "Врата эфирного разлома (3×3, Aether Realms). Заряжаются 2 000 ед. эфира или кристаллами (+375 за шт.) для открытия одного из 5 измерений.",
    "TM_AC_Crysteel": "Криссталь (Aetheric Crystalloid) — высокопрочный магический сплав для оружия, брони и инструментов древесных големов.",
    "TM_AC_Crystal": "Эфирный кристалл (Aetheric Crystalloid) — базовый строительный и энергетический ресурс расы кристаллоидов.",
    "TM_AC_Crystalsilk": "Кристаллошёлк (Aetheric Crystalloid) — ткань из тончайших кристаллических нитей для одежды и мантий.",
    "TM_AC_AnimusCrystal": "Кристалл Анимуса — концентрированный пси-кристалл для продвинутых технологий кристаллоидов.",
    "TM_AC_EkrianShard": "Осколок Экрии — редкий кристалл высокой плотности для топового вооружения и монолитов.",
    "TM_AC_ConjuredCrystal": "Сотворённый кристалл — временно материализованный ресурс для конструкций кристаллоидов.",
    "TM_AC_AnimaBud": "Бутон Анимы — плод/материал, выращиваемый культиватором Анимы.",
    "TM_AC_AnimaCultivator": "Культиватор Анимы — устройство для выращивания и накопления бутонов Анимы.",
    "TM_AC_AnimaIncubator": "Инкубатор Анимы — станция созревания и производства кристаллических структур.",
    "TM_AC_CrysteelRefinery": "Очиститель крисстали — перерабатывает сырьё в прочные слитки крисстали.",
    "TM_AC_ConstructHub": "Узел конструктов — управляет и поддерживает автономных стражей кристаллоидов.",
    "TM_AC_CollectiveSiegeHub": "Осадный узел коллектива — тяжёлый командный/артиллерийский комплекс кристаллоидов.",
    "TM_AC_EkrianMonolith": "Монолит Экрии — мощное резонансное сооружение, усиливающее окрестную инфраструктуру кристаллоидов.",
    "TM_AC_ResonanceGenerator": "Резонансный генератор — источник энергии для зданий кристаллоидов.",
    "TM_AC_ResonanceLens": "Резонансная линза — фокусирует кристаллический луч для оборонительных и промышленных построек.",
    "TM_AC_ResonanceSpire": "Резонансный шпиль — дальнобойная опора резонансной сети и обороны.",
    "TM_AC_StrandExtractor": "Экстрактор нитей — извлекает кристаллошёлк для производства экипировки.",
    "TM_AC_SynthesisTubes": "Синтезирующие трубки — лабораторный блок выращивания и преобразования кристаллов.",
    "TM_AC_PanelWall": "Кристаллическая панельная стена — прочное защитное укрепление кристаллоидов.",
    "TM_AC_MineableCrystal": "Месторождение эфирных кристаллов — добывается шахтёрами.",
    "TM_AC_PreserverStation": "Станция Хранителя — поддерживает и ремонтирует конструкт-Хранитель.",
    "TM_AC_AnimaPrism": "Призма Анимы — автономный/союзный кристаллический юнит поддержки.",
    "TM_AC_MicroPrism": "Микропризма — малый кристаллический дрон-помощник.",
    "TM_AC_Prism": "Призма — боевой кристаллический конструкт кристаллоидов.",
    "TM_AC_ThetaPrism": "Тета-призма — усиленный кристаллический конструкт.",
    "TM_AC_Guardian": "Страж кристаллоидов — бронированный защитник.",
    "TM_AC_Colossus": "Колосс кристаллоидов — сверхтяжёлый осадный конструкт.",
    "TM_AC_Preserver": "Хранитель — защитный/восстанавливающий конструкт кристаллоидов.",
    "TM_AC_Specter": "Спектр — быстрый и скрытный конструкт кристаллоидов.",
    "TM_AC_ArmorMantle": "Бронемантия кристаллоидов — тяжёлая защитная накидка из крисстали и кристаллошёлка.",
    "TM_AC_Jumpsuit": "Комбинезон кристаллоидов — базовая удобная одежда с лёгкой защитой.",
    "TM_AC_ShieldBelt": "Кристаллический щитовой пояс — поглощает входящий урон снарядов в бою.",
    "TM_AC_AnnihilationStaff": "Посох аннигиляции — разрушительное дальнобойное оружие кристаллоидов.",
    "TM_AC_ColossusCannon": "Пушка Колосса — тяжёлое осадное орудие.",
    "TM_AC_CycleCannon": "Циклическая пушка — скорострельная энергопушка против плотных волн.",
    "TM_AC_PreserverZapper": "Разрядник Хранителя — защитное оружие ближней/средней дистанции.",
    "TM_AC_PrismZapper": "Разрядник Призмы — точное энергетическое оружие.",
    "TM_AC_PsiBeamCaster": "Пси-лучевой излучатель — концентрированный пси-луч против бронированных целей.",
    "TM_AC_PsichargeHeavyLancer": "Тяжёлое пси-копьё — дальнобойная бронебойная винтовка.",
    "TM_AC_PsichargeLancer": "Пси-копьё — точное зарядное оружие среднего/дальнего боя.",
    "TM_AC_PsichargeRifle": "Пси-зарядная винтовка — надёжное основное стрелковое оружие кристаллоидов.",
    "TM_AC_ShardCaster": "Осколочный излучатель — стреляет высокоскоростными кристаллическими осколками.",
    "TM_AC_ShardPistol": "Осколочный пистолет — лёгкое побочное оружие.",
    "TM_AC_ShardRifle": "Осколочная винтовка — сбалансированное боевое оружие.",
    "TM_AC_ShardScatterer": "Осколочный дробовик — сокрушителен в коридорах на ближней дистанции.",
}


def main():
    items = json.loads((DATA_DIR / "items_db.json").read_text(encoding="utf-8"))
    en_path = DESCS_DIR / "en.json"
    ru_path = DESCS_DIR / "ru.json"
    en = json.loads(en_path.read_text(encoding="utf-8"))
    ru = json.loads(ru_path.read_text(encoding="utf-8"))

    en_added = 0
    ru_added = 0
    for dn, txt in EN_FILL.items():
        if dn in items and not en.get(dn):
            en[dn] = txt
            en_added += 1
    for dn, txt in RU_FILL.items():
        if dn in items and not ru.get(dn):
            ru[dn] = txt
            ru_added += 1

    # Fallback: for any remaining empty RU item that has EN text, copy EN so item detail never looks blank
    ru_fallback = 0
    for dn in items:
        if not ru.get(dn) and en.get(dn):
            ru[dn] = en[dn]
            ru_fallback += 1

    en_path.write_text(json.dumps(en, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    ru_path.write_text(json.dumps(ru, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    rem_en = [k for k in items if not en.get(k)]
    rem_ru = [k for k in items if not ru.get(k)]
    print(f"Filled EN={en_added}, RU={ru_added} (fallback={ru_fallback}). Remaining empty: EN={len(rem_en)} {rem_en}, RU={len(rem_ru)}")


if __name__ == "__main__":
    main()
