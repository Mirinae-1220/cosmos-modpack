# -*- coding: utf-8 -*-
"""Quest book v2, part D: worlds (Nether/Undergarden/Deeper Darker, Twilight Forest, Aether, Bumblezone, End)."""
from dsl import Q, chapter

G = "worlds"

# ---------------------------------------------------------------------------
# 12. 네더와 지하
# ---------------------------------------------------------------------------
BELOW = chapter(
    "below", "12. 네더와 지하", G, "minecraft:netherrack",
    ["네더, 지하정원, 깊은 어둠, 이면세계를 다루는 장입니다."],
    [
        Q("nether", 0, 0, "네더 입장", "흑요석 차원문",
          ["&e흑요석&r으로 가로 4칸, 세로 5칸짜리 틀을 세우고 부싯돌과 부시로 불을 붙이면 네더 차원문이 열립니다.",
           "네더는 블레이즈 막대와 네더라이트, 그리고 이 장의 모든 깊은 곳으로 이어지는 출발점입니다.",
           "&c네더에서 침대를 쓰면 폭발&r하니 잠은 오버월드에서 자고, 돌아올 차원문 좌표는 지도에 꼭 표시해 두세요."],
          [], live="7805D6653448ADFB", shape="hexagon", size=1.5,
          extra_rewards=["item:lightmanscurrency:coin_iron*2"]),

        Q("fortress", 2, 0, "요새 공략", "네더 요새",
          ["네더 벽돌로 지은 요새는 블레이즈와 위더 스켈레톤의 소굴입니다.",
           "이 팩의 요새는 YUNG's Better Nether Fortresses로 바뀌어 훨씬 크고 복잡하니, 지나온 길을 횃불로 표시하며 들어가세요.",
           "&e블레이즈 막대&r는 양조기와 엔더의 눈의 재료라 엔드까지 이어지는 열쇠이며, 화염 저항 물약이 있으면 블레이즈 상대가 훨씬 편해집니다."],
          ["struct:betterfortresses:fortress", "item:minecraft:blaze_rod*6"],
          ["xp:6", "item:lightmanscurrency:coin_gold*1"],
          deps=["nether"]),

        Q("netherite", 4, 0, "네더라이트", "고대 잔해와 네더라이트 주괴",
          ["&e고대 잔해&r는 네더 아래쪽, 특히 Y 15 부근에 드물게 박혀 있으며 폭발에도 부서지지 않습니다.",
           "화로에서 녹인 네더라이트 파편 4개와 금 주괴 4개를 조합하면 네더라이트 주괴 1개가 됩니다.",
           "장비를 올리려면 보루 잔해에서 나오는 네더라이트 강화 대장장이 형판도 필요합니다.",
           "이 장의 마지막 목표인 워든 갑옷은 네더라이트 갑옷을 바탕으로 만듭니다."],
          ["item:minecraft:netherite_ingot*1"],
          ["xp:10", "item:minecraft:netherite_upgrade_smithing_template*1"],
          deps=["fortress"]),

        # --- Undergarden branch ---
        Q("ug_enter", 2, -2, "지하정원", "카탈리스트로 여는 차원문",
          ["구리 주괴 4개, 돌 4개, 엔더 진주 1개로 &e카탈리스트&r를 만드세요(아이템 위에서 R).",
           "돌 벽돌, 심층암 벽돌, 심층암 타일 같은 블록으로 네더 차원문과 같은 모양의 틀을 세우고 카탈리스트로 우클릭하면 지하정원으로 가는 문이 열립니다.",
           "빛이 거의 없고 부패에서 태어난 괴물이 돌아다니니 횃불과 음식을 넉넉히 챙기세요.",
           "이곳의 크로그룸과 서리철은 철을 대신할 좋은 장비 재료입니다."],
          ["adv:undergarden:undergarden/enter_undergarden"],
          ["xp:5", "item:minecraft:torch*32"],
          deps=["nether"], optional=True),

        Q("ug_guardian", 4, -2, "잊혀진 수호자", "지하정원의 지하묘지",
          ["지하정원의 &b지하묘지&r는 돌로 된 미로 같은 구조물이고, 그 안을 잊혀진 수호자가 지키고 있습니다.",
           "수호자를 쓰러뜨리면 잊혀진 조각 4~16개를 떨어뜨리며, 조각 9개가 잊혀진 주괴 1개가 됩니다.",
           "묘지의 상자에서는 잊혀진 강화 대장장이 형판도 나오니 빠짐없이 열어 보세요.",
           "처치 기록은 마지막 일격을 넣은 사람에게 남고, 파티를 맺고 가면 파티 전체에 함께 쌓입니다."],
          ["struct:undergarden:catacombs", "kill:undergarden:forgotten_guardian*1"],
          ["xp:10", "table:crate_3"],
          deps=["ug_enter"], optional=True),

        Q("ug_forgotten", 6, -2, "잊혀진 무기", "잊혀진 도구 강화",
          ["수호자의 조각을 모아 &e잊혀진 주괴&r를 만들고, 지하묘지 상자에서 잊혀진 강화 대장장이 형판을 챙기세요.",
           "대장장이 작업대에 형판, 크로그룸 도구, 잊혀진 주괴를 올리면 지하정원 최고 등급의 잊혀진 도구로 강화됩니다.",
           "형판은 다이아몬드 7개와 깊은돌 1개로 두 장으로 복제할 수 있으니, 원본 한 장은 꼭 남겨 두세요."],
          ["item:undergarden:forgotten_ingot*1", "item:undergarden:forgotten_upgrade_smithing_template*1"],
          ["xp:12", "item:lightmanscurrency:coin_gold*4"],
          deps=["ug_guardian"], optional=True),

        # --- Deep dark line ---
        Q("city", 6, 0, "고대 도시", "깊은 어둠의 고대 도시",
          ["심층암 지대 깊은 곳의 깊은 어둠 생물군계에는 스컬크로 뒤덮인 &b고대 도시&r가 숨어 있습니다.",
           "상자에는 메아리 조각, 워든 강화 대장장이 형판, 워든 갑각 같은 귀한 전리품이 들어 있습니다.",
           "&c스컬크 비명체가 여러 번 울리면 워든이 올라오니&r, 웅크려 걸어 진동을 줄이고 스컬크 감지체 근처에서는 블록을 함부로 부수지 마세요.",
           "도시 한가운데의 거대한 강화된 심층암 구조물은 다음 단계에서 다시 찾게 됩니다."],
          ["adv:deeperdarker:main/find_ancient_city"],
          ["xp:10", "table:crate_3"],
          deps=["netherite"]),

        Q("warden", 8, 0, "워든", "고대 도시의 보스",
          ["고대 도시의 스컬크 비명체를 일부러 울려 워든을 불러낼 수 있습니다.",
           "체력이 500이나 되고 근접 공격이 매우 아프며, 멀리 떨어지면 벽과 방패를 무시하는 음파 공격을 쏩니다.",
           "마법이 부여된 네더라이트 장비, 힘 물약과 재생 물약, 황금 사과를 챙기고 3~4명 파티로 가는 것을 추천합니다.",
           "쓰러뜨리면 &e깊은 곳의 심장&r과 워든 갑각을 떨어뜨리는데, 심장은 이면세계로 가는 유일한 열쇠입니다.",
           "처치 퀘스트는 마지막 일격을 넣은 사람(파티를 맺었다면 그 파티)만 완료되니, 파티가 다른 친구도 완료하려면 워든을 여러 번 불러내야 합니다."],
          [], live="2820DF606BE86D6B", deps=["city"],
          extra_rewards=["item:lightmanscurrency:coin_gold*3"]),

        Q("otherside", 10, 0, "이면세계", "깊은 곳의 심장으로 여는 차원문",
          ["고대 도시 한가운데의 강화된 심층암 틀 안쪽에 &e깊은 곳의 심장&r을 사용하면 이면세계(Otherside)로 가는 차원문이 열립니다.",
           "이면세계는 스컬크로 뒤덮인 거대한 동굴 차원으로, 스토커와 스컬크 지네 같은 새로운 괴물이 살고 있습니다.",
           "심장은 사용하면 사라지니 차원문 위치를 지도에 기록하고, 문 근처에 안전한 거점을 만들어 두세요."],
          [], live="05BA69B02532EB8D", deps=["warden"],
          extra_rewards=["item:lightmanscurrency:coin_gold*2"]),

        Q("temple", 12, 0, "고대 신전", "이면세계의 고대 신전",
          ["이면세계 깊은 곳 어딘가에 &b고대 신전&r이 숨어 있습니다.",
           "신전 곳곳의 고대 꽃병을 깨면 전리품이 나오기도 하지만, 주변에 스토커 같은 위험한 괴물이 많으니 체력을 넉넉히 유지하며 탐색하세요.",
           "이면세계를 돌아다니며 얻는 스컬크 뼈와 영혼 수정, 그리고 깊은 곳의 심장으로 음파를 쏘는 울림의 지팡이도 만들 수 있습니다."],
          ["adv:deeperdarker:main/find_ancient_temple"],
          ["xp:15", "item:lightmanscurrency:coin_emerald*1"],
          deps=["otherside"]),

        Q("echo", 14, 0, "강화된 메아리", "팬텀 막으로 감싼 메아리 조각",
          ["&e강화된 메아리 조각&r은 메아리 조각 1개를 워든 갑각 4개와 팬텀 막 4개로 감싸서 만듭니다.",
           "워든 갑각은 워든이 1~3개씩 떨어뜨리고 고대 도시 상자에서도 가끔 나옵니다.",
           "워든 강화 대장장이 형판은 고대 도시 상자에서 얻고, 다이아몬드 7개와 스컬크 1개로 복제할 수 있습니다.",
           "갑옷 한 벌을 맞추려면 조각과 형판이 각각 4개씩 필요합니다."],
          ["item:deeperdarker:reinforced_echo_shard*1", "item:deeperdarker:warden_upgrade_smithing_template*1"],
          ["xp:15", "item:minecraft:phantom_membrane*8"],
          deps=["temple"]),

        Q("warden_armor", 16, 0, "워든 갑옷", "네더라이트 갑옷 강화",
          ["네더라이트 갑옷 네 부위에 워든 강화 대장장이 형판과 강화된 메아리 조각을 더하면 &e워든 갑옷&r이 완성됩니다.",
           "같은 방식으로 네더라이트 검과 도구도 워든 장비로 강화할 수 있습니다."],
          ["adv:deeperdarker:main/warden_armor"],
          ["xp:40", "item:lightmanscurrency:coin_diamond*1", "table:crate_4"],
          deps=["echo"], shape="gear", size=2.0),
    ])

# ---------------------------------------------------------------------------
# 13. 황혼의 숲
# ---------------------------------------------------------------------------
TWILIGHT = chapter(
    "twilight", "13. 황혼의 숲", G, "twilightforest:naga_trophy",
    ["보스를 순서대로 쓰러뜨려야 다음 지역이 열리는 차원입니다.",
     "나가에서 시작해 눈의 여왕을 거쳐 마지막 고원까지 진행합니다."],
    [
        Q("tf_enter", 0, 0, "황혼의 숲", "다이아몬드로 여는 차원문",
          ["흙이나 잔디 위에 2×2 물웅덩이를 만들고, 웅덩이 둘레 블록 위에 꽃이나 풀을 빙 둘러 심은 뒤 &e다이아몬드&r를 물에 던지면 번개와 함께 차원문이 열립니다.",
           "황혼의 숲은 보스를 순서대로 쓰러뜨려야 다음 지역이 열리며, 순서를 건너뛰고 들어가면 실명, 화상, 추위 같은 저주가 걸립니다.",
           "보상인 빈 마법의 지도를 숲 안에서 사용하면 주변 지형과 보스 구조물이 표시됩니다.",
           "번개에 주변이 탈 수 있으니 차원문은 집에서 조금 떨어진 곳에 만드세요."],
          [], live="6078FC5145F5D5BC", shape="hexagon", size=1.5,
          extra_rewards=["item:lightmanscurrency:coin_iron*5"]),

        Q("naga", 2, 0, "나가", "나가의 정원",
          ["숲 곳곳의 &b나가의 정원&r에서 거대한 뱀 나가가 기다립니다.",
           "돌진하는 몸통에 정면으로 맞서지 말고 옆으로 피하면서 공격하세요. 철 이상의 장비와 방패면 1~2명으로도 충분합니다.",
           "이 서버에서는 황혼의 숲 보스의 전리품이 보스가 있던 자리의 상자에 들어갑니다.",
           "이 퀘스트는 황혼의 숲 진행 발전 과제로 확인하므로, 나가가 쓰러질 때 &a한 번이라도 피해를 준 사람은 모두&r 완료됩니다."],
          [], live="0498CAA496CC55D9", deps=["tf_enter"], tasks_override=["adv:twilightforest:progress_naga"],
          extra_rewards=["item:lightmanscurrency:coin_gold*1"]),

        Q("lich", 4, 0, "리치", "리치 타워",
          ["&b리치 타워&r 꼭대기 방에 사는 리치는 여러 단계로 싸우는 보스입니다.",
           "처음에는 방어막을 두른 채 마법탄과 분신으로 공격하고, 나중에는 하수인을 불러내거나 직접 달려듭니다.",
           "원거리 무기와 근접 무기를 모두 챙기고, 2~3명이 함께 가면 하수인 정리가 훨씬 쉽습니다.",
           "리치를 쓰러뜨려야 어둠의 숲과 눈덮인 숲 같은 다음 지역의 저주가 풀립니다. 리치에게 피해를 준 사람은 모두 완료됩니다."],
          [], live="1BF7F84E5934042F", deps=["naga"], tasks_override=["adv:twilightforest:progress_lich"],
          extra_rewards=["item:lightmanscurrency:coin_gold*2"]),

        # --- labyrinth / hydra line ---
        Q("labyrinth", 6, 0, "미로와 미노시룸", "황혼의 늪지 지하",
          ["황혼의 늪지 지하에는 미노타우르스가 지키는 &b미노타우르스 미로&r가 있습니다.",
           "가장 깊은 곳의 미노시룸을 쓰러뜨리면 &e미노타우르스 스트로가노프&r를 얻는데, 이것을 먹어야 불타는 늪지의 열기를 견딜 수 있습니다.",
           "늪지에는 모기 무리가, 미로에는 미노타우르스와 미로 슬라임이 많으니 길을 표시하며 내려가세요. 미노시룸 한 마리에서 스트로가노프가 여러 개 나오고 싸운 인원이 많으면 더 나오니, 파티원끼리 나눠 먹으면 각자 완료됩니다."],
          ["struct:twilightforest:labyrinth", "adv:twilightforest:progress_labyrinth"],
          ["xp:12", "item:lightmanscurrency:coin_gold*3"],
          deps=["lich"]),

        Q("hydra", 8, 0, "히드라", "불타는 늪지",
          ["&b불타는 늪지&r의 히드라의 굴에 사는 히드라는 여러 개의 머리로 불과 박격포를 퍼붓습니다.",
           "스트로가노프를 먹지 않으면 늪지에 들어서자마자 불이 붙으니 반드시 미로를 먼저 끝내세요.",
           "넓은 굴에서 계속 움직이며 박격포를 피하고, 화염 저항 물약과 3명 이상의 파티를 추천합니다.",
           "떨어뜨리는 파이어리 피를 철 주괴와 조합하면 파이어리 주괴가 됩니다. 히드라에게 피해를 준 사람은 모두 완료됩니다."],
          [], live="09E95F12C6FD93B4", deps=["labyrinth"], tasks_override=["adv:twilightforest:progress_hydra"],
          extra_rewards=["item:lightmanscurrency:coin_gold*3"]),

        # --- dark forest line ---
        Q("pedestal", 6, -2, "트로피 받침대", "어둠의 숲 트로피 받침대",
          ["보스를 쓰러뜨리면 트로피를 얻습니다.",
           "&b어둠의 숲&r 폐허에 있는 트로피 받침대에 보스 트로피를 올려 자격을 증명하면, 땅속 기사 요새로 가는 길이 열립니다.",
           "어둠의 숲은 리치를 쓰러뜨리기 전에 들어가면 실명이 걸리고, 낮에도 어두워 괴물이 많으니 조명을 넉넉히 챙기세요."],
          ["adv:twilightforest:progress_trophy_pedestal"],
          ["xp:10", "table:crate_3"],
          deps=["lich"]),

        Q("knights", 8, -2, "팬텀 기사", "어둠의 숲 기사 요새",
          ["받침대 아래 땅속의 &b기사 요새&r에는 고블린 기사와 함정이 가득하고, 가장 깊은 방에서 팬텀 기사들이 차례로 나타납니다.",
           "갑옷이 단단한 적이 많으니 공격력 높은 무기와 회복 수단을 충분히 챙기고 파티로 들어가세요.",
           "팬텀 기사를 모두 물리치면 다음 목적지인 어둠의 탑의 카미나이트 장치를 다룰 수 있게 됩니다."],
          ["struct:twilightforest:knight_stronghold", "adv:twilightforest:progress_knights"],
          ["xp:15", "item:lightmanscurrency:coin_gold*4"],
          deps=["pedestal"]),

        Q("ur_ghast", 10, -2, "유어 가스트", "어둠의 탑 꼭대기",
          ["어둠의 숲 한가운데 솟은 &b어둠의 탑&r 꼭대기에서 유어 가스트가 기다립니다.",
           "가스트 함정 근처에서 카미나이트 가스트유체를 처치하면 함정이 충전되고, 함정을 작동시키면 하늘에 떠 있던 유어 가스트를 끌어내릴 수 있습니다.",
           "화염구가 강하니 화염 저항 물약과 원거리 무기를 챙기세요.",
           "떨어뜨리는 파이어리 눈물도 파이어리 주괴의 재료입니다. 유어 가스트에게 피해를 준 사람은 모두 완료됩니다."],
          [], live="10175C226E034FF4", deps=["knights"], tasks_override=["adv:twilightforest:progress_ur_ghast"],
          extra_rewards=["item:lightmanscurrency:coin_gold*3"]),

        # --- snow line ---
        Q("yeti", 6, 2, "우두머리 예티", "눈덮인 숲의 예티 동굴",
          ["&b눈덮인 숲&r의 예티 동굴 깊은 곳에 우두머리 예티가 삽니다.",
           "얼음을 던지고 천장에서 얼음을 떨어뜨리니 한자리에 머물지 말고 계속 움직이며 싸우세요.",
           "&e우두머리 예티 모피&r를 얻으면 빙하의 혹한을 견딜 수 있게 되어, 눈의 여왕에게 가는 길이 열립니다."],
          ["struct:twilightforest:yeti_cave", "adv:twilightforest:progress_yeti"],
          ["xp:12", "item:lightmanscurrency:coin_gold*3"],
          deps=["lich"]),

        Q("snow_queen", 8, 2, "눈의 여왕", "오로라 궁전 꼭대기",
          ["&b황혼의 빙하&r 위에 솟은 오로라 궁전 꼭대기에서 눈의 여왕이 기다립니다.",
           "여왕은 주위에 얼음 코어를 띄우고 얼음을 쏟아부으며, 궁전을 오르는 길에도 수호자가 많습니다.",
           "회복 수단과 원거리 무기를 넉넉히 챙기고 3명 이상 파티로 도전하세요.",
           "우두머리 예티를 먼저 잡지 않으면 빙하의 추위 때문에 제대로 싸울 수 없습니다. 여왕에게 피해를 준 사람은 모두 완료됩니다."],
          [], live="7020EF095F9F3F68", deps=["yeti"], tasks_override=["adv:twilightforest:progress_glacier"],
          extra_rewards=["item:lightmanscurrency:coin_gold*3"]),

        # --- merge ---
        Q("troll", 10, 0, "재의 램프", "트롤 동굴",
          ["히드라, 유어 가스트, 눈의 여왕을 모두 쓰러뜨리면 &b황혼의 고원&r을 뒤덮던 산성비가 그칩니다.",
           "고원 아래의 트롤 동굴에는 블록을 던지는 트롤과 귀한 광석이 가득하고, 그 안 어딘가에서 &e재의 램프&r를 찾을 수 있습니다.",
           "재의 램프는 고원 위를 가로막은 가시덩굴 벽을 태워 없애는 도구입니다."],
          ["adv:twilightforest:progress_troll"],
          ["xp:20", "item:lightmanscurrency:coin_emerald*1"],
          deps=["hydra", "ur_ghast", "snow_queen"]),

        Q("tf_end", 12, 0, "숲의 끝", "마지막 고원",
          ["재의 램프로 가시덩굴을 태우며 길을 열고 &b마지막 고원&r에 발을 디디면 황혼의 숲 진행이 끝납니다.",
           "고원 위에는 마지막 고원 성이 서 있지만, 모드 제작진이 아직 완성하지 않은 곳이라 그 너머의 보스는 없습니다.",
           "모아 둔 보스 트로피로 집을 꾸미거나, 역제작대와 지팡이들로 다음 모험을 준비해 보세요."],
          ["adv:twilightforest:progression_end"],
          ["xp:40", "item:lightmanscurrency:coin_diamond*1", "choice:gear_choice"],
          deps=["troll"], shape="gear", size=2.0),
    ])

# ---------------------------------------------------------------------------
# 14. 하늘 섬
# ---------------------------------------------------------------------------
AETHER = chapter(
    "aether", "14. 하늘 섬", G, "aether:golden_parachute",
    ["발광석 차원문으로 가는 하늘 섬 차원 에테르입니다.",
     "청동, 은, 금 던전을 차례로 공략합니다."],
    [
        Q("ae_enter", 0, 0, "에테르", "발광석 차원문",
          ["&e발광석&r 블록으로 네더 차원문과 같은 모양의 틀을 세우고 안쪽에 물을 부으면 에테르로 가는 문이 열립니다.",
           "섬 가장자리에서 떨어지면 오버월드 하늘 높이로 떨어지니, 보상으로 받는 황금 낙하산을 늘 챙겨 다니세요.",
           "암브로시움 광석에서 나오는 암브로시움 조각은 제단 연료이자 체력을 조금 채워 주는 비상 식량이니 보이는 대로 캐 두세요."],
          [], live="4BC3A153633B3621", shape="hexagon", size=1.5,
          extra_rewards=["item:lightmanscurrency:coin_iron*3"]),

        Q("altar", 2, 0, "제단", "Zanite와 Altar",
          ["성석 사이에서 캐는 &eZanite Gemstone&r은 에테르의 첫 번째 쓸 만한 장비 재료입니다.",
           "성석 8개로 Zanite 1개를 둘러싸면 Altar가 됩니다. 제단은 암브로시움 조각을 연료로 아이템에 마법을 걸거나 수리하는 에테르의 핵심 작업대입니다.",
           "제단에서 무엇을 할 수 있는지는 제단 아이템 위에서 U를 눌러 JEI로 확인하세요."],
          ["adv:aether:zanite", "adv:aether:craft_altar"],
          ["xp:5", "item:aether:ambrosium_shard*16"],
          deps=["ae_enter"]),

        Q("gravitite", 4, 0, "떠오르는 광석", "Gravitite 광석",
          ["&eGravitite Ore&r는 에테르에서 가장 드문 광석으로, 위가 비어 있으면 둥실 떠오르는 성질이 있습니다.",
           "캔 광석을 Altar에 넣고 마법을 걸면 마법이 부여된 그래비타이트가 되고, 이것으로 에테르 최고 등급의 Gravitite 장비를 만듭니다.",
           "광석이 떠올라 날아가지 않도록 위를 블록으로 막은 뒤 캐세요."],
          ["adv:aether:enchanted_gravitite"],
          ["xp:10", "item:lightmanscurrency:coin_gold*3"],
          deps=["altar"]),

        Q("slider", 6, 0, "슬라이더", "청동 던전 보스",
          ["섬 속에 묻힌 &b청동 던전&r의 보스 방에는 바닥을 미끄러지며 들이받는 거대한 돌덩이, 슬라이더가 잠들어 있습니다.",
           "&c슬라이더는 곡괭이로 때려야만 피해가 들어가니&r 좋은 곡괭이를 챙기고, 벽에 몰리지 않도록 방 가운데에서 움직이세요.",
           "쓰러뜨리면 나오는 청동 열쇠로 보물 상자를 열 수 있고, 그 안의 장비가 은 던전 도전의 발판이 됩니다. &c처치는 마지막 일격을 넣은 사람(파티를 맺었다면 그 파티)만 인정되고&r 보스는 던전마다 하나뿐이니, 파티가 다른 친구도 완료하려면 던전을 여러 곳 찾아야 합니다."],
          [], live="7899B3577C1431B8", deps=["gravitite"],
          extra_rewards=["item:lightmanscurrency:coin_gold*2"]),

        Q("valkyrie", 8, 0, "발키리 여왕", "은 던전 보스",
          ["구름 위의 커다란 &b은 던전&r에는 발키리들과 그 여왕이 삽니다.",
           "여왕은 부하들에게서 승리 훈장 10개를 모아 와야 도전을 받아 주니, 먼저 던전 안의 발키리를 쓰러뜨려 메달을 모으세요.",
           "여왕은 번개 수정을 쏘며 달려들어 오니 Gravitite 장비와 회복 수단을 챙기고, 2~3명 파티로 도전하는 것을 추천합니다.",
           "보물 상자에서는 발키리 장비와 재생석 같은 귀한 물건이 나옵니다. 처치는 마지막 일격을 넣은 사람(파티를 맺었다면 그 파티)에게 인정됩니다."],
          [], live="15E95D83F038D8C9", deps=["slider"],
          extra_rewards=["item:lightmanscurrency:coin_gold*3"]),

        Q("sun_spirit", 10, 0, "태양의 정령", "금 던전 보스",
          ["큰 섬 깊숙이 숨은 &b금 던전&r의 주인, 태양의 정령은 에테르에 영원한 낮을 내리는 존재입니다.",
           "불꽃 공격이 거세고, 정령이 얼어붙어 있을 때 공격해야 피해가 제대로 들어갑니다(싸우는 도중 뜨는 안내 문구를 잘 읽으세요).",
           "화염 저항 물약과 불을 끌 물 양동이를 챙기고, 파티로 도전하세요.",
           "쓰러뜨리면 금 열쇠와 함께 에테르의 시간을 바꾸는 태양 제단을 얻습니다. 처치는 마지막 일격을 넣은 사람(파티를 맺었다면 그 파티)에게 인정됩니다."],
          [], live="3CEC103F54F73999", deps=["valkyrie"],
          extra_rewards=["item:lightmanscurrency:coin_emerald*1"]),

        Q("stratus", 12, 0, "성층 갑옷", "Deep Aether 최종 장비",
          ["&bDeep Aether&r가 더한 에테르 최종 장비, Stratus 장비를 만듭니다.",
           "스트라투스 주괴는 Chromatic Aercloud 5개에 Gravitite, Zanite, Ambrosium, Skyjade를 하나씩 더해 만듭니다. Chromatic Aercloud는 빌드 한계 근처의 드문 스털링 에어클라우드를 Altar에서 마법 걸어 얻습니다.",
           "에테르 던전 보물 상자(주로 금 던전)에서 나오는 Stratus 대장장이 형판으로 Gravitite 장비를 강화하면 Stratus 장비가 됩니다. 형판은 다이아몬드와 성석으로 복제할 수 있습니다.",
           "네 부위를 모두 갖추면 대시와 높은 점프 능력이 생깁니다."],
          ["item:deep_aether:stratus_chestplate*1"],
          ["xp:35", "item:lightmanscurrency:coin_diamond*1", "choice:gear_choice"],
          deps=["sun_spirit"], shape="gear", size=2.0),

        Q("moa", 4, 1.5, "모아 키우기", "Moa 부화",
          ["에테르에는 공중에서 여러 번 점프하는 새, &eMoa&r가 삽니다.",
           "Moa Egg를 구해 부화기(Holystone 8개 + Ambrosium Torch)에 넣고 암브로시움 횃불을 연료로 기다리면 새끼 Moa가 태어납니다.",
           "알의 색에 따라 공중 점프 횟수가 다르며, 파란 Moa는 3번, 가장 귀한 검은 Moa는 8번까지 뜁니다."],
          ["adv:aether:obtain_egg", "adv:aether:incubate_moa"],
          ["xp:6", "item:aether:ambrosium_torch*16"],
          deps=["altar"], optional=True),

        Q("deep_aether", 2, -1.5, "깊은 에테르", "빛나는 숲과 황금 언덕",
          ["&bDeep Aether&r 모드가 에테르에 새로운 생물군계를 더했습니다.",
           "빛나는 Aerglow Forest와 금빛 풀이 덮인 Golden Heights를 둘러보고, 철 이상의 곡괭이로 하늘옥 광석을 캐 보세요.",
           "Skyjade 장비는 처음에는 다이아몬드보다 강하지만 내구도가 줄수록 약해지는 독특한 장비입니다."],
          ["biome:deep_aether:aerglow_forest", "biome:deep_aether:golden_heights", "item:deep_aether:skyjade*4"],
          ["xp:6", "item:lightmanscurrency:coin_gold*1"],
          deps=["ae_enter"], optional=True),

        Q("brass", 8, -1.5, "폭풍의 눈", "황동 던전 보스",
          ["Deep Aether의 &b황동 던전&r(Brass Dungeon)에는 바람의 보스 폭풍의 눈이 기다립니다.",
           "거센 바람에 밀려 떨어지지 않도록 낭떠러지 근처에서는 싸우지 말고, 보스를 계속 두드리세요.",
           "처치하면 나오는 황동 열쇠로 보물 상자를 열 수 있습니다. 발전 과제는 마지막 일격을 넣은 사람만 받지만, 파티를 맺었다면 이 퀘스트는 파티 전체가 완료됩니다."],
          ["struct:deep_aether:brass_dungeon", "adv:deep_aether:brass_dungeon"],
          ["xp:12", "table:crate_3"],
          deps=["slider"], optional=True),
    ])

# ---------------------------------------------------------------------------
# 15. 벌의 차원
# ---------------------------------------------------------------------------
BUMBLE = chapter(
    "bumblezone", "15. 벌의 차원", G, "the_bumblezone:honey_compass",
    ["벌집에 엔더 진주를 던지면 꿀로 가득 찬 차원이 열립니다.",
     "벌을 공격하지 말고 여왕벌의 퀘스트를 진행하세요."],
    [
        Q("bz_enter", 0, 0, "범블존", "벌집에 엔더 진주 던지기",
          ["벌집이나 벌통을 향해 &e엔더 진주&r를 던지면 꿀과 밀랍으로 가득 찬 벌의 차원, 범블존으로 빨려 들어갑니다. 피스톤으로 벌집에 밀려 들어가도 됩니다.",
           "돌아올 때는 차원의 맨 아래나 맨 위 너머로 나가면 죽지 않고 바깥 세계로 돌아옵니다.",
           "&c범블존에서 벌을 때리거나 꿀 블록, 벌집 유충 블록, 로열 젤리 블록을 캐면&r 벌의 분노가 걸려 벌 떼가 덤비니 조심하세요."],
          [], live="63C9C4973346E3AA", shape="hexagon", size=1.5,
          extra_rewards=["item:lightmanscurrency:coin_iron*3"]),

        Q("cell_maze", 2, 0, "벌집 미로", "꿀 나침반이 가리키는 곳",
          ["범블존 안에서 &e꿀 나침반&r으로 허공을 우클릭하면 가까운 벌집 미로를 가리킵니다.",
           "미로 안 상자에는 벌침 창이나 특별한 꿀 나침반 같은 귀한 물건이 들어 있습니다.",
           "그냥 들어가면 벌의 분노가 걸리지만, 꽃 머리장식을 쓰고 들어가면 미로 안에서도 분노가 걸리지 않습니다."],
          ["adv:the_bumblezone:structures/enter_cell_maze"],
          ["xp:6", "table:crate_2"],
          deps=["bz_enter"]),

        Q("spear", 2, -1.5, "벌침 창", "벌집 미로 상자의 무기",
          ["&e벌침 창&r은 벌집 미로를 비롯한 범블존 구조물의 상자에서 찾을 수 있는 무기입니다.",
           "던질 수도 있고, Neurotoxin 마법이 붙으면 맞은 적에게 독이나 마비를 일으킵니다.",
           "여왕벌의 퀘스트 중에는 이 창으로 위더를 쓰러뜨리는 항목도 있으니 하나는 꼭 챙겨 두세요."],
          ["adv:the_bumblezone:stinger_spear/obtain_stinger_spear"],
          ["xp:6", "item:lightmanscurrency:coin_gold*1"],
          deps=["bz_enter"], optional=True),

        Q("queen", 4, 0, "여왕벌 알현", "왕좌 기둥",
          ["벌집 미로 상자에서 나오는 왕좌용 꿀 나침반을 따라가면 &b왕좌 기둥&r에 앉은 여왕벌을 만날 수 있습니다.",
           "여왕벌에게 원하는 물건을 건네면 다른 보물로 바꿔 주며, 첫 거래를 하면 '여왕벌의 퀘스트' 발전 과제가 시작됩니다.",
           "여왕벌은 범블존의 지배자이니 절대 공격하지 마세요."],
          ["adv:the_bumblezone:structures/enter_throne_pillar", "adv:the_bumblezone:the_queens_desire/the_beginning"],
          ["xp:10", "item:the_bumblezone:royal_jelly_bottle*1"],
          deps=["cell_maze"]),

        Q("bee_essence", 6, 0, "벌의 정수", "여왕벌의 퀘스트 완료",
          ["여왕벌의 퀘스트는 벌 번식, 거미 사냥, 꽃가루덩이 맞히기, 여왕벌과 128번 거래하기, 그리고 &c벌 갑옷을 모두 입고 엔더 드래곤 처치하기&r까지 이어지는 긴 도전입니다.",
           "발전 과제 화면의 범블존 탭에서 남은 항목을 확인할 수 있습니다.",
           "모두 끝낸 뒤 여왕벌을 우클릭하면 최종 보상인 &e벌의 정수&r를 받는데, 이것을 먹어야 이 퀘스트가 완료됩니다."],
          ["adv:the_bumblezone:essence/bee_essence_infusion"],
          ["xp:30", "item:lightmanscurrency:coin_diamond*1", "table:crate_4"],
          deps=["queen"], shape="gear", size=2.0),
    ])

# ---------------------------------------------------------------------------
# 16. 엔드
# ---------------------------------------------------------------------------
END = chapter(
    "end", "16. 엔드", G, "betterend:eternal_crystal",
    ["드래곤을 쓰러뜨리면 바깥 섬으로 가는 관문이 열립니다.",
     "BetterEnd의 바깥 섬과 엔드 금속으로 영원석 갑옷을 만듭니다."],
    [
        Q("end_enter", 0, 0, "엔드", "엔드 차원문",
          ["요새의 엔드 차원문에 엔더의 눈을 모두 채우면 엔드로 갈 수 있습니다.",
           "이 서버의 엔드는 &bBetterEnd&r와 YUNG's Better End Island로 새로워져, 중앙 섬부터 바깥 섬까지 처음 보는 생물군계와 구조물이 가득합니다.",
           "드래곤을 쓰러뜨리기 전까지는 죽는 것 말고 돌아올 방법이 없습니다. 죽어도 아이템은 남지만 경험치 레벨의 절반을 잃고 장비 내구도가 깎이니, 장비를 수리하고 블록과 음식을 충분히 챙긴 뒤에 뛰어드세요."],
          [], live="6E57AA69D7553B25", shape="hexagon", size=1.5,
          extra_rewards=["item:lightmanscurrency:coin_gold*1"]),

        Q("dragon", 2, 0, "엔더 드래곤", "탑 위의 수정부터 부수세요",
          ["중앙 섬을 둘러싼 탑 꼭대기의 &e엔드 수정&r이 드래곤을 계속 회복시키니, 활이나 쇠뇌로 수정부터 모두 부수세요. 철창에 갇힌 수정은 탑을 올라가 직접 깨야 합니다.",
           "엔더맨과 눈이 마주치지 않도록 조각한 호박을 쓰거나 시선을 낮추고, 낙하에 대비해 물 양동이나 느린 낙하 물약을 챙기세요.",
           "처치 퀘스트는 마지막 일격을 넣은 사람(파티를 맺었다면 그 파티)만 완료되니, 파티가 다른 친구도 완료하려면 출구 차원문 가장자리에 엔드 수정 4개를 놓아 드래곤을 다시 불러내야 합니다."],
          [], live="3E62AB0DFA5BE0F0", deps=["end_enter"],
          extra_rewards=["item:lightmanscurrency:coin_emerald*1"]),

        Q("smelter", 4, 0, "엔드 대장간", "엔드 돌 용광로와 망치",
          ["BetterEnd의 금속은 일반 화로가 아니라 &e엔드 돌 용광로&r에서 합금으로 만듭니다.",
           "엔드 섬에서 해루석 광석을 캐 화로에 녹이고, 해루석 주괴 4개, 엔드 돌 벽돌 2개, 화로 2개로 용광로를 조립하세요.",
           "다이아몬드 4개와 막대기 2개로 &e다이아몬드 대장장이 망치&r를 만드세요(철 망치는 이 퀘스트에서 인정되지 않습니다). 모루 위에 재료를 올리고 망치로 두드리면 엔더 진주가 엔더 가루로, 주괴가 단조 판금으로 바뀝니다."],
          ["adv:betterend:hammer", "item:betterend:end_stone_smelter*1"],
          ["xp:10", "item:minecraft:ender_pearl*8"],
          deps=["dragon"]),

        Q("terminite", 6, 0, "종말석", "철과 엔더 가루의 합금",
          ["엔드 돌 용광로에 철 주괴(또는 해루석 주괴)와 &e엔더 가루&r를 넣으면 종말석 주괴가 나옵니다.",
           "종말석 주괴를 모루 위에서 다이아몬드 이상의 대장장이 망치로 두드려 종말석 단조 판금을 만들고, 판금으로 종말석 갑옷을 조립하세요.",
           "필요한 모루 등급은 판금 위에서 R을 눌러 JEI로 확인할 수 있습니다. 종말석 갑옷은 다음 단계인 영원석 갑옷의 바탕이 됩니다."],
          ["item:betterend:terminite_ingot*8", "adv:betterend:terminite_armor"],
          ["xp:15", "item:lightmanscurrency:coin_gold*5"],
          deps=["smelter"]),

        Q("aeternium", 8, 0, "영원석 갑옷", "영원석 단조 판금 갑옷",
          ["&e영원석 주괴&r는 엔드 돌 용광로에서 종말석 주괴와 네더라이트 주괴를 합쳐 만드는, 이 팩 엔드의 최고급 금속입니다.",
           "영원석 단조 판금을 만들려면 높은 등급의 모루와 네더라이트 이상의 망치가 필요하니, 모루를 해루석에서 종말석, 영원석 순서로 업그레이드하세요.",
           "판금 강화 대장장이 형판으로 종말석 갑옷에 영원석 단조 판금을 더하면 영원석 갑옷이 되며, 네 부위를 모두 갖춰야 완료됩니다.",
           "형판은 BetterEnd의 엔드 마을 상자에서 찾을 수 있고, 다이아몬드와 철 주괴로 복제할 수 있습니다."],
          ["adv:betterend:aeternium_armor"],
          ["xp:45", "item:lightmanscurrency:coin_diamond*1", "choice:gear_choice"],
          deps=["terminite"], shape="gear", size=2.0),

        Q("outer", 4, -1.5, "바깥 섬 여행", "엔드 관문 너머의 바깥 섬",
          ["드래곤을 쓰러뜨리면 바깥 섬으로 건너가는 &b관문&r이 생깁니다.",
           "거대 호수, 수정 산맥, 그늘 숲, 우산 정글처럼 BetterEnd가 더한 생물군계가 끝없이 펼쳐져 있습니다.",
           "섬 사이가 멀고 아래는 공허이니 다리용 블록을 넉넉히 챙기고, 웨이스톤으로 귀환 지점을 만들어 두세요."],
          ["biome:betterend:megalake", "biome:betterend:crystal_mountains",
           "biome:betterend:shadow_forest", "biome:betterend:umbrella_jungle"],
          ["xp:12", "table:crate_3"],
          deps=["dragon"], optional=True),

        Q("ruins", 6, -3, "엔드 유적", "엔드 마을과 성채",
          ["바깥 섬에는 BetterEnd의 &b엔드 마을&r과 Moog's End Structures의 성채, 운석, 첨탑, 거대한 비행선 같은 유적이 흩어져 있습니다.",
           "엔드 마을의 상자에서는 영원석 장비에 필요한 대장장이 형판이 나오니 꼭 들러 보세요.",
           "Phantom Citadel은 탐험가의 나침반으로 찾을 수 있으니 들어가 보고, 상자가 보이면 빠짐없이 열어 보세요."],
          ["adv:betterend:village", "struct:mes:phantom_citadel"],
          ["xp:12", "item:lightmanscurrency:coin_gold*4"],
          deps=["outer"], optional=True),

        Q("eternal", 6, -1.5, "영원한 차원문", "주입 의식과 영원한 수정",
          ["&e주입 받침대&r를 가운데 두고 여덟 방향에 받침대를 놓아 재료를 올리면, BetterEnd의 주입 의식으로 특별한 아이템을 만들 수 있습니다(JEI의 주입 의식 탭 참고).",
           "엔드 수정에 오로라 수정 조각과 엔더 조각을 주입하면 영원한 수정이 됩니다.",
           "바깥 섬 어딘가의 영원한 차원문 유적을 찾아 영원한 받침대에 영원한 수정을 올리면, 차원문이 활성화됩니다."],
          ["adv:betterend:infusion_finished", "adv:betterend:portal_on"],
          ["xp:20", "item:lightmanscurrency:coin_emerald*1"],
          deps=["outer"], optional=True),

        Q("elytra", 4, 1.5, "겉날개", "엔드 배의 겉날개",
          ["바깥 섬의 엔드 도시 옆에 떠 있는 엔드 배에는 &e겉날개&r가 걸려 있습니다.",
           "셜커의 공격에 떠오르지 않도록 조심하며 배에 올라 겉날개를 챙기고, 폭죽으로 속도를 붙여 1km를 날아 보세요.",
           "나중에 영원석 주괴로 겉날개를 더 튼튼한 장갑 겉날개로 강화할 수도 있습니다."],
          ["item:minecraft:elytra*1", "stat:minecraft:aviate_one_cm*100000"],
          ["xp:15", "item:minecraft:firework_rocket*32"],
          deps=["dragon"], optional=True),
    ])

CHAPTERS = [BELOW, TWILIGHT, AETHER, BUMBLE, END]
