# Builds the server shop: config/lightmanscurrency/PersistentTraders.json (Lightman's Currency 2.3.0.6).
# Two creative network traders, reached from a Trading Terminal (block, portable item or /lcterminal):
#   cosmos_general (잡화점) sells convenience items for coins (a coin sink, nothing that skips progression)
#   cosmos_buyer (매입소) buys bulk farm and mob goods for small change, each trade 2 times per player per day
# Prices in copper coins (1 copper coin = 1 copper ingot via the mint; iron = 10, gold = 100).
# Usage: python gen_shop.py <output PersistentTraders.json>
import json
import sys

DAY_MS = 24 * 60 * 60 * 1000
COINS = [('diamond', 10000), ('emerald', 1000), ('gold', 100), ('iron', 10), ('copper', 1)]


def price(copper):
    value = []
    for name, size in COINS:
        amount, copper = divmod(copper, size)
        if amount:
            value.append({'Coin': f'lightmanscurrency:coin_{name}', 'Amount': amount})
    return {'type': 'lightmanscurrency:coins', 'Chain': 'main', 'Value': value}


def trade(direction, item, count, copper, per_day=None):
    data = {'SellItem': {'id': item, 'count': count}, 'TradeType': direction, 'Price': price(copper)}
    if per_day:
        data['Rules'] = [{'Type': 'lightmanscurrency:player_trade_limit', 'Limit': per_day, 'ForgetTime': DAY_MS}]
    return data


SALE = [
    # item, count, price in copper, per-player daily limit
    ('minecraft:name_tag', 1, 200, None),
    ('minecraft:saddle', 1, 200, None),
    ('minecraft:ender_pearl', 4, 100, None),
    ('minecraft:experience_bottle', 16, 300, 2),
    ('minecraft:slime_ball', 8, 50, None),
    ('minecraft:sponge', 1, 100, None),
    ('minecraft:blue_ice', 8, 100, None),
    ('minecraft:glow_ink_sac', 4, 40, None),
    ('minecraft:lily_pad', 8, 20, None),
    ('minecraft:moss_block', 16, 20, None),
    ('minecraft:cherry_sapling', 4, 30, None),
    ('minecraft:jungle_sapling', 4, 30, None),
    ('minecraft:dark_oak_sapling', 4, 30, None),
    ('minecraft:acacia_sapling', 4, 30, None),
    ('minecraft:mangrove_propagule', 4, 30, None),
    ('waystones:warp_scroll', 4, 100, None),
    ('waystones:return_scroll', 4, 60, None),
    ('farmersdelight:cabbage_seeds', 8, 20, None),
    ('farmersdelight:tomato_seeds', 8, 20, None),
    ('farmersdelight:rice', 8, 20, None),
    ('farmersdelight:onion', 8, 20, None),
    ('minecraft:firework_rocket', 32, 100, None),
    ('exposure:black_and_white_film', 2, 100, None),
    ('exposure:color_film', 2, 200, None),
    # Higher-value goods (December 2026): players already held 2,400 to 75,000 copper worth of coins on day one,
    # so these give quest coins somewhere to go. Decorative or convenience only; nothing skips progression.
    ('minecraft:experience_bottle', 64, 1200, 1),
    ('minecraft:sniffer_egg', 1, 1000, None),
    ('minecraft:creeper_head', 1, 1000, None),
    ('minecraft:zombie_head', 1, 1000, None),
    ('minecraft:skeleton_skull', 1, 1000, None),
    ('minecraft:piglin_head', 1, 1000, None),
    ('waystones:waystone', 1, 2000, None),
    ('waystones:warp_stone', 1, 3000, None),
    ('minecraft:heart_of_the_sea', 1, 3000, None),
    ('minecraft:coast_armor_trim_smithing_template', 1, 2000, None),
    ('minecraft:wild_armor_trim_smithing_template', 1, 2000, None),
    ('minecraft:dune_armor_trim_smithing_template', 1, 2000, None),
    ('minecraft:sentry_armor_trim_smithing_template', 1, 2000, None),
    ('minecraft:wayfinder_armor_trim_smithing_template', 1, 3000, None),
    ('minecraft:eye_armor_trim_smithing_template', 1, 5000, None),
    ('minecraft:silence_armor_trim_smithing_template', 1, 10000, None),
    ('minecraft:totem_of_undying', 1, 5000, 1),
    ('minecraft:enchanted_golden_apple', 1, 10000, 1),
]

PURCHASE = [
    # item, count the player hands in, payout in copper; every trade 2 times per player per day
    ('minecraft:wheat', 64, 10),
    ('minecraft:carrot', 64, 10),
    ('minecraft:potato', 64, 10),
    ('minecraft:beetroot', 64, 10),
    ('minecraft:sugar_cane', 64, 10),
    ('minecraft:melon_slice', 64, 10),
    ('minecraft:pumpkin', 16, 10),
    ('minecraft:sweet_berries', 64, 10),
    ('minecraft:cocoa_beans', 32, 10),
    ('farmersdelight:cabbage', 32, 10),
    ('farmersdelight:tomato', 32, 10),
    ('farmersdelight:onion', 32, 10),
    ('farmersdelight:rice', 32, 10),
    ('minecraft:cod', 16, 10),
    ('minecraft:salmon', 16, 10),
    ('minecraft:egg', 16, 10),
    ('minecraft:white_wool', 32, 10),
    ('minecraft:feather', 32, 10),
    ('minecraft:leather', 16, 20),
    ('minecraft:honeycomb', 8, 20),
    ('minecraft:rotten_flesh', 64, 10),
    ('minecraft:bone', 32, 10),
    ('minecraft:string', 32, 10),
    ('minecraft:spider_eye', 16, 10),
    ('minecraft:gunpowder', 16, 20),
]


def build():
    general = {
        'Type': 'lightmanscurrency:item_trader', 'ID': 'cosmos_general', 'Name': '잡화점', 'OwnerName': '서버',
        'Trades': [trade('SALE', i, n, p, d) for i, n, p, d in SALE],
    }
    buyer = {
        'Type': 'lightmanscurrency:item_trader', 'ID': 'cosmos_buyer', 'Name': '매입소', 'OwnerName': '서버',
        'Trades': [trade('PURCHASE', i, n, p, 2) for i, n, p in PURCHASE],
    }
    return {'Traders': [general, buyer], 'Auctions': []}


if __name__ == '__main__':
    with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as out:
        json.dump(build(), out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(f'{len(SALE)} sale trades, {len(PURCHASE)} purchase trades')
