# -*- coding: utf-8 -*-
"""Quest book v2 - part H: 손재주 공방 (building, decoration, storage)
Item tasks use wood-agnostic items only (FTB item tasks cannot take tags in this pack)."""
from dsl import Q, chapter

C_IRON = "lightmanscurrency:coin_iron"
C_GOLD = "lightmanscurrency:coin_gold"
C_EMERALD = "lightmanscurrency:coin_emerald"

CRAFTS = chapter(
    "crafts", "6. 손재주 공방", "town", "another_furniture:white_sofa",
    ["집 안팎을 가구, 지붕, 창문, 조명으로 꾸미고 창고를 정리하는 장입니다.",
     "나무 가구는 나무 종류마다 따로 있어서, 완료 조건은 어떤 나무로 지어도 상관없는 물건으로 정했습니다."],
    [
        # ------------------------------------------------------------------
        # spine: rooms of the house, then storage, then the finishing touch
        # ------------------------------------------------------------------
        Q("table", 0, 0, "식탁 차리기", "식기와 스툴",
          ["&bHandcrafted&r와 Another Furniture에는 탁자와 의자가 나무 종류별로 있으니 집에 맞는 것을 고르세요. 이 퀘스트는 어떤 나무로든 만들 수 있는 나무 접시, 나무 컵, 하얀색 스툴을 셉니다.",
           "접시와 컵은 가구 위에 올려 둘 수 있고, 스툴은 우클릭하면 앉을 수 있습니다."],
          ["item:handcrafted:wood_plate", "item:handcrafted:wood_cup", "item:another_furniture:white_stool*2"],
          ["xpp:80", "item:" + C_IRON + "*1"],
          shape="hexagon", size=1.5),

        Q("kitchen", 2, 0, "부엌", "오븐과 주방 후드",
          ["Handcrafted의 &e오븐&r은 훈연기처럼 음식을 익히는 부엌 블록이고, 주방 후드는 그 위에 다는 장식입니다.",
           "Macaw's 주방 수납장과 서랍은 모두 &e수납장 문&r이나 수납장 서랍을 재료로 쓰니, 먼저 2개를 만들어 두고 원하는 나무로 수납장을 짜세요."],
          ["item:handcrafted:oven", "item:handcrafted:kitchen_hood", "item:mcwfurnitures:cabinet_door*2"],
          ["xpp:150", "item:minecraft:white_wool*8"],
          deps=["table"]),

        Q("living", 4, 0, "거실", "소파와 전등",
          ["&bAnother Furniture&r의 소파는 아무 판자로 만들 수 있고, 나란히 놓으면 이어진 긴 소파가 됩니다. 우클릭하면 앉을 수 있습니다.",
           "Handcrafted 쿠션은 가구에 놓아 색을 바꾸는 데 쓰고, 화려한 침대의 재료로도 들어갑니다."],
          ["item:another_furniture:white_sofa*2", "item:another_furniture:white_lamp", "item:handcrafted:white_cushion"],
          ["xpp:200", "item:minecraft:glass*16", "item:" + C_IRON + "*2"],
          deps=["kitchen"]),

        Q("windows", 6, 0, "창문 달기", "Macaw's Windows",
          ["&bMacaw's Windows&r의 창문은 대부분 &e창문 틀&r(막대기와 유리)에 원목이나 돌을 더해 만듭니다. 창문 틀을 넉넉히 만들어 두고 집 벽에 맞는 창문을 고르세요.",
           "금속 커튼 봉에 커튼을 달면 창가가 완성됩니다. 다른 색 커튼과 블라인드는 JEI에서 찾아보세요."],
          ["item:mcwwindows:window_base*8", "item:mcwwindows:metal_curtain_rod", "item:mcwwindows:white_curtain"],
          ["xpp:200", "item:" + C_IRON + "*3"],
          deps=["living"]),

        Q("roof", 8, 0, "지붕 올리기", "Macaw's Roofs",
          ["&bMacaw's Roofs&r의 돌 지붕은 석재 절단기로 만듭니다. 조약돌 1개를 넣으면 경사면(Cobblestone Roof), 용마루(Top Roof), 지붕창(Attic Roof) 가운데 하나가 나옵니다.",
           "벽돌, 테라코타, 나무 지붕도 있으니 JEI 검색창에 roof를 입력해 보세요."],
          ["item:mcwroofs:cobblestone_roof*16", "item:mcwroofs:cobblestone_top_roof*4", "item:mcwroofs:cobblestone_attic_roof*2"],
          ["xpp:250", "choice:build_choice"],
          deps=["windows"]),

        Q("lights", 10, 0, "불 밝히기", "Macaw's Lights",
          ["어두운 곳에는 몬스터가 생기니 집 안팎을 밝힙니다. &e철 샹들리에&r에는 벌집 조각이 들어가는데, 꿀이 가득 찬 벌집이나 벌통을 가위로 긁어 얻고 아래에 모닥불을 피워 두면 벌이 덜 화냅니다.",
           "가로등은 한 번에 3개가 나오니 남는 것은 마을 길에 쓰세요."],
          ["item:mcwlights:iron_chandelier", "item:mcwlights:wall_lantern*2", "item:mcwlights:classic_street_lamp"],
          ["xp:3", "item:minecraft:lever*4", "item:" + C_IRON + "*3"],
          deps=["roof"]),

        Q("soph_chest", 12, 0, "창고 들이기", "Sophisticated Storage",
          ["&bSophisticated Storage&r의 상자와 통은 판자에 레버를 더해 만들고, 일반 상자에 레버를 더해 바꿀 수도 있습니다. 나무 종류는 상관없습니다.",
           "상자를 철 주괴 8개로 둘러싸면 칸이 더 많은 &e철 상자&r가 됩니다. 상자 2개, 통 1개, 철 상자 1개를 갖추면 완료됩니다."],
          ["item:sophisticatedstorage:chest*2", "item:sophisticatedstorage:barrel", "item:sophisticatedstorage:iron_chest"],
          ["xp:5", "item:minecraft:comparator*2", "item:" + C_GOLD + "*1"],
          deps=["lights"]),

        Q("controller", 14, 0, "창고 한곳에", "저장소 제어기",
          ["&e저장소 제어기&r를 Sophisticated 상자나 통에 맞닿게 놓으면, 서로 이어진 저장소 전체에 제어기 하나로 물건을 넣을 수 있고 호퍼나 파이프로 꺼낼 수도 있습니다.",
           "떨어진 곳의 저장소 묶음은 저장소 연결기를 붙인 뒤 저장소 도구로 제어기에 이으면 됩니다. 제어기에서 너무 먼 저장소는 연결되지 않습니다."],
          ["item:sophisticatedstorage:controller", "item:sophisticatedstorage:storage_link", "item:sophisticatedstorage:storage_tool"],
          ["xp:8", "item:" + C_GOLD + "*2", "table:crate_2"],
          deps=["soph_chest"]),

        Q("housewarming", 16, 0, "집들이", "손재주 공방의 마지막 작업",
          ["집의 마지막 손질입니다. 천장에는 &e금 샹들리에&r, 벽에는 화려한 그림(그림과 금 주괴)을 걸고, 귀중품은 철 상자를 금 주괴로 둘러싸 만든 금 상자에 넣습니다.",
           "Supplementaries Squared의 금 명판(Gold Plaque)에는 표지판처럼 글을 새길 수 있으니 대문 옆에 집 이름을 적어 두세요.",
           "이 장의 곁가지(다리, 서랍, 비밀 창고 등)는 필수가 아니니 필요할 때 하나씩 해 보세요."],
          ["item:mcwlights:golden_chandelier", "item:handcrafted:fancy_painting", "item:sophisticatedstorage:gold_chest",
           "item:suppsquared:gold_plaque"],
          ["xp:30", "item:" + C_EMERALD + "*1", "choice:build_choice"],
          deps=["controller"], shape="gear", size=2.0),

        # ------------------------------------------------------------------
        # upper branch: interior details
        # ------------------------------------------------------------------
        Q("floor", 2, -1.5, "바닥재 깔기", "Rechiseled 무늬 돌",
          ["부엌 바닥을 &bRechiseled&r 끌로 깎은 무늬 돌로 깔아 봅니다. 돌을 Large Stone Tiles로 깎되, 끌 화면에서 Connected textures를 On으로 켜야 옆 블록과 무늬가 이어지는 블록이 나옵니다.",
           "완료 조건은 이어지는 무늬(툴팁에 Connecting 표시) 16개입니다."],
          ["item:rechiseled:stone_big_tiles_connecting*16"],
          ["xpp:150", "choice:build_choice"],
          deps=["kitchen"], optional=True, icon="rechiseled:stone_big_tiles_slab_connecting"),

        Q("bedding", 4, -1.5, "침구 장만", "쿠션과 천",
          ["Handcrafted의 화려한 침대는 보통 침대처럼 잠을 자고 리스폰 지점을 정할 수 있으며, 판자와 양털에 쿠션과 천을 더해 만듭니다.",
           "다른 색 쿠션이나 천을 들고 침대를 우클릭하면 베개와 이불 색이 바뀌니, 침대를 원하는 나무로 만든 뒤 침구로 색을 맞추세요."],
          ["item:handcrafted:white_cushion*4", "item:handcrafted:white_sheet*4"],
          ["xpp:150", "table:crate_1"],
          deps=["living"], optional=True),

        Q("facade", 6, -1.5, "창가 꾸미기", "꽃 상자와 겉창",
          ["창문 아래에는 Supplementaries의 &e꽃 상자&r를 답니다. 아무 나무 반 블록과 흙으로 만들고, 꽃을 들고 우클릭하면 심을 수 있습니다.",
           "창문 양옆에는 철 다락문으로 만드는 Macaw's 철 겉창을 달아 보세요."],
          ["item:supplementaries:flower_box*2", "item:mcwwindows:iron_shutter*2"],
          ["xpp:150", "item:lightmanscurrency:coin_iron*2"],
          deps=["windows"], optional=True),

        Q("timber", 8, -1.5, "목골 외벽", "Supplementaries 목재 틀과 바름",
          ["Supplementaries의 &e목재 틀&r을 벽에 설치하고 아무 블록이나 들고 우클릭하면 그 블록이 틀 안에 채워져, 나무 뼈대가 드러난 외벽이 됩니다.",
           "바름(점토 덩이와 밀)을 막대기와 합치면 나뭇가지와 바름 틀이 되고, Supplementaries Squared의 Wattle and Daub Stairs로 지붕 아래 삼각벽까지 같은 무늬로 이을 수 있습니다."],
          ["item:supplementaries:timber_frame*8", "item:supplementaries:daub_frame*4", "item:suppsquared:daub_frame_stairs*4"],
          ["xpp:200", "item:minecraft:clay_ball*16"],
          deps=["roof"], optional=True),

        Q("soph_upgrades", 12, -1.5, "상자에 기능 달기", "기능 틀과 업그레이드",
          ["Sophisticated 상자와 통은 화면 옆 기능 칸에 업그레이드를 끼워 쓰며, 모든 기능은 &e기능 틀&r에서 시작합니다.",
           "1단계 쌓기 기능은 한 칸에 들어가는 양을 2배로 늘리고, 호퍼 기능은 위쪽 블록에서 물건을 끌어오거나 아래쪽으로 내보냅니다. 다른 기능은 기능 틀 위에서 U를 눌러 찾아보세요."],
          ["item:sophisticatedstorage:stack_upgrade_tier_1", "item:sophisticatedstorage:hopper_upgrade"],
          ["xp:5", "item:" + C_GOLD + "*1"],
          deps=["soph_chest"], optional=True),

        Q("secret", 14, -1.5, "비밀 창고", "FramedBlocks",
          ["&bFramedBlocks&r의 Framed Secret Storage는 다른 블록의 겉모습을 입힐 수 있는 수납함이고, Framed Door는 겉모습을 입힐 수 있는 문입니다. 벽과 같은 블록을 입히면 창고 입구가 드러나지 않습니다.",
           "Secret Storage는 Framed Chest 1개와 Framed Cube 4개로, Framed Door는 Framed Cube 6개로 3개가 나옵니다. Framing Saw를 쓰면 프레임 블록을 종류별로 골라 만들 수 있습니다."],
          ["item:framedblocks:framed_secret_storage", "item:framedblocks:framed_door", "item:framedblocks:framing_saw"],
          ["xp:5", "table:crate_2"],
          deps=["controller"], optional=True),

        # ------------------------------------------------------------------
        # lower branch: outdoors and bulk storage
        # ------------------------------------------------------------------
        Q("doors", 6, 1.5, "문 달기", "Macaw's Doors와 Trapdoors",
          ["&bMacaw's Doors&r에는 나무 문 말고도 철과 유리로 만드는 문이 있습니다. 유리 문과 강철 문은 가게나 작업장 입구에 잘 어울립니다.",
           "다락이나 지하실 입구에는 Macaw's Trapdoors의 Metal Glass Trapdoor를 쓰세요. 나무 문은 문 양식(Door Print)이 재료로 들어가는 것이 많으니 JEI에서 확인하세요."],
          ["item:mcwdoors:store_door", "item:mcwdoors:metal_door", "item:mcwtrpdoors:metal_trapdoor"],
          ["xpp:150", "item:" + C_IRON + "*2"],
          deps=["windows"], optional=True),

        Q("fence", 8, 1.5, "마당 담장", "Macaw's Fences",
          ["&bMacaw's Fences&r로 마당 경계에 담장을 두릅니다. 석재 벽돌 창살 담장과 같은 무늬의 창살 담장 문을 쓰면 드나드는 곳만 열어 둘 수 있습니다.",
           "Curved Metal Fence 같은 금속 울타리는 석재 절단기에 철창을 넣어 만듭니다."],
          ["item:mcwfences:railing_stone_brick_wall*6", "item:mcwfences:stone_brick_railing_gate", "item:mcwfences:curved_metal_fence*4"],
          ["xpp:150", "table:crate_1"],
          deps=["doors"], optional=True),

        Q("path", 10, 1.5, "마을 길", "Macaw's Paths",
          ["집과 전송석, 친구 집 사이를 길로 이어 봅니다. &bMacaw's Paths&r의 길 블록은 대부분 석재 절단기로 만들며, 석재 벽돌 1개를 넣으면 Stone Flagstone Path가 4개 나옵니다.",
           "길 양옆에 가로등을 세워 두면 밤에도 길을 찾기 쉽습니다."],
          ["item:mcwpaths:stone_flagstone_path*32", "item:mcwlights:classic_street_lamp*3"],
          ["xpp:200", "choice:build_choice"],
          deps=["lights"], optional=True),

        Q("bridge", 10, 3, "지붕 덮인 다리", "Macaw's Bridges",
          ["강을 건너는 길에는 &bMacaw's Bridges&r의 석재 벽돌 다리를 놓고, 아래에 돌 다리 지지대를 세워 받칩니다.",
           "다리 위에 지붕 블록을 얹으면 지붕 덮인 다리가 되고, 다리용 랜턴으로 밤길을 밝힐 수 있습니다."],
          ["item:mcwbridges:stone_brick_bridge*8", "item:mcwbridges:stone_bridge_pier*2", "item:mcwbridges:bridge_lantern*2",
           "item:mcwroofs:cobblestone_roof*8"],
          ["xp:5", "item:" + C_GOLD + "*2"],
          deps=["path"], optional=True),

        Q("drawers", 12, 1.5, "서랍 창고", "Storage Drawers",
          ["광물, 돌, 작물처럼 한 종류를 대량으로 모으는 물건은 &bStorage Drawers&r 서랍이 편합니다. 압축 서랍은 조각, 주괴, 블록처럼 서로 바뀌는 물건을 한 칸에서 다룹니다.",
           "&e서랍 제어기&r를 서랍 묶음에 붙이면 제어기에 넣은 물건이 맞는 서랍으로 들어가고, 저장 업그레이드를 끼우면 서랍 용량이 늘어납니다."],
          ["item:storagedrawers:controller", "item:storagedrawers:compacting_drawers_3", "item:storagedrawers:obsidian_storage_upgrade"],
          ["xp:8", "item:" + C_GOLD + "*2", "table:crate_2"],
          deps=["soph_chest"], optional=True),
    ])

CHAPTERS = [CRAFTS]
