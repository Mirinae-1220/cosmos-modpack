# -*- coding: utf-8 -*-
"""Year group: bounty board (repeatable) + server chronicle (milestones, completionist, finale)."""
import glob, importlib.util, os, re
from dsl import Q, chapter

DAY = 86400
WEEK = 7 * DAY
HERE = os.path.dirname(os.path.abspath(__file__))
IRON = "lightmanscurrency:coin_iron"
GOLD = "lightmanscurrency:coin_gold"
EMER = "lightmanscurrency:coin_emerald"
DIAM = "lightmanscurrency:coin_diamond"

bounty = chapter("bounty", "19. 현상금 게시판", "year", "minecraft:bell",
                 ["하루, 사흘, 이레마다 다시 받을 수 있는 의뢰입니다. 철 코인 이상을 버는 주요 창구입니다."], [
    Q("board", 0, 0, "게시판 안내", "",
      ["이 장의 의뢰는 &a반복 퀘스트&r입니다. 보상을 받으면 정해진 시간(현실 시간 기준으로 하루, 사흘 또는 이레)이 지난 뒤 다시 할 수 있습니다.",
       "납품 의뢰는 물건을 &c실제로 가져갑니다&r. 코인 주조기로는 구리 주괴만 구리 코인으로 바꿀 수 있고, 철 코인 이상은 퀘스트와 의뢰, 친구와의 거래, 매입소로 얻습니다. ATM에서는 같은 종류 코인 10개를 한 단계 위 코인 1개로 바꿀 수 있습니다.",
       "오른쪽 두 줄은 이레마다 받는 큰 의뢰로, 자동화 공장과 후반 장비를 갖춘 뒤를 위한 것입니다. 이레 의뢰는 코인보다 인장, 보석 가루, 전설 상자처럼 잡화점에서 팔지 않는 보상을 많이 줍니다. 맨 오른쪽 합동 의뢰는 여러 분야의 물건을 한꺼번에 내는 의뢰입니다."],
      ["check"], [], [], size=1.5, shape="hexagon", optional=True),
    Q("wheat", 2, -2, "곡물 납품", "밀 64개",
      ["밀 64개를 납품하면 철 코인 2개를 드립니다. 하루에 한 번 받을 수 있습니다.",
       "밭을 넓혔거나 Create 수확기를 돌리고 있다면 좋은 부수입이 됩니다."],
      ["give:minecraft:wheat*64"], [f"item:{IRON}*2"], [], repeat=DAY),
    Q("stew", 2, -0.5, "요리 납품", "소고기 스튜 8그릇",
      ["&e소고기 스튜&r 8그릇을 납품하세요. 조리용 냄비에 생소고기, 당근, 감자를 넣어 만듭니다.",
       "하루에 한 번, 철 코인 3개와 경험치를 드립니다."],
      ["give:farmersdelight:beef_stew*8"], [f"item:{IRON}*3", "xpp:100"], [], repeat=DAY),
    Q("stone", 2, 1, "건축 자재 납품", "석재 벽돌 128개",
      ["석재 벽돌 128개를 납품하면 철 코인 2개를 드립니다.",
       "채석과 제련을 자동으로 돌리는 공장이 있다면 꾸준한 수입원이 됩니다."],
      ["give:minecraft:stone_bricks*128"], [f"item:{IRON}*2"], [], repeat=DAY),
    Q("ore", 2, 2.5, "광물 납품", "석탄 64개, 청금석 32개",
      ["석탄 64개와 청금석 32개를 납품하면 철 코인 3개를 드립니다. 하루에 한 번 받을 수 있습니다.",
       "석탄과 청금석은 코인 주조기에 넣을 수 없으니, 광산에서 남는 몫은 이곳으로 가져오세요."],
      ["give:minecraft:coal*64", "give:minecraft:lapis_lazuli*32"], [f"item:{IRON}*3"], [], repeat=DAY),
    Q("undead", 4, -1.5, "언데드 소탕", "언데드 30마리",
      ["좀비, 스켈레톤, 드라우그르 같은 &c언데드&r 30마리를 처치하세요. 모드 언데드도 셉니다.",
       "하루에 한 번 받을 수 있고, 처치 수는 보상을 받을 때마다 다시 셉니다. 보석 세공에 쓰는 보석 가루도 함께 드립니다."],
      ["killtag:minecraft:undead*30"], [f"item:{IRON}*3", "xpp:200", "item:apotheosis:gem_dust*4"], [], repeat=DAY),
    Q("raid", 4, 0, "약탈자 사냥", "습격대 몬스터 3마리",
      ["약탈자, 변명자, 마녀, 환술사, 얼음술사 같은 습격대 몬스터 3마리를 처치하세요.",
       "약탈자 전초기지와 밤길의 순찰대, 환술사의 오두막과 얼음술사의 오두막 근처에서 만날 수 있습니다. 사흘에 한 번 받을 수 있습니다."],
      ["killtag:minecraft:raiders*3"], [f"item:{GOLD}*1", "table:crate_2"], [], repeat=3 * DAY),
    Q("boss", 4, 1.5, "보스 현상금", "보스 1마리",
      ["보스 하나를 처치하세요. '보스 사다리' 장과 각 차원 장의 보스 대부분이 해당하지만, 환술사, 돌연변이 몹, 와일드파이어, 워든은 세지 않습니다.",
       "사흘에 한 번, 금 코인 3개와 보물 상자를 드립니다. 처치는 마지막 일격을 넣은 사람(파티를 맺었다면 그 파티)에게 인정됩니다."],
      ["killtag:c:bosses*1"], [f"item:{GOLD}*3", "table:crate_3"], [], repeat=3 * DAY),

    # --- deliveries (x=6) ---
    Q("rice", 6, -2, "논밭 납품", "쌀 32개, 양배추 32개",
      ["Farmer's Delight의 &e쌀&r 32개와 양배추 32개를 납품하면 철 코인 2개를 드립니다. 하루에 한 번 받을 수 있습니다.",
       "쌀은 물이 한 칸 고인 흙에 심고, 다 자라면 &e벼&r가 나옵니다. 벼를 식칼을 든 채 도마에 올려 썰거나 Create 맷돌에 갈면 쌀과 짚이 나옵니다. 양배추는 일반 밭에서 자라고, 처음 심을 씨앗은 물가나 해변의 야생 작물에서 얻습니다."],
      ["give:farmersdelight:rice*32", "give:farmersdelight:cabbage*32"], [f"item:{IRON}*2"], [], repeat=DAY),
    Q("crawfish", 6, -0.5, "가재 납품", "Crawfish 16개",
      ["강과 늪 바닥을 기어 다니는 가재를 잡아 &eCrawfish&r 16개를 납품하면 철 코인 2개를 드립니다. 하루에 한 번 받을 수 있습니다.",
       "가재 한 마리에서 1개가 나옵니다. &c불에 탄 채 죽으면 익힌 가재(Cooked Crawfish)가 나와 납품할 수 없으니&r 화염 무기는 잠시 내려놓으세요."],
      ["give:wetland_whimsy:crawfish*16"], [f"item:{IRON}*2"], [], repeat=DAY),
    Q("splashtail", 6, 1, "생선 납품", "물보라꼬리치 16마리",
      ["날 &e물보라꼬리치&r 16마리를 납품하면 철 코인 2개와 경험치를 드립니다. 하루에 한 번 받을 수 있습니다.",
       "가장 쉬운 방법은 바다에서 낚시를 하는 것으로, 물보라꼬리치는 바다 낚시에서 자주 걸리는 물고기입니다. 바다에서 4~8마리씩 떼 지어 헤엄치는 물보라꼬리치를 잡아도 날 물보라꼬리치가 나옵니다."],
      ["give:fishofthieves:splashtail*16"], [f"item:{IRON}*2", "xpp:50"], [], repeat=DAY),
    Q("wine", 6, 2.5, "와인 납품", "사과 와인 4병",
      ["&e사과 와인&r 4병을 납품하면 금 코인 1개를 드립니다. 숙성에 시간이 걸리는 물건이라 사흘에 한 번 받을 수 있습니다.",
       "사과 압착기로 짠 사과 주스를 에이징 배럴에 넣어 숙성시키면 사과 와인이 됩니다. 배럴을 여러 개 돌려 두면 납품할 몫과 집에서 마실 몫을 함께 마련할 수 있습니다."],
      ["give:vinery:apple_wine*4"], [f"item:{GOLD}*1"], [], repeat=3 * DAY),

    # --- hunting (x=8) ---
    Q("redcap", 8, -1.5, "빈 언덕 소탕", "붉은모자 10마리",
      ["황혼의 숲에 사는 &c붉은모자&r 10마리를 처치하세요. 하루에 한 번 받을 수 있습니다.",
       "붉은모자는 숲 곳곳의 작은 빈 언덕, 중형 빈 언덕, 큰 빈 언덕 안에서 나옵니다. 언덕이 클수록 다른 몹도 많아지니 처음에는 작은 언덕부터 도세요."],
      ["kill:twilightforest:redcap*10"], [f"item:{IRON}*4", "xpp:200"], [], repeat=DAY),
    Q("aether_patrol", 8, 0, "에테르 순찰", "Zephyr 3마리, Cockatrice 5마리",
      ["에테르의 하늘을 떠다니는 &cZephyr&r 3마리와 땅 위를 걷는 Cockatrice 5마리를 처치하세요. 하루에 한 번 받을 수 있습니다.",
       "Zephyr는 눈덩이를 쏘아 사람을 밀어내니 섬 가장자리에서는 싸우지 마세요. Cockatrice는 독침을 쏘는 큰 새라 활이나 쇠뇌로 상대하면 편합니다."],
      ["kill:aether:zephyr*3", "kill:aether:cockatrice*5"], [f"item:{IRON}*5", "xpp:200"], [], repeat=DAY),
    Q("nargoyle", 8, 1.5, "나고일 사냥", "지하정원의 나고일 5마리",
      ["지하정원의 &c나고일&r 5마리를 처치하세요. 하루에 한 번 받을 수 있습니다.",
       "나고일은 지하정원 여러 지역에 나타나 멀리서 뛰어올라 덮치는 괴물입니다. 벽을 등지고 방패를 들고 있으면 기습을 받아 내기 쉽습니다. 언데드가 아니라서 '언데드 소탕' 의뢰에는 세지 않습니다."],
      ["kill:undergarden:nargoyle*5"], [f"item:{IRON}*4", "xpp:200"], [], repeat=DAY),
    Q("shattered", 8, 3, "이면세계 원정", "셰터드 5마리",
      ["이면세계의 &c셰터드&r 5마리를 처치하세요. 사흘에 한 번 금 코인 2개와 모험가 보급품, 보석 가루를 드립니다.",
       "셰터드는 이면세계의 Echoing Forest와 Deeplands 생물군계에 나타납니다. 이면세계는 고대 도시의 차원문으로 가니 '네더와 지하' 장의 이면세계 퀘스트를 먼저 마치세요.",
       "마지막 일격을 넣은 사람의 처치 수가 오르고, 파티를 맺었다면 파티원 모두의 처치가 함께 쌓입니다."],
      ["kill:deeperdarker:shattered*5"], [f"item:{GOLD}*2", "table:crate_2", "item:apotheosis:gem_dust*8"], [], repeat=3 * DAY),

    # --- weekly bulk deliveries (x=10) ---
    Q("bulk_alloy", 10, -1.5, "공장 납품", "안산암 합금 512개, 이레마다",
      ["&e안산암 합금&r 512개를 납품하면 금 코인 2개, 보물 상자, 향상의 인장을 드립니다. 이레에 한 번 받을 수 있습니다.",
       "손으로 만들기에는 많은 양이니 Create 믹서로 안산암과 철 조각을 자동으로 섞는 라인을 만들어 두세요. 철 조각은 철 주괴를 조합하거나 자갈을 세척해 얻을 수 있습니다."],
      ["give:create:andesite_alloy*512"], [f"item:{GOLD}*2", "table:crate_3", "item:apotheosis:sigil_of_enhancement*1"], [], repeat=WEEK),
    Q("bulk_dishes", 10, 0, "잔치 납품", "볶음밥 64그릇, 이레마다",
      ["&e볶음밥&r 64그릇을 납품하면 금 코인 2개, 소켓의 인장, 보석 가루를 드립니다. 이레에 한 번 받을 수 있습니다.",
       "볶음밥은 조리용 냄비에 쌀, 달걀, 당근, 양파를 넣어 만듭니다. 냄비는 호퍼로 재료와 그릇을 넣고 완성품을 빼낼 수 있어 자동으로 조리할 수 있고, 닭과 작물 농장을 함께 돌리면 재료 걱정이 없습니다."],
      ["give:farmersdelight:fried_rice*64"], [f"item:{GOLD}*2", "item:apotheosis:sigil_of_socketing", "item:apotheosis:gem_dust*16"], [], repeat=WEEK),
    Q("bulk_corn", 10, 1.5, "곡창 납품", "옥수수 1024개, 이레마다",
      ["Corn Delight의 &e옥수수&r 1024개를 납품하면 금 코인 2개, 보물 상자, 극복의 증표 2개를 드립니다. 이레에 한 번 받을 수 있습니다.",
       "옥수수 알갱이를 심어 거둔 옥수수만 인정되며, Farm & Charm의 옥수수는 다른 아이템이니 JEI에서 이름을 확인하세요. 이 정도 양은 Create 수확기를 단 기계 수레나 기차로 넓은 밭을 도는 편이 빠릅니다."],
      ["give:corn_delight:corn*1024"], [f"item:{GOLD}*2", "table:crate_3", "item:paraglider:spirit_orb*2"], [], repeat=WEEK),

    # --- weekly late hunts (x=12) ---
    Q("dragon_hunt", 12, -1.5, "용 토벌", "파이어 드래곤 1마리, 이레마다",
      ["&c파이어 드래곤&r 1마리를 처치하면 금 코인 5개, 소켓의 인장, 전설 상자를 드립니다. 이레에 한 번 받을 수 있습니다.",
       "용의 둥지는 세계 곳곳에 있으니 가까운 둥지를 다 비웠다면 더 멀리 나가세요. 화염 저항 물약과 활이나 쇠뇌를 챙기고, 숨결을 모으는 동작이 보이면 옆으로 빠지세요.",
       "처치는 마지막 일격을 넣은 사람에게 인정되고, 파티를 맺었다면 파티 전체에 함께 쌓입니다."],
      ["kill:iceandfire:fire_dragon*1"], [f"item:{GOLD}*5", "item:apotheosis:sigil_of_socketing", "table:crate_4"], [], repeat=WEEK),
    Q("frostmaw_hunt", 12, 0, "설원의 거수", "프로스트모 1마리, 이레마다",
      ["&c프로스트모&r 1마리를 처치하면 금 코인 3개와 전설 상자를 드립니다. 이레에 한 번 받을 수 있습니다.",
       "프로스트모는 눈 덮인 숲과 타이가 같은 추운 지역에서 잠든 채 발견됩니다. 얼음 숨결과 내려찍기는 범위가 넓으니 정면에 서지 말고 옆으로 돌며 싸우세요.",
       "다이아몬드 이상 장비와 2~3명 파티를 권하며, 처치는 마지막 일격을 넣은 사람(파티를 맺었다면 그 파티)에게 인정됩니다."],
      ["kill:mowziesmobs:frostmaw*1"], [f"item:{GOLD}*3", "table:crate_4"], [], repeat=WEEK),
    Q("mutant_hunt", 12, 1.5, "돌연변이 퇴치", "돌연변이 좀비와 스켈레톤, 이레마다",
      ["밤에 드물게 나타나는 &c돌연변이 좀비&r와 돌연변이 스켈레톤을 1마리씩 처치하면 금 코인 2개, 보석 가루, 향상의 인장을 드립니다. 이레에 한 번 받을 수 있습니다.",
       "돌연변이 좀비는 쓰러져도 다시 일어나니 쓰러진 순간 부싯돌과 부시로 불을 붙여 마무리하세요. 돌연변이 스켈레톤의 화살은 매우 아프니 엄폐물을 끼고 다가가세요."],
      ["kill:mutantmonsters:mutant_zombie*1", "kill:mutantmonsters:mutant_skeleton*1"],
      [f"item:{GOLD}*2", "item:apotheosis:gem_dust*16", "item:apotheosis:sigil_of_enhancement*1"], [], repeat=WEEK),

    # --- weekly joint bounty (x=14): one item from each kind of play ---
    Q("joint", 14, 0, "합동 의뢰", "와인, 기계, 콜로니 요리, 전리품, 이레마다",
      ["농사, 기계, 콜로니, 전투에서 나오는 물건을 한꺼번에 내는 의뢰입니다. &e레드 와인&r 4병, 정밀 기계장치 4개, 양배추 스프 8그릇, 위더 스켈레톤 해골 1개를 납품하세요. 이레에 한 번 받을 수 있습니다.",
       "레드 와인은 '시골 장인' 장의 에이징 배럴에서, 정밀 기계장치는 Create 순차 조립에서 나옵니다. 양배추 스프는 MineColonies의 양배추, 양파, 망셰빵으로 만드니 JEI에서 R로 재료와 구하는 곳을 확인하세요. 위더 스켈레톤 해골은 네더 요새의 위더 스켈레톤이 가끔 떨어뜨립니다.",
       "파티를 맺었다면 파티원 누구든 낸 물건이 같은 진행에 쌓입니다. 혼자라면 자기 분야가 아닌 물건은 친구의 가게에서 사서 채우세요."],
      ["give:vinery:red_wine*4", "give:create:precision_mechanism*4", "give:minecolonies:cabochis*8",
       "give:minecraft:wither_skeleton_skull*1"],
      ["xp:20", f"item:{GOLD}*2", "table:crate_4", "item:paraglider:spirit_orb*2"], [], repeat=WEEK, shape="hexagon", size=1.25),
])


def payoffs():
    """chapter payoff quests (shape gear) from the other writers' books, grouped by chapter group.
    returns {group: ([deps], [chapter names without number])}"""
    res = {}
    for f in sorted(glob.glob(os.path.join(HERE, "book_*.py"))):
        if f.endswith("book_f.py"):
            continue
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        for ch in m.CHAPTERS:
            gears = [q for q in ch["quests"] if q.get("shape") == "gear"]
            if gears:
                best = max(gears, key=lambda q: q["x"])
                deps, names = res.setdefault(ch["group"], ([], []))
                deps.append(f"{ch['file']}:{best['key']}")
                names.append(re.sub(r"^\d+\.\s*", "", ch["title"]))
    return res


GROUP_TITLE = {
    "start": "첫걸음 완료", "life": "살림 완료", "town": "마을 완료", "machine": "기계 완료",
    "adventure": "모험 완료", "worlds": "차원 완료", "power": "마법과 장비 완료",
}

HOUR = 72000  # ticks
chron = []
# play-time milestones: top row left to right (5..200 h), second row right to left (250..1000 h)
chron.append(Q("hours5", 0, -4.5, "플레이 5시간", "",
               ["이 서버에서 5시간을 보내면 완료됩니다. 플레이 시간은 접속해 있는 동안 자동으로 쌓입니다.",
                "늦게 들어온 사람도 처음 몇 시간 안에 기본 보급을 받도록 앞쪽 단계의 간격을 좁게 두었습니다. 이 줄의 시간 기록은 1000시간까지 이어집니다."],
               [f"stat:minecraft:play_time*{5 * HOUR}"], ["xpp:200", "table:crate_2"], [], optional=True))
chron.append(Q("hours10", 2, -4.5, "플레이 10시간", "",
               ["이 서버에서 10시간을 보내면 완료됩니다. 보상의 스킬 포인트는 생활 기술 나무에 바로 쓸 수 있습니다."],
               [f"stat:minecraft:play_time*{10 * HOUR}"], ["xp:5", "skill:life*1", "table:crate_2"], ["hours5"], optional=True))
chron.append(Q("hours20", 4, -4.5, "플레이 20시간", "",
               ["이 서버에서 20시간을 보내면 완료됩니다."],
               ["stat:minecraft:play_time*1440000"], ["xp:5", f"item:{IRON}*5"], ["hours10"], optional=True))
chron.append(Q("hours50", 6, -4.5, "플레이 50시간", "",
               ["이 서버에서 50시간을 보내면 완료됩니다. 보석 가루는 '장비와 성장' 장의 보석 세공에 씁니다."],
               [f"stat:minecraft:play_time*{50 * HOUR}"], ["xp:10", "skill:combat*1", "item:apotheosis:gem_dust*16", "table:crate_3"],
               ["hours20"], optional=True))
chron.append(Q("hours100", 8, -4.5, "플레이 100시간", "",
               ["이 서버에서 100시간을 보내면 완료됩니다. 이쯤이면 집과 밭, 첫 기계가 자리를 잡았을 시간이니 현상금 게시판의 의뢰도 함께 챙겨 보세요."],
               ["stat:minecraft:play_time*7200000"], ["xp:15", f"item:{GOLD}*3", "table:crate_3"], ["hours50"], optional=True))
chron.append(Q("hours150", 10, -4.5, "플레이 150시간", "",
               ["이 서버에서 150시간을 보내면 완료됩니다. 소켓의 인장은 접사 장비에 보석 칸을 하나 더 뚫을 때 씁니다."],
               [f"stat:minecraft:play_time*{150 * HOUR}"], ["xp:15", "skill:mining*1", "item:apotheosis:sigil_of_socketing*1", "table:crate_3"],
               ["hours100"], optional=True))
chron.append(Q("hours200", 12, -4.5, "플레이 200시간", "",
               ["이 서버에서 200시간을 보내면 완료됩니다. 아래 줄은 오른쪽에서 왼쪽으로 1000시간까지 이어집니다."],
               [f"stat:minecraft:play_time*{200 * HOUR}"], ["xp:20", "skill:exploration*2", "table:crate_3"], ["hours150"], optional=True))
chron.append(Q("hours250", 12, -3, "플레이 250시간", "",
               ["이 서버에서 250시간을 보내면 완료됩니다. 향상의 인장은 증강 작업대에서 접사 하나의 수치를 다시 굴릴 때 씁니다."],
               [f"stat:minecraft:play_time*{250 * HOUR}"], ["xp:20", "skill:life*2", "item:apotheosis:sigil_of_enhancement*1"],
               ["hours200"], optional=True))
chron.append(Q("hours300", 10, -3, "플레이 300시간", "",
               ["이 서버에서 300시간을 보내면 완료됩니다. 대부분의 장을 한 번씩 거쳐 갔을 시간이니, 아래쪽의 장기 기록도 하나씩 채워 보세요."],
               ["stat:minecraft:play_time*21600000"], ["xp:30", f"item:{EMER}*1", "table:crate_4"], ["hours250"], optional=True))
chron.append(Q("hours400", 8, -3, "플레이 400시간", "",
               ["이 서버에서 400시간을 보내면 완료됩니다."],
               [f"stat:minecraft:play_time*{400 * HOUR}"], ["xp:30", "skill:combat*2", "table:crate_4"], ["hours300"], optional=True))
chron.append(Q("hours500", 6, -3, "플레이 500시간", "",
               ["이 서버에서 500시간을 보내면 완료됩니다. 주간 의뢰와 아래쪽의 장기 기록을 채우다 보면 자연스럽게 도달합니다."],
               ["stat:minecraft:play_time*36000000"], ["xp:30", f"item:{EMER}*2", "table:crate_4"], ["hours400"], optional=True))
chron.append(Q("hours600", 4, -3, "플레이 600시간", "",
               ["이 서버에서 600시간을 보내면 완료됩니다."],
               [f"stat:minecraft:play_time*{600 * HOUR}"], ["xp:30", "skill:mining*2", "item:apotheosis:sigil_of_enhancement*2", "table:crate_4"],
               ["hours500"], optional=True))
chron.append(Q("hours800", 2, -3, "플레이 800시간", "",
               ["이 서버에서 800시간을 보내면 완료됩니다. 다음 단계가 마지막 시간 기록입니다."],
               [f"stat:minecraft:play_time*{800 * HOUR}"], ["xp:40", "skill:exploration*2", "skill:life*2", "table:crate_4"],
               ["hours600"], optional=True))
chron.append(Q("hours1000", 0, -3, "플레이 1000시간", "",
               ["이 서버에서 1000시간을 보내면 완료됩니다. 이 서버에서 가장 오래 걸리는 기록입니다.",
                "보상으로 원하는 최상급 장비 하나를 고를 수 있습니다."],
               ["stat:minecraft:play_time*72000000"], ["xp:50", f"item:{DIAM}*1", "choice:gear_choice"], ["hours800"],
               optional=True, shape="hexagon", size=1.25))

groups = payoffs()
order = ["start", "life", "town", "machine", "adventure", "worlds", "power"]
done_keys = []
for i, g in enumerate(order):
    if g not in groups:
        continue
    deps, names = groups[g]
    key = "done_" + g
    done_keys.append(key)
    chron.append(Q(key, 2 * (i % 4), (i // 4) * 1.5, GROUP_TITLE[g], "",
                   [f"{', '.join(names)} 장을 모두 마쳤습니다.",
                    "이 퀘스트는 해당 장들의 마지막 퀘스트를 모두 마치면 자동으로 완료되며, 따로 할 일은 없습니다."],
                   ["stat:minecraft:play_time*1"],
                   ["xp:20", f"item:{GOLD}*3", "table:crate_3"], deps, shape="hexagon", size=1.25))

chron.append(Q("finale", 9, 0.75, "모든 장 완주", "",
               ["모든 장의 마지막 퀘스트를 마쳤습니다.",
                "보상으로 받는 다이아몬드 코인은 이 서버에서 가장 큰 단위의 돈입니다. 아래 줄의 장기 기록과 현상금 게시판의 주간 의뢰는 그 뒤에도 계속 이어집니다."],
               ["stat:minecraft:play_time*1"], [f"item:{DIAM}*1", "choice:gear_choice", "xp:50"], done_keys,
               shape="gear", size=2.0))

# --- long-term records, one column per record, tiers top to bottom (y=3.5, 5, 6.5, 8), all optional ---
chron.append(Q("fish100", 0, 3.5, "물고기 100마리", "낚시 기록",
               ["물고기를 100마리 낚으면 완료됩니다. 낚싯대로 낚은 물고기가 모두 셉니다. 이 줄의 낚시 기록은 3000마리까지 이어집니다."],
               ["stat:minecraft:fish_caught*100"], ["xp:5", "table:fish_box"], [], optional=True))
chron.append(Q("fish300", 0, 5, "물고기 300마리", "낚시 기록",
               ["물고기를 300마리 낚으면 완료됩니다. 계절과 달의 모양에 따라 걸리는 물고기가 달라지니 '도감' 장과 함께 채우면 좋습니다."],
               ["stat:minecraft:fish_caught*300"], ["xp:10", "skill:life*1", "table:fish_box"], ["fish100"], optional=True))
chron.append(Q("fish3000", 0, 8, "물고기 3000마리", "낚시 기록",
               ["물고기를 3000마리 낚으면 완료됩니다. 낚시 기록의 마지막 단계입니다.",
                "이만큼 낚으려면 낚시를 꾸준히 해야 하니, 미끼와 낚싯줄 강화를 챙기세요."],
               ["stat:minecraft:fish_caught*3000"], ["xp:40", "skill:life*2", "table:crate_4", "item:handcrafted:tropical_fish_trophy*1"],
               ["fish1000"], optional=True))
chron.append(Q("fly10", 2, 3.5, "하늘길 10km", "겉날개 비행 기록",
               ["겉날개로 모두 10km(10,000블록)를 날면 완료됩니다. 비행선이나 복엽기는 세지 않고 겉날개 활공만 셉니다."],
               ["stat:minecraft:aviate_one_cm*1000000"], ["xp:8", "skill:exploration*1"], [], optional=True))
chron.append(Q("fly500", 2, 6.5, "하늘길 500km", "겉날개 비행 기록",
               ["겉날개로 모두 500km를 날면 완료됩니다. 겉날개 비행 기록의 마지막 단계입니다."],
               ["stat:minecraft:aviate_one_cm*50000000"], ["xp:40", "skill:exploration*2", "table:crate_4", "item:handcrafted:phantom_trophy*1"],
               ["fly100"], optional=True))
chron.append(Q("boat10", 4, 3.5, "뱃길 10km", "보트 항해 기록",
               ["보트를 타고 모두 10km(10,000블록)를 이동하면 완료됩니다. 얼음길 위를 달리는 보트도 셉니다."],
               ["stat:minecraft:boat_one_cm*1000000"], ["xp:8", "skill:exploration*1", "table:crate_2"], [], optional=True))
chron.append(Q("bred100", 6, 3.5, "번식 100번", "동물 번식 기록",
               ["동물을 100번 번식시키면 완료됩니다. 소, 양, 닭뿐 아니라 모드 동물의 번식도 셉니다."],
               ["stat:minecraft:animals_bred*100"], ["xp:8", "skill:life*1", "choice:farm_choice"], [], optional=True))
chron.append(Q("bred2000", 6, 6.5, "번식 2000번", "동물 번식 기록",
               ["동물을 2000번 번식시키면 완료됩니다. 번식 기록의 마지막 단계입니다.",
                "먹이를 자동으로 주는 장치를 여러 우리에 두면 꾸준히 쌓입니다."],
               ["stat:minecraft:animals_bred*2000"], ["xp:40", "skill:life*2", "table:crate_4", "item:handcrafted:goat_trophy*1"],
               ["bred500"], optional=True))
chron.append(Q("kills1000", 8, 3.5, "몹 1000마리", "처치 기록",
               ["적대적이든 아니든 몹을 모두 1000마리 처치하면 완료됩니다."],
               ["stat:minecraft:mob_kills*1000"], ["xp:10", "skill:combat*1", "item:apotheosis:gem_dust*16"], [], optional=True))
chron.append(Q("kills20000", 8, 6.5, "몹 20000마리", "처치 기록",
               ["몹을 모두 20000마리 처치하면 완료됩니다. 처치 기록의 마지막 단계입니다.",
                "관문 도전과 현상금 게시판의 사냥 의뢰를 꾸준히 하면 채울 수 있습니다."],
               ["stat:minecraft:mob_kills*20000"], ["xp:50", "skill:combat*2", "table:crate_4", "item:handcrafted:wither_skeleton_trophy*1"],
               ["kills5000"], optional=True))
chron.append(Q("loot50", 10, 3.5, "구조물 상자 50개", "보물 상자 기록",
               ["구조물의 보물 상자와 통을 50개 열어 보면 완료됩니다. 이 서버의 구조물 상자는 사람마다 따로 채워집니다."],
               ["stat:lootr:looted_stat*50"], ["xp:8", "skill:exploration*1", "table:crate_2"], [], optional=True))
chron.append(Q("loot1000", 10, 6.5, "구조물 상자 1000개", "보물 상자 기록",
               ["구조물의 보물 상자와 통을 1000개 열어 보면 완료됩니다. 보물 상자 기록의 마지막 단계입니다.",
                "가까운 구조물을 다 돌았다면 철도나 비행기로 사전 생성 범위 끝까지 나가 보세요."],
               ["stat:lootr:looted_stat*1000"], ["xp:40", "skill:exploration*2", "table:crate_4", "item:handcrafted:pillager_trophy*1"],
               ["loot250"], optional=True))
chron.append(Q("fish1000", 0, 6.5, "물고기 1000마리", "낚시 기록",
               ["물고기를 1000마리 낚으면 완료됩니다. 낚싯대로 낚은 물고기가 모두 셉니다.",
                "바다, 강, 동굴, 네더의 용암까지 낚시터를 바꿔 가면 낚시 일지도 함께 채워집니다."],
               ["stat:minecraft:fish_caught*1000"], ["xp:25", f"item:{EMER}*1", "table:fish_box"], ["fish300"], optional=True))
chron.append(Q("fly100", 2, 5, "하늘길 100km", "겉날개 비행 기록",
               ["겉날개로 모두 100km(100,000블록)를 날면 완료됩니다. 비행선이나 복엽기는 세지 않고 겉날개 활공만 셉니다.",
                "&c벽에 부딪히면 크게 다치니&r 장거리 비행 전에는 내구도와 폭죽을 넉넉히 확인하세요."],
               ["stat:minecraft:aviate_one_cm*10000000"], ["xp:25", f"item:{EMER}*1", "skill:exploration*2"], ["fly10"], optional=True))
chron.append(Q("boat100", 4, 5, "뱃길 100km", "보트 항해 기록",
               ["보트를 타고 모두 100km(100,000블록)를 이동하면 완료됩니다. 얼음길 위를 달리는 보트도 셉니다.",
                "먼 바다의 섬과 해안 구조물을 찾으러 다니다 보면 조금씩 쌓입니다."],
               ["stat:minecraft:boat_one_cm*10000000"], ["xp:25", f"item:{EMER}*1", "skill:exploration*2"], ["boat10"], optional=True))
chron.append(Q("bred500", 6, 5, "목장주", "동물 500마리 번식",
               ["동물을 500번 번식시키면 완료됩니다. 소, 양, 닭뿐 아니라 모드 동물의 번식도 셉니다.",
                "먹이를 자동으로 주는 장치를 만들어 두면 꾸준히 쌓이니, 우리마다 마리 수가 너무 늘지 않게 관리하세요."],
               ["stat:minecraft:animals_bred*500"], ["xp:25", f"item:{EMER}*1", "skill:life*2"], ["bred100"], optional=True))
chron.append(Q("kills5000", 8, 5, "베테랑 사냥꾼", "몹 5000마리 처치",
               ["적대적이든 아니든 몹을 모두 5000마리 처치하면 완료됩니다.",
                "현상금 게시판의 사냥 의뢰를 꾸준히 하다 보면 함께 채워지는 기록입니다."],
               ["stat:minecraft:mob_kills*5000"], ["xp:30", f"item:{EMER}*2", "skill:combat*2"], ["kills1000"], optional=True))
chron.append(Q("loot250", 10, 5, "보물 사냥꾼", "구조물 상자 250개",
               ["구조물의 보물 상자와 통을 250개 열어 보면 완료됩니다. 이 서버의 구조물 상자는 사람마다 따로 채워지니 친구가 먼저 연 상자도 열어 보세요.",
                "탐험가의 나침반으로 구조물을 찾아다니면 꾸준히 쌓입니다."],
               ["stat:lootr:looted_stat*250"], ["xp:25", f"item:{EMER}*1", "table:crate_4"], ["loot50"], optional=True))
chron.append(Q("trophies", 12, 3.5, "트로피 진열장", "황혼의 숲 보스 트로피 8종",
               ["황혼의 숲 보스 여덟 마리의 &e트로피&r를 모두 가지고 있으면 완료됩니다. 나가, 리치, 미노시룸, 히드라, 팬텀 기사, 유어 가스트, 우두머리 예티, 눈의 여왕입니다.",
                "트로피는 보스 전리품과 함께 나오니 파티원끼리 돌려 보며 확인해도 됩니다. 트로피 받침대에 올려 두면 진열장이 됩니다."],
               ["item:twilightforest:naga_trophy", "item:twilightforest:lich_trophy", "item:twilightforest:minoshroom_trophy",
                "item:twilightforest:hydra_trophy", "item:twilightforest:knight_phantom_trophy", "item:twilightforest:ur_ghast_trophy",
                "item:twilightforest:alpha_yeti_trophy", "item:twilightforest:snow_queen_trophy"],
               ["xp:40", f"item:{DIAM}*1", "table:crate_4"], [], optional=True, shape="hexagon", size=1.25))

chronicle = chapter("chronicle", "20. 서버 연대기", "year", "minecraft:clock",
                    ["플레이 시간과 장기 기록, 장별 완료 퀘스트 모음입니다. 각 장의 마지막 퀘스트를 마치면 해당 퀘스트가 완료됩니다."], chron)

CHAPTERS = [bounty, chronicle]
