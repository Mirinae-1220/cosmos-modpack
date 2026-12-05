# -*- coding: utf-8 -*-
"""Year group: codex (long-term collection sets). Spine = Tide/Fish of Thieves fish codex, side rows = creatures and collectibles."""
from dsl import Q, chapter

IRON = "lightmanscurrency:coin_iron"
GOLD = "lightmanscurrency:coin_gold"
EMER = "lightmanscurrency:coin_emerald"
DIAM = "lightmanscurrency:coin_diamond"


def items(*ids):
    return [f"item:{i}" for i in ids]


def obs(t, *ids):
    return [f"obs:entity:{i}@{t}" for i in ids]


codex = chapter("codex", "21. 도감", "year", "minecraft:item_frame",
                ["몇 달에 걸쳐 채우는 수집 목표입니다. 가운데 줄의 물고기 도감이 본편이고, 그 바로 위아래의 물고기 곁가지와 맨 위 생물 관찰, 맨 아래 수집품은 원할 때 하는 곁가지입니다."], [

    # ---------------- spine: fish codex ----------------
    Q("fresh1", 0, 0, "민물 도감", "도감의 첫 장",
      ["이 장의 아이템 과제는 그 아이템을 한 번이라도 가지고 있으면 그 칸이 완료로 남으니, 몇 달에 걸쳐 천천히 채우면 됩니다.",
       "첫 장은 계절을 타지 않는 민물고기 네 종입니다. Y 40보다 높은 강이나 호수에서 &e검정크래피&r, 하얀크래피, 옐로우퍼치, 구피를 낚으세요. 옐로우퍼치는 한밤중에는 물지 않습니다."],
      items("tide:black_crappie", "tide:white_crappie", "tide:yellow_perch", "tide:guppy"),
      ["xpp:200", f"item:{IRON}*3", "table:fish_box"],
      shape="hexagon", size=1.5, icon="tide:black_crappie"),

    Q("fresh2", 2, -1.5, "사계절 민물", "계절마다 바뀌는 강",
      ["Serene Seasons의 계절에 따라 강과 호수에서 잡히는 물고기가 바뀝니다. &e블루길&r은 봄부터 가을, 꼬치고기는 봄, 가을, 겨울, 무지개송어는 봄, 여름, 겨울에 잡힙니다.",
       "메기는 봄부터 가을 사이의 밤에만, 철갑상어는 가을과 겨울에만 드물게 뭅니다. 다 채우려면 한 해를 한 바퀴 돌아야 하니 낚시 일지에서 물고기마다 계절을 확인하세요."],
      items("tide:bluegill", "tide:pike", "tide:rainbow_trout", "tide:catfish", "tide:sturgeon"),
      ["xp:5", f"item:{GOLD}*1", "skill:life*1"], ["fresh1"], optional=True, icon="tide:sturgeon"),

    Q("sea", 2, 0, "바다 도감", "바닷물 낚시",
      ["바다 물고기는 Y 40보다 높은 바닷물에서 잡힙니다. 멸치, 고등어, 다랑어, 적색퉁돔은 어느 바다에서나 흔하고, &e청새치&r는 드물게 뭅니다.",
       "스누크는 넓은 바다가 아니라 해변과 돌투성이 해안 바이옴의 물에서만 나옵니다. 배를 타고 나가 탁 트인 물에 찌를 던지면 보물이 걸리기도 합니다."],
      items("tide:anchovy", "tide:mackerel", "tide:tuna", "tide:red_snapper", "tide:swordfish", "tide:snook"),
      ["xp:6", f"item:{GOLD}*2", "table:crate_2"], ["fresh1"], icon="tide:swordfish"),

    Q("thieves", 4, 1.5, "해적 물고기 열 종", "Fish of Thieves 전부",
      ["물가와 생물 장에서 세 종을 담았다면 이제 나머지 일곱 종입니다. &bFish of Thieves&r 물고기 열 종을 모두 물 양동이로 떠 담으면 발전 과제가 달성되며, 낚싯대로 낚은 물고기는 세지 않습니다.",
       "옛비늘이는 미지근한 바다와 바다 속 폐허, 무성한 동굴에, 난파아귀는 난파선 근처에, 전투길은 바다 신전과 약탈자 전초기지 근처에 모입니다. &e폭풍고기&r는 비와 함께 천둥이 치는 동안에만 바다에 나타나고, 악마고기는 Y 0 이하의 물에만 삽니다.",
       "남은 종은 발전 과제 화면(L 키)에서 확인하세요."],
      ["adv:fishofthieves:fish_collectors"],
      ["xp:10", f"item:{GOLD}*3", "skill:life*1"], ["sea"], optional=True, icon="fishofthieves:wrecker_bucket"),

    Q("cave", 4, 0, "동굴 도감", "Y 40 아래의 물",
      ["Y 40보다 낮은 물에서는 지상과 다른 물고기가 낚입니다. 동굴장어는 Y 40에서 -45 사이, 발광어는 Y 40에서 -50 사이, 철 테트라는 Y 50 아래, 청금석 샛비늘치는 Y 20 아래, &e그림자퉁돔&r은 Y 10 아래, 심연아귀는 Y -20 아래에서 잡힙니다.",
       "깊이 내려갈수록 몬스터가 많으니 물가를 밝히고 벽으로 막은 뒤 낚으세요. 보상인 용암안전 낚싯바늘이 다음 장의 준비물입니다."],
      items("tide:cave_eel", "tide:glowfish", "tide:iron_tetra", "tide:lapis_lanternfish", "tide:shadow_snapper",
            "tide:abyss_angler"),
      ["xp:12", f"item:{GOLD}*4", "item:tide:lavaproof_hook"], ["sea"], icon="tide:abyss_angler"),

    Q("lava", 6, 0, "용암 도감", "불 저항 물약은 필수",
      ["&e용암안전 낚싯바늘&r을 낚싯대 개조 테이블에서 달면 용암에 찌를 던질 수 있습니다. 용암고등어, 타버린 비단잉어, 잿농어, 흑요석 꼬치고기는 오버월드의 용암에서도 잡힙니다.",
       "진홍앨퉁이와 영혼비늘치는 네더의 용암에서만 드물게 뭅니다. &c불 저항 물약&r을 마시고, 발밑과 옆을 블록으로 막은 자리에서 낚으세요."],
      items("tide:magma_mackerel", "tide:ember_koi", "tide:ash_perch", "tide:obsidian_pike", "tide:crimson_fangjaw",
            "tide:soulscale"),
      ["xp:15", f"item:{GOLD}*6", "item:tide:void_hook"], ["cave"], icon="tide:magma_mackerel"),

    Q("void", 8, 0, "공허 도감", "엔드 섬의 가장자리",
      ["보상으로 받은 &e깊은 곳의 낚싯바늘&r을 달면 엔드 섬 가장자리에서 아래쪽 공허로 낚시할 수 있습니다. 하나 더 만들려면 우는 흑요석 4개와 드래곤의 숨결을 쓰세요.",
       "진주비늘치, 창백한 곤봉고기, 호박석어는 흔하고 후렴대구, 눈깔망댕이, 제비꽃잉어는 조금 드뭅니다. 섬 끝에 블록으로 난간을 두르고, 엔더맨과 눈을 마주치지 않게 조심하세요."],
      items("tide:enderfin", "tide:pale_clubfish", "tide:amber_rockfish", "tide:chorus_cod", "tide:endergazer",
            "tide:violet_carp"),
      ["xp:20", f"item:{EMER}*1", "item:tide:lunar_calendar"], ["lava"], icon="tide:endergazer"),

    Q("moon", 10, 0, "달의 물고기", "달의 위상마다 다른 손님",
      ["바다에는 정해진 달의 위상에만 나타나는 아주 드문 물고기가 여섯 종 있습니다. 보상으로 받은 &e월력&r을 설치하면 오늘의 위상을 볼 수 있습니다.",
       "화성앵무조개는 하현망과 상현망, 우라니아의 물고기는 하현달, 명왕의 살인달팽이는 그믐달과 초승달, 해왕의 비단잉어는 삭, 토성갑오징어는 상현달인 날에 뭅니다. 태양의 인장은 보름달인 날의 낮에만 나오며, 달은 8일마다 한 바퀴 돌아옵니다."],
      items("tide:marstilus", "tide:uranias_pisces", "tide:pluto_snail", "tide:neptune_koi", "tide:saturn_cuttlefish",
            "tide:sun_emblem"),
      ["xp:25", f"item:{EMER}*2", "skill:life*2"], ["void"], icon="tide:neptune_koi"),

    Q("payoff", 12, 0, "도감 완성", "전설의 물고기 여섯 종",
      ["물고기 도감의 마지막 장은 이 서버에서 낚을 수 있는 Tide의 전설 물고기 여섯 종입니다.",
       "&e실러캔스&r는 비나 폭풍우가 오는 밤의 깊은 바다, 별똥별가사리는 보름달이 뜬 밤의 깊은 바다에서 뭅니다. 데빌스 홀 펍피쉬는 Y 20에서 30 사이의 지하 물에서 나옵니다.",
       "미다스고기는 Y 41 아래의 물에서 낚시 행운이 5 이상일 때만 나오니, 행운을 2 올려 주는 행운 미끼를 바다의 행운 III 낚싯대와 함께 쓰세요.",
       "용어와 공허의 갑시자(Voidseeker)는 엔드의 공허에서 낚이는데, 용어는 한 번 던질 때 나올 확률이 아주 낮으니 여기서도 행운 미끼를 쓰는 편이 좋습니다."],
      items("tide:coelacanth", "tide:shooting_starfish", "tide:devils_hole_pupfish", "tide:midas_fish",
            "tide:dragon_fish", "tide:voidseeker"),
      ["xp:50", f"item:{DIAM}*1", "choice:gear_choice", "table:crate_4"], ["moon"],
      shape="gear", size=2.0, icon="tide:coelacanth"),

    # ---------------- upper row: creatures ----------------
    Q("critters", 0, -3, "작은 이웃들", "Critters and Companions",
      ["&bCritters and Companions&r의 동물 다섯 종을 찾아 각각 2초 동안 바라보세요. 렛서판다는 정글, 뱁새는 눈 덮인 지역, 페럿은 숲과 평원, 나뭇잎벌레는 정글과 숲, 토끼갯민숭달팽이는 바다 속에 삽니다.",
       "나뭇잎벌레와 토끼갯민숭달팽이는 몸집이 작아 가까이에서 찾아야 합니다."],
      obs(40, "crittersandcompanions:red_panda", "crittersandcompanions:shima_enaga", "crittersandcompanions:ferret",
          "crittersandcompanions:leaf_insect", "crittersandcompanions:sea_bunny"),
      ["xpp:250", f"item:{IRON}*4"], ["fresh1"], optional=True, icon="crittersandcompanions:red_panda_spawn_egg"),

    Q("foes", 2, -3, "친구와 적", "Friends & Foes",
      ["&bFriends & Foes&r가 추가한 몹 다섯 종을 관찰하세요. 꽃소는 꽃 숲, 벚나무 숲, 초원, 해바라기 평원에, 글레어는 무성한 동굴에, 펭귄은 돌투성이 해안과 눈 덮인 해변에 삽니다.",
       "마울러는 사막, 악지, 사바나에 살고, 라스칼은 폐광 안에서 숨바꼭질을 거는 몹입니다. 폐광은 &c동굴 거미&r가 많으니 횃불을 넉넉히 챙기세요."],
      obs(40, "friendsandfoes:moobloom", "friendsandfoes:glare", "friendsandfoes:penguin", "friendsandfoes:mauler",
          "friendsandfoes:rascal"),
      ["xp:5", f"item:{GOLD}*1", "skill:exploration*1"], ["critters"], optional=True,
      icon="friendsandfoes:moobloom_spawn_egg"),

    Q("myth", 4, -3, "신화 속 생물", "용 말고도 많습니다",
      ["&bIce and Fire&r에는 용 말고도 신화 속 생물이 여럿 삽니다. 히포그리프는 높은 산과 언덕, 고원에, 코카트리스는 사바나에, 엠피데어는 정글에, 트롤은 숲과 산, 눈 덮인 지역의 어두운 곳에 나타납니다.",
       "&e씨 서펀트&r는 시간이 지나도 새로 태어나지 않고 바다 지형이 생성될 때만 함께 생기므로, 가까운 바다에서 보이지 않으면 더 먼 바다로 나가야 합니다. 트롤과 씨 서펀트는 힘이 세니 거리를 두고 관찰하세요."],
      obs(60, "iceandfire:hippogryph", "iceandfire:cockatrice", "iceandfire:amphithere", "iceandfire:troll",
          "iceandfire:sea_serpent"),
      ["xp:10", f"item:{GOLD}*4", "skill:exploration*1"], ["foes"], optional=True,
      icon="iceandfire:hippogryph_skull"),

    Q("skulls", 6, -3, "엠피데어 두개골", "약 2.5% 확률",
      ["엠피데어는 정글 하늘을 무리 지어 나는 날개 달린 뱀으로, 플레이어가 처치했을 때 약 2.5% 확률로 두개골을 떨어뜨립니다. 정글에서는 자주 다시 나타나니 꾸준히 사냥하면 언젠가 얻을 수 있습니다.",
       "&e약탈&r 마법이 붙은 무기로 잡으면 확률이 조금 오릅니다. 두개골은 설치해서 장식할 수 있습니다."],
      items("iceandfire:amphithere_skull"),
      ["xp:15", f"item:{GOLD}*5", "table:crate_3"], ["myth"], optional=True, icon="iceandfire:amphithere_skull"),

    # ---------------- lower row: collectibles ----------------
    Q("fossils", 0, 3, "화석 도감", "일곱 생물, 열네 조각",
      ["&bBetter Archeology&r 화석은 주민, 오실롯, 양, 닭, 크리퍼, 늑대, 가디언 일곱 생물마다 두개골과 몸통이 따로 있어 모두 14조각입니다. 화석 유적의 &e화석이 묻힌 흙&r을 솔질해 하나씩 얻습니다.",
       "유적마다 묻힌 생물이 정해져 있어 여러 지역을 돌아야 하고, 바다 밑에도 유적이 있습니다. 14조각을 모두 한 번씩 손에 넣으면 발전 과제가 달성됩니다."],
      ["adv:betterarcheology:all_fossils_found"],
      ["xp:10", f"item:{GOLD}*3", "item:betterarcheology:diamond_brush"], ["fresh1"], optional=True,
      icon="betterarcheology:creeper_fossil_head"),

    Q("sherds", 2, 3, "도자기 파편", "바다 속 폐허와 Forgotten Ruins",
      ["모드가 추가한 도자기 파편 여섯 종을 모으세요. &eFish of Thieves&r의 큰입, 크라켄, 메갈로돈, 폭풍고기 도자기 파편은 바다 속 폐허의 수상한 모래와 수상한 자갈을 솔질하면 나옵니다.",
       "Galosphere의 Thirst와 Wave 파편은 강, 산, 타이가 같은 지역에 생기는 Forgotten Ruins 유적의 수상한 블록에서 나옵니다. 모은 파편은 장식된 항아리를 만들 때 넣어 무늬를 새길 수 있습니다."],
      items("fishofthieves:great_mouth_pottery_sherd", "fishofthieves:kraken_pottery_sherd",
            "fishofthieves:megalodon_pottery_sherd", "fishofthieves:stormfish_pottery_sherd",
            "galosphere:thirst_pottery_sherd", "galosphere:wave_pottery_sherd"),
      ["xp:12", f"item:{GOLD}*4", "table:crate_3"], ["fossils"], optional=True,
      icon="fishofthieves:kraken_pottery_sherd"),

    Q("discs1", 4, 3, "모험가의 음반", "오버월드 구조물의 음반 세 장",
      ["모드 음반은 저마다 정해진 곳에서만 나옵니다. Cleo의 Around the Corner는 폐광 상자, 왕의 자장가(King's Lullaby)는 Iron's Spells 카타콤의 항아리, Bertsz의 Horizon은 얼음 미로의 해적선과 해적 은신처 상자에서 나옵니다.",
       "아이템 이름은 모두 &e음반&r이라 JEI에서는 곡 이름 툴팁으로 구분합니다. 세 곳 모두 한 번에 나올 확률이 낮으니 여러 번 찾아가야 합니다."],
      items("friendsandfoes:music_disc_around_the_corner", "irons_spellbooks:music_disc_dead_king_lullaby",
            "aquamirae:music_disc_horizon"),
      ["xp:10", f"item:{GOLD}*3", "item:etched:blank_music_disc*2"], ["sherds"], optional=True,
      icon="aquamirae:music_disc_horizon"),

    Q("discs2", 6, 3, "차원의 음반", "네 차원에서 한 장씩",
      ["다른 차원의 구조물에도 음반이 숨어 있습니다. 황혼의 숲은 작은 빈 언덕의 상자(Findings), 지하정원은 Forgotten Vestige 유적의 Mysterious Pot을 깨면 나오는 잔존(Relict), 엔드는 바깥 섬 BetterEnd 구조물의 상자(Endseeker)에서 나옵니다.",
       "에테르의 Aether Tune은 청동 던전 상자에서도 나오지만, 아무 음반이나 에테르 제단에 넣어 마법을 부여하면 더 쉽게 만들 수 있습니다. 지하정원의 Mysterious Pot은 블록이 아니라 개체라서 때려서 깨야 내용물이 나옵니다."],
      items("twilightforest:music_disc_findings", "aether:music_disc_aether_tune", "undergarden:music_disc_relict",
            "betterend:music_disc_endseeker"),
      ["xp:20", f"item:{EMER}*1", "table:crate_3"], ["discs1"], optional=True,
      icon="twilightforest:music_disc_findings"),
])

CHAPTERS = [codex]
