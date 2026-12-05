# -*- coding: utf-8 -*-
"""Quest book v2 - part I: 시골 장인 (Let's Do: Farm & Charm, Bakery, Meadow, Vinery, Candlelight, HerbalBrews, Beachparty)"""
from dsl import Q, chapter

C_IRON = "lightmanscurrency:coin_iron"
C_GOLD = "lightmanscurrency:coin_gold"
C_EMERALD = "lightmanscurrency:coin_emerald"

COUNTRY = chapter(
    "country", "7. 시골 장인", "life", "vinery:fermentation_barrel",
    ["Let's Do 모드의 빵, 치즈, 와인, 차, 해변 음료를 만드는 장입니다.",
     "각 공방에서 만든 재료를 모아 마지막에 코스 요리 한 상을 차립니다."],
    [
        # ------------------------------------------------------------------
        # spine: kitchen base -> bread -> cheese -> wine -> wine dish -> dinner
        # ------------------------------------------------------------------
        Q("c_kitchen", 0, 0, "시골 부엌", "Farm & Charm의 Stove와 Mincer",
          ["&bLet's Do&r 모드들의 빵과 요리는 대부분 Farm & Charm의 &eStove&r에서 굽습니다. Stove는 벽돌, 철 주괴, 모닥불로 만들며, 창을 열어 연료를 넣어야 불이 붙습니다.",
           "Mincer(철 주괴, 철 조각, 판자)에 밀을 넣고 우클릭으로 손잡이를 돌리면 Flour가 나옵니다. 보상으로 받는 Flour는 다음 퀘스트의 반죽에 씁니다."],
          ["item:farm_and_charm:stove", "item:farm_and_charm:mincer"],
          ["xpp:150", "item:farm_and_charm:flour*8"],
          deps=["farm:f_pot"], shape="hexagon", size=1.5),
        Q("c_dough", 2, 0, "반죽과 효모", "빵은 효모부터",
          ["Yeast는 Farmer's Delight의 조리용 냄비가 아니라 Farm & Charm의 &eCooking Pot&r(철 주괴와 나무 삽)에서만 만들어집니다. 이 냄비를 Stove나 모닥불 위에 놓고 설탕, 물병, 밀을 넣어 끓인 뒤 그릇에 담습니다.",
           "Crafting Bowl에 Flour, Yeast, 물병을 넣고 우클릭으로 저으면 Dough가 됩니다. Dough는 빵, 파스타, 파이 반죽의 공통 재료입니다."],
          ["item:farm_and_charm:yeast", "item:farm_and_charm:dough"],
          ["xpp:200", f"item:{C_IRON}*2"], deps=["c_kitchen"]),
        Q("c_bread", 4, 0, "갓 구운 빵", "Bakery의 Stove 요리",
          ["&bBakery&r의 빵은 Stove 창에 재료를 넣어 굽습니다. Croissant는 Sweet Dough, Yeast, 설탕으로, Toast는 Dough, 설탕, 우유로 만듭니다.",
           "Sweet Dough는 Crafting Bowl에 Flour, 설탕, 달걀, 물병을 넣어 젓습니다. 빵 종류가 많아 음식 다양성 점수를 올리기에도 좋습니다."],
          ["item:bakery:croissant", "item:bakery:toast"],
          ["xp:3", "table:food_box"], deps=["c_dough"]),
        Q("c_cheese", 6, 0, "양 치즈", "Meadow의 두 번째 치즈",
          ["치즈 압착기와 레닛 만드는 법은 '밭과 부엌' 장의 '치즈 만들기'와 같고, 이번에는 우유만 바꿉니다. &e나무 양동이&r를 들고 양을 우클릭하면 양 우유가 담긴 나무 양동이를 얻고, 이것을 레닛과 함께 압착기에 넣으면 약 2분 뒤 양 치즈 덩어리가 됩니다.",
           "알파인 소금이 모자라면 석회암이나 방해석을 Meadow의 냄비(Cookpot)에서 물과 함께 끓여도 얻을 수 있습니다. 이 냄비는 Stove 위에서만 데워집니다."],
          ["item:meadow:rennet", "item:meadow:sheep_cheese_wheel"],
          ["xp:5", "item:vinery:wine_bottle*8"], deps=["c_bread"]),
        Q("c_grapes", 8, 0, "포도 밟기", "Vinery의 포도 덩굴 화분",
          ["야생 붉은 포도와 하얀 포도는 숲, 평원, 강가, 산에서 자라고, 씨앗(포도를 작업대에 올려 얻음)은 원목 2개로 만든 포도 덩굴 줄기에 심어 키웁니다. 타이가, 사바나, 정글의 지역 포도는 다른 주스가 되므로 이 퀘스트와 레드 와인에는 &c일반 붉은 포도&r만 쓰입니다.",
           "포도 덩굴 화분에 같은 종류 포도 6개를 넣고 그 위에서 12번 점프해 밟은 뒤, 와인 병으로 우클릭하면 포도 주스가 담깁니다. 철 이상의 갑옷을 입으면 조금 더 빨리 밟힙니다."],
          ["item:vinery:grapevine_pot", "item:vinery:red_grapejuice"],
          ["xp:5", f"item:{C_GOLD}*1"], deps=["c_cheese"]),
        Q("c_wine", 10, 0, "에이징 배럴", "주스를 와인으로",
          ["에이징 배럴은 통 1개와 막대기 2개로 만듭니다. 우클릭해 창을 열고 붉은 포도 주스, 설탕, 빈 와인 병을 넣으면 약 5분 뒤 레드 와인이 되며, 지역 포도 주스로는 레드 와인이 나오지 않습니다.",
           "배럴 하나에는 한 종류의 주스만 담을 수 있습니다. 와인은 만든 뒤 숙성될수록 효과가 길어지고 단계도 오르며, 게임 속 24일이 와인의 1년입니다."],
          ["item:vinery:fermentation_barrel", "item:vinery:red_wine"],
          ["xp:8", f"item:{C_GOLD}*2", "skill:life*1"], deps=["c_grapes"]),
        Q("c_lasagne", 12, 0, "와인 소스 요리", "Candlelight의 Bolognese와 Lasagne",
          ["&bCandlelight&r의 요리에는 와인이 들어갑니다. Bolognese는 Roaster에 Tomato Soup, Minced Beef, Bacon, 양파, 당근, 레드 와인을 넣고 그릇을 받쳐 굽습니다.",
           "Lasagne는 Stove에서 Bolognese, Raw Pasta(Dough를 Mincer에 넣어 만듦), 치즈 조각(치즈 덩어리를 작업대에 올려 얻음)으로 굽습니다. 재료가 헷갈리면 JEI에서 R을 누르세요."],
          ["item:candlelight:bolognese", "item:candlelight:lasagne"],
          ["xp:12", f"item:{C_GOLD}*4", "table:crate_3"], deps=["c_wine"]),
        Q("c_dinner", 14, 0, "시골 만찬", "전채, 메인, 디저트를 한 상에",
          ["식탁에 &ePlate&r를 놓으면 상차림(Table Set)이 되고, 전채(Cheese Stick, 익힌 홍합 고기), 메인(Lasagne), 디저트(케이크 조각, 치즈케이크 조각)를 차례로 올릴 수 있습니다.",
           "과제의 디저트인 딸기 케이크 조각은 옆의 '딸기 케이크' 퀘스트에서 만듭니다.",
           "Napkin(종이와 금 조각), Wine Glass(유리판), 잔에 담긴 음료를 곁들이고 근처에 양초나 램프를 두면 상차림 단계가 올라갑니다. &c냅킨과 잔은 상에 올리면 소모되니&r 여분을 챙기세요.",
           "상차림에서 먹은 요리는 Well Served 효과를 주어 한동안 배고픔이 크게 줄지 않습니다. 재료를 갖추고 차려 놓은 상차림을 3초 동안 바라보면 완료됩니다."],
          ["item:candlelight:plate", "item:candlelight:napkin", "item:candlelight:wine_glass",
           "item:bakery:strawberry_cake_slice", "obs:block:candlelight:table_set@60"],
          ["xp:30", f"item:{C_EMERALD}*1", "table:crate_4", "skill:life*2"],
          deps=["c_lasagne"], shape="gear", size=2.0),

        # ------------------------------------------------------------------
        # Farm & Charm branch
        # ------------------------------------------------------------------
        Q("c_feed", 0, 1.5, "가축 사료", "먹이에 따라 달라지는 효과",
          ["Farm & Charm의 Cutting Board 위에 재료를 차례로 올리고 빈손으로 우클릭하면 사료가 조립됩니다. Chicken Feed는 밀, 당근, 밀 씨앗으로, Horse Fodder는 밀, 사과, 당근으로 만듭니다.",
           "Chicken Feed를 닭에게 먹이면 한동안 달걀과 깃털을 더 자주 떨어뜨리고, Horse Fodder를 먹은 말은 5분 동안 더 빠르고 높이 뜁니다."],
          ["item:farm_and_charm:chicken_feed", "item:farm_and_charm:horse_fodder"],
          ["xpp:200", "choice:farm_choice"], deps=["c_kitchen"], optional=True),
        Q("c_silo", 0, -1.5, "사일로", "뼛가루를 비료로",
          ["Wooden Silo는 판자 9개로 2개가 나옵니다. 뼛가루나 썩은 살점을 들고 사일로를 우클릭해 넣어 두면 시간이 지나 &eFertilizer&r로 마르고, 다 마르면 빈손 우클릭으로 해치를 열어 꺼냅니다.",
           "Fertilizer는 한 번에 주변 여러 작물에 비료 효과를 줍니다. 사일로 둘레를 구리 주괴로 감싸 만들면 Copper Silo가 됩니다."],
          ["item:farm_and_charm:silo_wood", "item:farm_and_charm:fertilizer"],
          ["xpp:200", "item:farm_and_charm:fertilizer*9"], deps=["c_kitchen"], optional=True),
        Q("c_soil", 0, -3, "비옥한 흙", "Fertilizer 9개로 만드는 흙",
          ["Fertilizer 9개로 Fertilized Soil을 만들고, Fertilizer 4개를 Cutting Board에서 조립해 Compost를 만듭니다. Compost를 넣은 흙에 Pitchfork(막대기 2개와 철 조각)를 쓰면 Compost를 소모해 주변 작물이 더 빨리 자랍니다.",
           "흙이 가득 차면 괭이로 갈아 Fertilized Farmland로 바꿀 수 있고, 이 농지는 이따금 작물 성장을 앞당깁니다. 계절에 맞지 않는 작물을 키울 때 도움이 됩니다."],
          ["item:farm_and_charm:fertilized_soil", "item:farm_and_charm:compost", "item:farm_and_charm:pitchfork"],
          ["xpp:250", f"item:{C_IRON}*3"], deps=["c_silo"], optional=True),
        Q("c_roaster", 2, -1.5, "아침 한 판", "Roaster와 Butter",
          ["Butter는 Crafting Bowl에 우유 양동이를 넣고 저어 만듭니다. Roaster(철 주괴와 철 조각)는 열원 위에서 여러 재료를 한 그릇에 굽는 기구입니다.",
           "Bacon with Eggs는 Roaster에 Bacon 2개, 달걀 2개, Butter를 넣고 그릇을 받쳐 만듭니다. Bacon은 Cutting Board에 칼을 올려 두고 익히지 않은 돼지고기를 썰어 얻으며, Roaster는 나중에 와인 소스 요리에도 씁니다."],
          ["item:farm_and_charm:roaster", "item:farm_and_charm:butter", "item:farm_and_charm:bacon_with_eggs"],
          ["xpp:250", f"item:{C_IRON}*3"], deps=["c_dough"], optional=True),

        # ------------------------------------------------------------------
        # Bakery branch
        # ------------------------------------------------------------------
        Q("c_jam", 4, -1.5, "잼 냄비", "오래 끓이면 탑니다",
          ["Jam Pot(철 주괴 4개, 나무 반 블록)을 모닥불 위에 놓고 딸기 2개와 설탕을 넣은 뒤 우클릭으로 저어 끓입니다. 다 되면 Jar(유리판과 나무 반 블록)에 담아 꺼내세요.",
           "&c너무 오래 두면 잼이 탑니다&r. 딸기는 Farm & Charm의 야생 딸기에서 얻고, 잼은 케이크와 잼 바른 빵의 재료가 됩니다."],
          ["item:bakery:small_cooking_pot", "item:bakery:strawberry_jam"],
          ["xpp:200", "item:bakery:jar*4"], deps=["c_bread"], optional=True),
        Q("c_cake", 4, -3, "딸기 케이크", "Caking Station에서 완성",
          ["Caking Station에 케이크용 반죽을 올리면 화면에 다음 할 일(반죽하기, Rolling Pin으로 밀기, 채우기)이 표시되고, 안내대로 손질한 뒤 Strawberry Jam을 바르면 Strawberry Cake가 됩니다. 어떤 반죽이 필요한지는 JEI에서 확인하세요.",
           "케이크를 바닥에 놓고 Bread Knife(철 주괴 2개와 판자)로 우클릭하면 조각이 나오며, 이 조각은 시골 만찬의 디저트가 됩니다."],
          ["item:bakery:strawberry_cake", "adv:bakery:main/cut_strawberry_cake"],
          ["xp:5", "table:food_box", f"item:{C_GOLD}*1"], deps=["c_jam"], optional=True),

        # ------------------------------------------------------------------
        # Meadow branch
        # ------------------------------------------------------------------
        Q("c_herd", 6, -1.5, "산과 강가의 소", "하이랜드 소와 물소",
          ["털이 긴 &e하이랜드 소&r는 언덕과 산에 무리 지어 삽니다. 가위로 털을 깎을 수 있고 나무 양동이로 우유도 짤 수 있습니다.",
           "물소는 사바나와 강가에 삽니다. 나무 양동이로 물소 우유를 짜서 치즈 압착기에 레닛과 함께 넣으면 물소 치즈 덩어리가 됩니다."],
          ["obs:entity:meadow:wooly_cow@40", "item:meadow:buffalo_cheese_wheel"],
          ["xp:6", f"item:{C_GOLD}*2"], deps=["c_cheese"], optional=True),
        Q("c_fondue", 6, 1.5, "퐁뒤", "녹인 치즈에 빵을 찍어",
          ["퐁뒤 냄비(철 주괴 5개, 막대기 2개)를 Stove 위에 놓고 치즈 덩어리나 치즈 조각을 넣어 녹입니다. 저으라는 안내가 뜨면 우클릭으로 젓고, 준비가 되면 빵을 들고 우클릭해 찍으세요.",
           "그렇게 만든 치즈 스틱은 시골 만찬의 전채가 됩니다."],
          ["item:meadow:fondue_pot", "item:meadow:cheese_stick"],
          ["xp:5", "table:food_box"], deps=["c_cheese"], optional=True),

        # ------------------------------------------------------------------
        # Vinery branch
        # ------------------------------------------------------------------
        Q("c_vintages", 10, -1.5, "지역 와인", "포도 품종마다 다른 와인",
          ["와인은 주스 종류와 추가 재료에 따라 효과가 다릅니다. &e아이스 와인&r은 하얀 타이가 포도 주스와 눈덩이로 만들며 방어력과 공격력을 올리는 대신 느려지고, 체리 와인은 붉은 포도 주스와 체리로 만들며 투명화 효과가 있습니다.",
           "체리는 평원과 목초지의 체리 나무에서 땁니다. 다른 와인의 재료는 에이징 배럴 위에서 U를 눌러 JEI로 확인하세요."],
          ["item:vinery:eiswein", "item:vinery:cherry_wine"],
          ["xp:10", f"item:{C_GOLD}*3"], deps=["c_wine"], optional=True),
        Q("c_cellar", 10, 1.5, "와인 저장고", "어두운 곳에서 더 빨리",
          ["와인은 어디에 두어도 숙성되지만, 와인 보관대나 와인 상자 같은 보관 블록에 넣고 하늘빛이 들지 않는 지하나 지붕 덮인 방에 두면 &a1.5배 빨리&r 숙성됩니다.",
           "숙성 6년(게임 속 144일)마다 효과 단계가 하나씩 오르고, 와인 설명에서 다음 단계까지 남은 날을 볼 수 있습니다. 와인 상자는 나무 반 블록 5개와 유리판으로 만듭니다. 레드 와인 4병을 모아 저장고를 채우세요."],
          ["item:vinery:wine_box", "item:vinery:red_wine*4"],
          ["xp:10", "table:crate_3", "skill:life*1"], deps=["c_wine"], optional=True),

        # ------------------------------------------------------------------
        # side drinks: beach and tea
        # ------------------------------------------------------------------
        Q("c_beach", 12, -1.5, "해변 조개", "모래 위의 조개껍데기",
          ["해변 모래 위의 조개껍데기를 주워 들고 우클릭으로 열면 대부분 날 홍합 고기가 나오고, 가끔 금 주괴나 에메랄드가 나옵니다.",
           "홍합 고기를 화로나 모닥불에 익히면 시골 만찬의 전채로 올릴 수 있습니다. 해변의 칵테일은 '미식 여행' 장의 '해변의 칵테일'을 참고하세요."],
          ["adv:beachparty:main/get_a_seashell", "item:beachparty:cooked_mussel_meat"],
          ["xp:5", f"item:{C_GOLD}*1"], deps=["c_lasagne"], optional=True),
        Q("c_tea", 12, 1.5, "홍차와 우롱차", "말리고 또 말리는 찻잎",
          ["이 퀘스트와 다음 퀘스트에는 &e녹차 잎이 약 100개&r 필요하니, '밭과 부엌' 장의 '차와 커피'를 참고해 차나무를 넉넉히 키우세요. 녹차 잎 9개로 만든 녹차 잎 블록을 놓아 두면 잠시 뒤 마르고, 부수면 말린 녹차 3개가 나옵니다.",
           "말린 녹차 9개로 만든 말린 녹차 잎 블록을 한 번 더 말리면 말린 홍차 2개가 나오고, 말린 녹차 4개와 말린 홍차 4개로 만든 혼합 차 잎 블록을 말리면 말린 우롱차 3개가 나옵니다."],
          ["item:herbalbrews:dried_black_tea", "item:herbalbrews:dried_oolong_tea"],
          ["xp:5", f"item:{C_GOLD}*1"], deps=["c_lasagne"], optional=True),
        Q("c_jug", 12, 3, "차 한 주전자", "효과를 한 번에",
          ["홍차(말린 홍차, 설탕, 유리병)는 열 50, 우롱차(말린 우롱차, 유리병)는 열 40이 필요합니다. 차 주전자를 Stove 위에 놓고 물을 채워도 열은 30까지만 오르므로 &c블레이즈 가루&r(1개당 열 35)를 넣어야 끓습니다.",
           "저그(유리판 7개)에는 서로 다른 차를 세 가지까지 담을 수 있고, 저그로 마시면 담긴 차의 효과를 모두 받습니다. 홍차와 우롱차를 비롯한 차 효과 대부분은 근처의 다른 플레이어에게도 퍼집니다."],
          ["item:herbalbrews:jug", "item:herbalbrews:black_tea", "item:herbalbrews:oolong_tea"],
          ["xp:10", f"item:{C_GOLD}*3"], deps=["c_tea"], optional=True),
    ])

CHAPTERS = [COUNTRY]
