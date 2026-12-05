# -*- coding: utf-8 -*-
"""Shared reward tables. entries: (item id, count, weight). Higher weight = more common."""

TABLES = {
    "crate_1": {"title": "기본 보급 상자", "icon": "minecraft:chest", "entries": [
        ("minecraft:bread", 8, 3), ("minecraft:cooked_beef", 6, 3), ("minecraft:torch", 32, 3),
        ("minecraft:iron_ingot", 6, 2), ("minecraft:coal", 16, 2), ("minecraft:oak_log", 32, 2),
        ("minecraft:leather", 6, 2), ("minecraft:arrow", 24, 2), ("minecraft:bone_meal", 16, 2),
        ("lightmanscurrency:coin_iron", 2, 2), ("minecraft:copper_ingot", 16, 2), ("minecraft:white_wool", 8, 1),
    ]},
    "crate_2": {"title": "모험가 보급 상자", "icon": "minecraft:barrel", "entries": [
        ("minecraft:iron_ingot", 16, 3), ("minecraft:gold_ingot", 8, 2), ("minecraft:golden_carrot", 12, 3),
        ("minecraft:ender_pearl", 4, 2), ("minecraft:lapis_lazuli", 24, 2), ("minecraft:redstone", 32, 2),
        ("minecraft:experience_bottle", 8, 2), ("lightmanscurrency:coin_iron", 6, 2), ("minecraft:name_tag", 1, 1),
        ("minecraft:saddle", 1, 1), ("minecraft:amethyst_shard", 16, 1), ("paraglider:spirit_orb", 1, 1),
    ]},
    "crate_3": {"title": "보물 상자", "icon": "minecraft:gold_block", "entries": [
        ("minecraft:diamond", 3, 3), ("minecraft:emerald", 12, 3), ("minecraft:golden_apple", 3, 3),
        ("lightmanscurrency:coin_gold", 3, 2), ("minecraft:netherite_scrap", 1, 1), ("paraglider:spirit_orb", 2, 2),
        ("minecraft:experience_bottle", 24, 2), ("apotheosis:sigil_of_socketing", 1, 1), ("minecraft:totem_of_undying", 1, 1),
        ("minecraft:ender_pearl", 12, 2),
    ]},
    "crate_4": {"title": "전설 상자", "icon": "minecraft:diamond_block", "entries": [
        ("minecraft:diamond", 8, 3), ("minecraft:netherite_ingot", 1, 2), ("minecraft:enchanted_golden_apple", 1, 2),
        ("lightmanscurrency:coin_emerald", 1, 3), ("paraglider:heart_container", 1, 2), ("paraglider:stamina_vessel", 1, 2),
        ("minecraft:totem_of_undying", 2, 2), ("apotheosis:sigil_of_socketing", 2, 2), ("minecraft:elytra", 1, 1),
    ]},
    "food_box": {"title": "도시락 꾸러미", "icon": "solonion:lunchbag", "entries": [
        ("farmersdelight:beef_stew", 4, 2), ("farmersdelight:mixed_salad", 4, 2), ("farmersdelight:apple_pie", 1, 2),
        ("brewinandchewin:pizza", 1, 1), ("culturaldelights:chicken_roll", 1, 1), ("corn_delight:taco", 4, 2),
        ("minecraft:cake", 1, 1), ("minecraft:golden_carrot", 8, 2), ("oceansdelight:fugu_roll", 4, 1),
    ]},
    "fish_box": {"title": "낚시꾼 상자", "icon": "tide:fishing_journal", "entries": [
        ("tide:bait", 16, 3), ("tide:lucky_bait", 4, 2), ("tide:magnetic_bait", 4, 1), ("tide:iron_line", 1, 1),
        ("minecraft:cooked_salmon", 12, 2), ("minecraft:nautilus_shell", 2, 1), ("lightmanscurrency:coin_iron", 4, 2),
    ]},
    "magic_box": {"title": "마법 재료 상자", "icon": "ars_nouveau:source_gem", "entries": [
        ("ars_nouveau:source_gem", 8, 3), ("irons_spellbooks:arcane_essence", 8, 3), ("minecraft:amethyst_shard", 16, 2),
        ("minecraft:lapis_lazuli", 32, 2), ("minecraft:glowstone_dust", 16, 2), ("irons_spellbooks:upgrade_orb", 1, 1),
        ("minecraft:experience_bottle", 12, 2),
    ]},
    "farm_choice": {"title": "농부의 선택", "icon": "minecraft:wheat_seeds", "entries": [
        ("farmersdelight:cabbage_seeds", 16, 1), ("farmersdelight:tomato_seeds", 16, 1), ("farmersdelight:rice", 16, 1),
        ("corn_delight:corn_seeds", 16, 1), ("minecraft:bone_meal", 64, 1), ("minecraft:oak_sapling", 16, 1),
        ("minecraft:cherry_sapling", 8, 1),
    ]},
    "build_choice": {"title": "건축가의 선택", "icon": "minecraft:bricks", "entries": [
        ("minecraft:stone_bricks", 64, 1), ("minecraft:oak_planks", 64, 1), ("minecraft:spruce_planks", 64, 1),
        ("minecraft:glass", 64, 1), ("minecraft:bricks", 64, 1), ("minecraft:deepslate_tiles", 64, 1),
        ("minecraft:white_concrete", 64, 1), ("minecraft:lantern", 16, 1),
    ]},
    "gear_choice": {"title": "장인의 선택", "icon": "minecraft:netherite_chestplate", "entries": [
        ("minecraft:netherite_ingot", 2, 1), ("paraglider:heart_container", 2, 1), ("minecraft:elytra", 1, 1),
        ("apotheosis:sigil_of_socketing", 4, 1), ("minecraft:enchanted_golden_apple", 2, 1), ("lightmanscurrency:coin_diamond", 1, 1),
    ]},
}
