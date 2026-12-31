# -*- coding: utf-8 -*-
"""Book K: 관문 도전 (power, Gateways to Eternity + Apotheosis tiered gates) / 서버 공동 프로젝트 (year, party hand-ins)"""
from dsl import Q, chapter

DAY = 86400
GOLD = "lightmanscurrency:coin_gold"
EMER = "lightmanscurrency:coin_emerald"
DIAM = "lightmanscurrency:coin_diamond"

# ---------------------------------------------------------------------------
# 관문 도전
# Verified in GatewaysToEternity-1.21.1-5.1.0 / Apotheosis-1.21.1-8.9.0 data:
#  - players within leash range of the gate when it closes all get stat gateways:gates_defeated
#    and the gateways:finish_gateway trigger (so apotheosis:gateways/* advancements are shared)
#  - apotheosis tiered gates open only when the opener's world tier EQUALS the gate tier
#  - endless gates have no last wave; rewards drop as they are earned
# ---------------------------------------------------------------------------
gateways = chapter(
    "gateways", "22. 관문 도전", "power", "gateways:gate_pearl",
    ["관문 진주로 여는 웨이브 전투를 다룹니다. 기본 관문으로 손을 풀고, 세계 티어에 맞춘 어포틱 관문을 차례로 넘습니다.",
     "관문이 닫힐 때 근처에 있던 사람은 모두 완료로 인정됩니다. 아래쪽과 위쪽의 도전 퀘스트는 며칠마다 다시 받을 수 있습니다."],
    [
        # ---------------- spine ----------------
        Q("intro", 0, 0, "관문 도장", "웨이브 전투의 기본",
          ["'보스 사다리' 장에서 만든 &e관문 진주&r를 넓고 평평한 땅에 우클릭하면 관문이 열리고, 웨이브마다 정해진 몹이 쏟아져 나옵니다. 마지막 웨이브까지 모두 처치하면 관문이 닫히며 보상을 내놓습니다.",
           "웨이브마다 제한 시간이 있고, 몹이 관문에서 너무 멀리 벗어나도 번개와 함께 실패합니다. 진주의 툴팁에 웨이브 구성, 보상, 실패 패널티가 나오니 열기 전에 읽어 보세요.",
           "관문이 닫힐 때 근처에 서 있던 사람은 모두 기록이 오르니, 친구와 함께 싸우면 같이 완료됩니다. 처음에는 슬라임이나 블레이즈 관문처럼 몹 한 종류만 나오는 관문으로 시작하세요."],
          ["stat:gateways:gates_defeated*1"],
          ["xp:10", "item:apotheosis:gem_dust*8"],
          deps=["boss:gate"], shape="hexagon", size=1.5),

        Q("basic10", 2, 0, "관문 열 판", "기본 관문 일곱 가지",
          ["기본 관문 진주는 JEI에서 관문 진주를 R로 보면 모두 나옵니다. 슬라임(레드스톤, 버섯, 물병), 엔더맨(자수정, 엔더 진주, 엔더의 눈), 블레이즈(블레이즈 막대, 네더 벽돌) 관문은 몹 한 종류만 나오는 연습용이고, 깨면 그 몹의 전리품을 잔뜩 줍니다.",
           "에메랄드 산림의 관문(꽃 8개, 엔더의 눈)은 좀비와 거미를 막아 내면 작물과 묘목을 주고 마지막에 가축을 불러냅니다. &c실패하면 불붙는 폭발이 일어나니&r 집과 밭에서 떨어진 곳에서 여세요.",
           "관문을 열 번 깨면 완료됩니다. 다음 단계부터는 세계 티어에 맞춘 어포틱 관문입니다."],
          ["stat:gateways:gates_defeated*10"],
          ["xp:12", "item:apotheosis:sigil_of_socketing*1", "table:crate_3"],
          deps=["intro"]),

        Q("frontier", 4, 0, "개척지의 관문", "세계 티어가 개척지일 때만",
          ["&bApotheosis&r의 관문 진주 네 가지는 세계 티어와 짝을 이룹니다. '첫번째 개척지의 게이트' 진주는 거미 눈 2, 철 주괴 1, 뼈 2, 엔더 진주 1, 썩은 살점 3으로 만들며, &e여는 사람의 세계 티어가 정확히 개척지&r일 때만 열립니다.",
           "티어는 '장비와 성장' 장에서 열고 CTRL+T 화면에서 바꿉니다. 높은 티어로 올라간 뒤에도 티어를 내리면 낮은 관문을 다시 열 수 있습니다.",
           "좀비와 스켈레톤 웨이브 뒤 마지막 웨이브에 어포틱 침략자 둘이 섞여 나옵니다. 이 관문부터는 목숨 규칙이 있어 여러 번 쓰러지면 관문이 무너집니다. 깨면 접사 장비 3개, 보석 5개, 소켓의 인장 2개를 줍니다."],
          ["adv:apotheosis:gateways/frontier"],
          ["xp:12", "table:crate_3", "skill:combat*1"],
          deps=["basic10"]),

        Q("ascent", 6, 0, "오르막의 관문", "세계 티어가 오르막일 때만",
          ["'햇볕이 내리쬐는 오르막의 게이트' 진주는 금 주괴 2, &e빛나는 수정 파편&r 3, 엔더 진주 1, 보석 가루 3으로 만듭니다. 빛나는 수정 파편은 희귀 등급 접사 장비를 분해 작업대에서 부숴 얻습니다.",
           "마녀와 허스크, 스트레이로 시작해 북극곰과 늑대, 보그드, 팬텀을 거쳐 마지막에는 침략자 셋과 위더 스켈레톤 다섯이 나옵니다. &c뒤 웨이브의 몹은 방어력을 일부 무시하는 공격&r을 하니 회복 수단을 넉넉히 챙기세요.",
           "웨이브 몹은 아무것도 떨어뜨리지 않고, 보상은 관문이 닫힐 때 한꺼번에 나옵니다. 희귀 이상 접사 장비 3개, 보석 5개, 위더 스켈레톤 해골 3개가 들어 있습니다."],
          ["adv:apotheosis:gateways/ascent"],
          ["xp:18", "table:crate_3", "item:apotheosis:sigil_of_socketing*2"],
          deps=["frontier"]),

        Q("summit", 8, 0, "정상의 관문", "네더의 군단",
          ["'천둥치는 정상의 게이트' 진주는 블레이즈 가루 2, 가스트의 눈물 1, &e불가사의한 모래&r 2, 엔더의 눈 1, 보석 가루 3으로 만듭니다. 불가사의한 모래는 영웅 등급 장비를 분해해 얻고, 세계 티어가 정상일 때만 열립니다.",
           "가스트, 좀비화된 피글린, 위더 스켈레톤에 이어 난폭한 피글린이 무리로 나옵니다. 몹이 관문에서 최대 24칸 떨어진 곳에 나타나고 가스트는 하늘에 뜨니, 넓은 평지를 고르고 활이나 쇠뇌를 챙기세요.",
           "셋 이상의 파티를 권합니다. 영웅 이상 접사 장비 3개, 보석 5개, 네더라이트 강화 대장장이 형판 1개를 줍니다."],
          ["adv:apotheosis:gateways/summit"],
          ["xp:25", "table:crate_4", "item:apotheosis:sigil_of_enhancement*2"],
          deps=["ascent"]),

        Q("pinnacle", 10, 0, "정점의 관문", "마지막 어포틱 관문",
          ["'신적인 봉우리의 게이트' 진주는 사악의 인장 2, 워든 덩굴손 1, 주입된 드래곤의 숨결 2, 신이 벼려낸 진주 1, 보석 가루 3이 들어가는 가장 비싼 진주입니다.",
           "&e사악의 인장&r은 어포틱 침략자가 가끔 떨어뜨리고, 워든 덩굴손은 워든을 처치하면 나옵니다. 주입된 드래곤의 숨결은 수치가 아주 높은 마법 부여대에서 드래곤의 숨결을 주입해 만들고, 신이 벼려낸 진주는 신화 등급 장비를 분해해 얻습니다.",
           "환술사, 소환사, 벡스, 침략자 셋을 넘으면 마지막 웨이브에 정예 몹 하나가 나옵니다. &c세계 티어가 정점일 때만 열리며&r, 영웅 이상 장비를 갖춘 셋 이상의 파티를 권합니다.",
           "깨면 신화 접사 장비 5개, 완벽한 보석 10개, 신이 벼려낸 진주 64개와 함께 끝없는 침략자 관문 진주가 나옵니다."],
          ["adv:apotheosis:gateways/pinnacle"],
          ["xp:50", "choice:gear_choice", "table:crate_4", "item:handcrafted:evoker_trophy"],
          deps=["summit"], shape="gear", size=2.0),

        # ---------------- upper row: repeatable basic gates ----------------
        Q("nights_rep", 2, -1.5, "오버월드의 밤", "사흘마다 다시",
          ["'오버월드의 밤의 관문' 진주는 발광석 가루 2, 거미 눈 1, 화약 2, 엔더의 눈 1, 뼈 2, 썩은 살점 1로 만듭니다. 좀비, 스켈레톤, 거미, 크리퍼, 마녀가 네 웨이브에 걸쳐 몰려오고, 깨면 던전 상자 전리품을 10번 굴려 줍니다.",
           "처치 수는 관문 한 판에 나오는 좀비, 스켈레톤, 거미, 마녀 수에 맞췄습니다(좀비류, 스켈레톤류, 절지동물, 습격대 몬스터로 셉니다). 파티를 맺었다면 파티원 모두의 처치가 함께 쌓입니다. &c실패하면 실명에 걸리고 마녀 둘이 나옵니다.&r",
           "보상을 받으면 사흘 뒤에 다시 할 수 있습니다."],
          ["killtag:minecraft:zombies*24", "killtag:minecraft:skeletons*14", "killtag:minecraft:arthropod*5", "killtag:minecraft:raiders*3"],
          ["xp:8", "item:apotheosis:gem_dust*12", "table:crate_2"],
          deps=["basic10"], optional=True, repeat=3 * DAY),

        Q("fortress_rep", 4, -1.5, "지옥 요새의 관문", "닷새마다 다시",
          ["'지옥 요새의 관문' 진주는 썩은 살점 2, 위더 스켈레톤 해골 1, 금 블록 2, 엔더의 눈 1, 블레이즈 막대 3으로 만듭니다. 좀비화된 피글린, 위더 스켈레톤, 블레이즈가 몰려오고 마지막에는 난폭한 피글린이 섞입니다.",
           "깨면 네더 요새 상자 전리품을 10번 굴려 줍니다. &c실패하면 큰 폭발이 일어나고 블레이즈 둘이 나오니&r 주변에 아무것도 없는 곳에서 여세요.",
           "처치 수는 한 판에 나오는 위더 스켈레톤과 좀비화된 피글린 수에 맞췄고, 관문이 블레이즈 전리품으로 주는 &e블레이즈 막대&r 12개를 함께 납품합니다. 보상을 받으면 닷새 뒤에 다시 할 수 있습니다."],
          ["killtag:minecraft:skeletons*18", "killtag:minecraft:zombies*18", "give:minecraft:blaze_rod*12"],
          ["xp:12", "table:crate_3", "item:apotheosis:sigil_of_socketing*1"],
          deps=["basic10"], optional=True, repeat=5 * DAY),

        Q("endless_blaze", 6, -1.5, "끝없는 블레이즈", "버틸 수 있는 만큼",
          ["'끝없는 블레이즈 관문' 진주는 에메랄드 3, 블레이즈 막대 2, 블레이즈 관문 진주 1, 마그마 크림 3으로 만듭니다.",
           "끝없는 관문에는 마지막 웨이브가 없습니다. 세 웨이브마다 블레이즈가 3마리씩 늘고 제한 시간이 짧아지며, 웨이브를 넘길 때마다 블레이즈 전리품이 바로 나옵니다. 버티지 못하면 관문이 끝나지만 그때까지 받은 보상은 남고, 실패 패널티도 없습니다.",
           "열 웨이브쯤 버티면 블레이즈 막대가 넉넉히 쌓이니 그중 48개를 납품하세요. 일주일에 한 번 다시 할 수 있습니다."],
          ["give:minecraft:blaze_rod*48"],
          ["xp:15", "table:crate_3", "item:apotheosis:gem_dust*16"],
          deps=["fortress_rep"], optional=True, repeat=7 * DAY),

        Q("supremacy", 10, -1.5, "우월의 인장", "백 번째 웨이브",
          ["정점의 관문 보상으로 나오는 '어포틱 침략자의 끝없는 게이트' 진주는 침략자 웨이브가 끝없이 이어지는 관문을 엽니다. 웨이브마다 신화 접사 장비와 완벽한 보석이 나오고, 세 웨이브마다 적이 강해지는 대신 신이 벼려낸 진주와 보석 가루가 더 붙습니다.",
           "&e100번째 웨이브&r에 도달하면 접사 장비의 모든 접사를 한꺼번에 끌어올리는 &e우월의 인장&r을 줍니다. 이 서버에서 가장 긴 파티 도전이니 교대로 쉬면서 버틸 사람을 모으세요.",
           "목숨 규칙이 있어 쓰러지는 횟수가 쌓이면 관문이 끝납니다."],
          ["adv:apotheosis:gateways/sigil_of_supremacy"],
          ["xp:50", "table:crate_4", "item:minecraft:nether_star*1"],
          deps=["pinnacle"], optional=True),

        # ---------------- lower row: milestones and tiered repeats ----------------
        Q("gates30", 2, 1.5, "관문 서른 판", "관문 단골",
          ["관문을 서른 번 깨세요. 기본 관문과 어포틱 관문이 모두 셉니다.",
           "같은 진주라도 파티가 커지면 훨씬 빨리 끝납니다. 관문을 여는 사람을 번갈아 정해 진주 재료 부담을 나누면 오래 즐길 수 있습니다."],
          ["stat:gateways:gates_defeated*30"],
          ["xp:15", "table:crate_3", "item:handcrafted:blaze_trophy"],
          deps=["basic10"], optional=True),

        Q("gates100", 2, 3, "관문 백 판", "관문의 터줏대감",
          ["관문을 백 번 깨세요. 몇 달에 걸쳐 채우는 기록입니다.",
           "보상으로 받는 향상의 인장은 증강 작업대에서 접사 하나의 수치를 다시 굴릴 때 씁니다."],
          ["stat:gateways:gates_defeated*100"],
          ["xp:30", "table:crate_4", "item:apotheosis:sigil_of_enhancement*2"],
          deps=["gates30"], optional=True),

        Q("gates300", 2, 4.5, "관문 삼백 판", "관문 기록의 마지막 단계",
          ["관문을 삼백 번 깨세요. 관문 기록의 마지막 단계입니다.",
           "관문이 닫힐 때 근처에 있던 사람은 모두 기록이 오르니, 정기적으로 모여 관문을 여는 날을 정해 두면 함께 채울 수 있습니다."],
          ["stat:gateways:gates_defeated*300"],
          ["xp:40", "table:crate_4", "item:apotheosis:sigil_of_enhancement*3", "item:handcrafted:evoker_trophy*1"],
          deps=["gates100"], optional=True),

        Q("ascent_rep", 6, 1.5, "오르막 재도전", "닷새마다 다시",
          ["오르막의 관문을 다시 깨는 도전입니다. 스켈레톤류 9마리(스트레이, 보그드, 위더 스켈레톤)와 허스크 3마리는 한 판에 나오는 수이고, 관문 보상으로 나오는 빛나는 수정 파편 12개 중 8개를 납품합니다. 남은 파편으로 다음 진주를 만들 수 있습니다.",
           "어포틱 관문은 여는 사람의 세계 티어가 맞아야 하니, 티어를 올린 뒤라면 CTRL+T로 잠시 내려서 여세요. 파티원 모두의 처치가 함께 쌓이고, 닷새 뒤에 다시 할 수 있습니다."],
          ["killtag:minecraft:skeletons*9", "killtag:minecraft:zombies*3", "give:apotheosis:luminous_crystal_shard*8"],
          ["xp:15", "table:crate_3", "item:apotheosis:sigil_of_socketing*1"],
          deps=["ascent"], optional=True, repeat=5 * DAY),

        Q("summit_rep", 8, 1.5, "정상 재도전", "일주일마다 다시",
          ["정상의 관문을 다시 깨는 도전입니다. 스켈레톤류 4마리와 좀비화된 피글린 3마리를 처치하고, 관문 보상으로 나오는 불가사의한 모래 24개 중 16개를 납품하세요. 남은 모래로 다음 진주를 만들 수 있습니다.",
           "난폭한 피글린은 도끼로 강하게 치니 방패를 들고, 가스트는 활로 먼저 떨어뜨리세요. 일주일에 한 번 다시 할 수 있습니다."],
          ["killtag:minecraft:skeletons*4", "killtag:minecraft:zombies*3", "give:apotheosis:arcane_sands*16"],
          ["xp:20", "table:crate_4", "item:apotheosis:sigil_of_rebirth*2"],
          deps=["summit"], optional=True, repeat=7 * DAY),

        Q("frontier_rep", 4, 1.5, "개척지 재도전", "사흘마다 다시",
          ["개척지의 관문을 다시 깨는 도전입니다. 좀비 9마리와 스켈레톤 6마리는 한 판에 나오는 수이고, 관문 보상으로 나오는 &e빛바랜 원단&r 8개 중 6개를 납품합니다.",
           "진주 재료가 철 주괴, 엔더 진주와 흔한 몹 전리품뿐이라 어포틱 관문 중 가장 가볍게 열 수 있습니다. 세계 티어를 올린 뒤라면 CTRL+T로 개척지까지 내려서 여세요.",
           "인출의 인장은 장비에 박은 보석을 빼낼 때 씁니다."],
          ["killtag:minecraft:zombies*9", "killtag:minecraft:skeletons*6", "give:apotheosis:timeworn_fabric*6"],
          ["xp:8", "table:crate_2", "item:apotheosis:sigil_of_withdrawal*2"],
          deps=["frontier"], optional=True, repeat=3 * DAY),

        Q("pinnacle_rep", 10, 3, "정점 재도전", "일주일마다 다시",
          ["정점의 관문을 다시 깨는 도전입니다. 둘째 웨이브의 환술사 둘과 소환사 둘(습격대 몬스터 4마리)을 처치하고, 관문 보상으로 나오는 &e신이 벼려낸 진주&r 64개 중 40개를 납품하세요.",
           "소환사는 벡스를 불러내고 환술사는 분신을 만드니 이 넷부터 처치하는 편이 낫습니다. 세계 티어가 정점일 때만 열리고, 셋 이상이 함께 여는 것을 권합니다.",
           "보상인 &e사악의 인장&r은 다음 진주에 들어가는 두 개 중 하나로 쓸 수 있습니다."],
          ["killtag:minecraft:raiders*4", "give:apotheosis:godforged_pearl*40"],
          ["xp:25", "table:crate_4", "item:apotheosis:sigil_of_malice*1"],
          deps=["pinnacle"], optional=True, repeat=7 * DAY),
    ])

# ---------------------------------------------------------------------------
# 서버 공동 프로젝트
# give: tasks accumulate in team data, so a party fills one bar together.
# ---------------------------------------------------------------------------
projects = chapter(
    "projects", "25. 서버 공동 프로젝트", "year", "supplementaries:statue",
    ["여럿이 몇 주에 걸쳐 채우는 큰 납품 목표입니다. 기념비, 철도, 곡창, 등대, 하늘 항구를 함께 세우고, 사흘, 일주일, 30일마다 다시 받는 의뢰도 있습니다.",
     "납품한 물건은 사라지고, 파티를 맺으면 진행이 파티 단위로 함께 쌓입니다."],
    [
        Q("info", 0, 0, "공동 프로젝트 안내", "파티로 함께 채우는 장",
          ["이 장은 혼자 채우기에는 벅찬 큰 납품 목표들입니다. 퀘스트 진행은 FTB 팀 단위로 기록되므로, &a파티를 맺으면 진행을 함께 채웁니다&r. 파티원 누구든 납품하면 같은 진행 막대가 차오릅니다.",
           "파티는 인벤토리 화면의 &e내 팀(My Team)&r 버튼에서 만들고 친구를 초대합니다. Open Parties and Claims의 파티(땅 공유)와는 별개이고, 모든 장의 진행에 적용되니 함께 놀 친구와 맺으세요.",
           "납품한 물건은 사라집니다. 가진 만큼 여러 번에 나눠 내도 되고, 보상은 완료된 뒤 파티원 각자가 받습니다.",
           "퀘스트는 실제 건물을 확인하지 못하고 납품으로 완료됩니다. 지을 자리와 모양은 친구들끼리 정하세요."],
          ["check"], ["xpp:100"],
          shape="hexagon", size=1.5),

        # ---------------- spine: server monument ----------------
        Q("found", 2, 0, "기념비 터", "돌과 벽돌 이천 개",
          ["스폰이나 웨이스톤 광장처럼 모두가 오가는 곳에 서버 기념비 자리를 정하세요. 첫 단계는 터를 다지는 데 들어갈 석재 벽돌 1536개와 매끄러운 돌 512개입니다.",
           "손으로 굽기에는 많은 양이니, 크리에이트 공방에서 배운 자동 채석과 선풍기 제련을 돌리면 훨씬 빠릅니다. 보상으로 받는 건축 블록 묶음은 실제 기념비를 짓는 데 쓰세요."],
          ["give:minecraft:stone_bricks*1536", "give:minecraft:smooth_stone*512"],
          ["xp:15", "choice:build_choice", f"item:{GOLD}*5"],
          deps=["info"]),

        Q("pillar", 4, 0, "기둥과 장식", "석영, 금, 랜턴",
          ["기념비의 기둥과 장식에 들어갈 석영 블록 256개, 금 블록 16개, 랜턴 64개를 납품하세요.",
           "석영은 네더에서 캐 오고, 금 블록은 금 주괴 144개가 들어갑니다. 금 코인으로는 바꿀 수 없으니 광산과 피글린 교역으로 모으세요. 이 단계를 마치면 등대 프로젝트도 열립니다."],
          ["give:minecraft:quartz_block*256", "give:minecraft:gold_block*16", "give:minecraft:lantern*64"],
          ["xp:20", "table:crate_3", "item:supplementaries:wind_vane*1"],
          deps=["found"]),

        Q("land", 6, 0, "땅과 바다의 증표", "와인, 달의 물고기, 콜로니 요리",
          ["기념비 아래 저장고에 넣을 물건입니다. 레드 와인 12병과 아이스 와인 4병, 바다에서 낚은 &e화성앵무조개&r 1마리, 콜로니의 스테이크 정식 8개를 납품하세요.",
           "와인은 '시골 장인' 장의 에이징 배럴에서, 화성앵무조개는 하현망이나 상현망이 뜬 날 바다 낚시에서 나옵니다('도감' 장의 달의 물고기 참고). 스테이크 정식은 플레이어가 만들 수 없고, 콜로니의 Chef's Kitchen이 4단계가 되면 요리사가 만듭니다.",
           "한 사람이 다 하기보다 농사, 낚시, 콜로니를 맡은 친구가 나눠 내는 단계입니다."],
          ["give:vinery:red_wine*12", "give:vinery:eiswein*4", "give:tide:marstilus*1", "give:minecolonies:steak_dinner*8"],
          ["xp:25", "table:crate_4", f"item:{EMER}*2"],
          deps=["pillar"]),

        Q("war", 8, 0, "전장의 증표", "용과 대격변의 전리품",
          ["보스와 던전에서 얻는 재료입니다. 파이어 드래곤 스틸 주괴 2개, 이그니티움 주괴 4개, 커스뮴 주괴 2개, 네더의 별 1개를 납품하세요.",
           "드래곤 스틸은 '용의 시대' 장의 화염의 드래곤 용광로에서, 이그니티움 주괴는 이그니스, 커스뮴 주괴는 말레딕투스에게서 나옵니다. 네더의 별은 위더를 처치하면 떨어집니다. 보스 위치와 공략은 '보스 사다리' 장을 보세요.",
           "&c보스전에서 죽으면 경험치와 동전 일부를 잃으니&r 파티로 가고, 전리품은 이 퀘스트에 낼 몫부터 따로 챙겨 두세요."],
          ["give:iceandfire:dragonsteel_fire_ingot*2", "give:cataclysm:ignitium_ingot*4",
           "give:cataclysm:cursium_ingot*2", "give:minecraft:nether_star*1"],
          ["xp:30", "table:crate_4", "item:apotheosis:sigil_of_enhancement*2"],
          deps=["land"]),

        Q("unveil", 10, 0, "기념비 제막", "꼭대기에 신호기",
          ["마지막으로 다이아몬드 블록 8개와 네더라이트 주괴 4개를 납품하고, 기념비 꼭대기에 &e신호기&r를 올린 뒤 5초 동안 바라보세요.",
           "신호기 빛줄기는 멀리서도 보여서 기념비가 서버의 이정표가 됩니다. 참여한 친구들의 이름을 표지판이나 조각상으로 남겨 두면 나중에 들어온 사람도 누가 지었는지 알 수 있습니다.",
           "이 장에서 가장 큰 보상입니다. 다이아몬드 코인은 서버에서 가장 큰 단위의 돈입니다."],
          ["give:minecraft:diamond_block*8", "give:minecraft:netherite_ingot*4", "obs:block:minecraft:beacon@100"],
          ["xp:50", f"item:{DIAM}*1", "choice:gear_choice", "item:supplementaries:statue*1"],
          deps=["war"], shape="gear", size=2.0),

        # ---------------- monthly repeat ----------------
        Q("monthly", 0, 1.5, "정기 보급", "30일마다 다시",
          ["30일마다 다시 받을 수 있는 공동 납품입니다. 철 블록 64개, 황동 주괴 128개, 쌀 512개, 에메랄드 64개를 납품하세요.",
           "광산, Create 공방, 논밭, 주민 교역에서 나오는 물건이라 여럿이 나눠 내기 좋습니다. 파티를 맺었다면 파티원 누구든 낸 물건이 같은 진행에 쌓이고, 보상은 완료된 뒤 파티원 각자가 받습니다.",
           "극복의 증표 4개는 여신상에서 생명의 그릇이나 스태미나의 그릇 하나로 바꿀 수 있습니다."],
          ["give:minecraft:iron_block*64", "give:create:brass_ingot*128", "give:farmersdelight:rice*512", "give:minecraft:emerald*64"],
          ["xp:30", "table:crate_4", "item:paraglider:spirit_orb*4", "item:apotheosis:sigil_of_enhancement*1"],
          deps=["info"], repeat=30 * DAY, shape="hexagon", size=1.25),

        # ---------------- upper row: rail network ----------------
        Q("rail1", 2, -1.5, "첫 노선", "두 기지를 잇는 선로",
          ["서버 철도의 첫 단계입니다. 기차 선로 128개와 기차 정거장 2개를 납품하세요.",
           "선로와 정거장 만드는 법은 '철길과 하늘길' 장에서 배웁니다. 선로는 순차 조립으로 만들어지니 조립 라인을 하나 돌려 두면 다음 단계가 편해집니다.",
           "실제 노선은 가장 많이 오가는 두 곳, 예를 들어 스폰과 시장 거리를 잇는 것부터 시작하세요."],
          ["give:create:track*128", "give:create:track_station*2"],
          ["xp:12", "table:crate_3", f"item:{GOLD}*4"],
          deps=["info"], optional=True),

        Q("rail2", 4, -1.5, "환승역", "신호기와 여러 정거장",
          ["노선이 둘 이상 만나는 환승역 단계입니다. 기차 선로 384개, 기차 정거장 4개, 기차 신호기 16개를 납품하세요.",
           "한 선로를 여러 기차가 쓰려면 신호기로 구간을 나눠야 충돌하지 않습니다. 배치 방법은 신호기 위에서 W(Ponder)로 확인하세요."],
          ["give:create:track*384", "give:create:track_station*4", "give:create:track_signal*16"],
          ["xp:20", "table:crate_3", "item:supplementaries:globe*1"],
          deps=["rail1"], optional=True),

        Q("rail3", 6, -1.5, "대륙 철도", "멀리 있는 구조물까지",
          ["마지막 단계는 기차 선로 768개, 기차 감지기 8개, 기차 조종기 2개입니다.",
           "철도를 멀리 뻗어 두면 먼 탐험지 근처까지 기차로 갈 수 있습니다. 기차 감지기로 역에 기차가 들어왔는지 알 수 있습니다."],
          ["give:create:track*768", "give:create:track_observer*8", "give:create:controls*2"],
          ["xp:30", "table:crate_4", f"item:{EMER}*3"],
          deps=["rail2"], optional=True),

        # ---------------- lower row: farm and lighthouse ----------------
        Q("granary", 2, 1.5, "공동 곡창", "밀, 당근, 감자",
          ["서버 곡창을 채웁니다. 밀 1024개, 당근 512개, 감자 512개를 납품하세요.",
           "큰 밭과 Create 수확기, 콜로니 농부가 있으면 몇 주 안에 채울 수 있습니다. 보상으로 받는 씨앗과 묘목으로 밭을 더 넓히세요."],
          ["give:minecraft:wheat*1024", "give:minecraft:carrot*512", "give:minecraft:potato*512"],
          ["xp:12", "choice:farm_choice", f"item:{GOLD}*4"],
          deps=["info"], optional=True),

        Q("ranch", 4, 1.5, "공동 목장", "양털, 가죽, 달걀",
          ["곡창 옆에 목장을 꾸립니다. 하얀색 양털 256개, 가죽 128개, 달걀 256개를 납품하세요.",
           "양은 털을 깎아도 다시 자라고, 소는 번식시켜 무리를 키운 뒤 일부만 잡으면 됩니다. 달걀은 닭을 우리 안에 모아 두고 호퍼로 받으면 저절로 쌓입니다."],
          ["give:minecraft:white_wool*256", "give:minecraft:leather*128", "give:minecraft:egg*256"],
          ["xp:20", "table:food_box", "table:crate_3"],
          deps=["granary"], optional=True),

        Q("lighthouse", 6, 1.5, "바닷가 등대", "흰 줄과 붉은 줄",
          ["가까운 해안에 서버 등대를 세웁니다. 하얀색 콘크리트 384개, 빨간색 콘크리트 192개, 바다 랜턴 32개를 납품하세요.",
           "바다 랜턴은 해저 신전의 프리즈머린 조각과 수정으로 만듭니다. 등대가 서면 밤바다에서 보급선이나 배로 돌아올 때 길잡이가 됩니다.",
           "보상인 신호기는 등대 꼭대기에 올리기 좋습니다."],
          ["give:minecraft:white_concrete*384", "give:minecraft:red_concrete*192", "give:minecraft:sea_lantern*32"],
          ["xp:20", "item:minecraft:beacon*1", "table:crate_3"],
          deps=["pillar"], optional=True),

        # ---------------- top row: sky harbor (2027-01) ----------------
        # Verified in create-aeronautics-bundled 1.3.3: levitite has no loot table (breaking it drops nothing), so it can
        # only be a reward, never a give: task. a_calculated_connection goes to players within 16 blocks of the docking.
        Q("sky1", 2, -3, "하늘 항구 터", "부두에 쓸 거더와 비계",
          ["비행선이 함께 쓸 항구를 세 단계로 짓는 프로젝트입니다. 첫 단계로 금속 거더 256개, 안산암 비계 256개, 로프 권양기 4개, 로프 연결기 8개를 납품하세요.",
           "거더는 철 판 3개와 안산암 합금 3개로 8개가 나오고, 비계는 &e안산암 합금&r을 석재 절단기에 넣으면 2개씩 나옵니다. 합금이 230개 가까이 들어가니 믹서로 미리 만들어 두세요.",
           "로프 권양기와 연결기는 배를 부두에 묶어 둘 때 쓰고, 보상인 기낭은 다음 단계 납품에 보탤 수 있습니다."],
          ["give:create:metal_girder*256", "give:create:andesite_scaffolding*256",
           "give:simulated:rope_winch*4", "give:simulated:rope_connector*8"],
          ["xp:12", "table:crate_3", "item:aeronautics:white_envelope*64"],
          deps=["info"], optional=True),

        Q("sky2", 4, -3, "도킹 부두", "도킹 연결기 한 쌍 맞물리기",
          ["배를 부두에 붙이는 단계입니다. 도킹 연결기 8개, 프로펠러 베어링 16개, 열기구 기낭 512개(양털 256개 분량)를 납품하고, 부두와 배에 단 &e도킹 연결기&r를 실제로 맞물려 보세요.",
           "연결기는 레드스톤 신호를 받으면 펼쳐지고, 펼쳐진 두 개가 가까이서 방향이 맞으면 서로 고정됩니다. 고정되는 순간 16칸 안에 있던 사람에게 완료가 인정됩니다.",
           "보상인 &e자석석&r을 항구에 놓고 나침반으로 우클릭한 뒤, 그 나침반을 배의 항법대에 넣으면 항구 쪽을 가리킵니다."],
          ["adv:simulated:a_calculated_connection", "give:simulated:docking_connector*8",
           "give:aeronautics:propeller_bearing*16", "give:aeronautics:white_envelope*512"],
          ["xp:20", "table:crate_3", "item:minecraft:lodestone*1"],
          deps=["sky1"], optional=True),

        Q("sky3", 6, -3, "비행선 정비소", "엔진, 자이로, 부양석 재료",
          ["항구의 마지막 단계입니다. 엔진 부품 16개, 자이로 기계장치 24개, 정밀 기계장치 16개와 부양석의 원료인 엔드 돌가루 1024개를 납품하세요.",
           "엔진 부품은 철 판을 톱과 압착기로 여덟 번 되풀이해 다듬는 순차 조립으로 만들고, 절반쯤은 다른 부스러기로 나옵니다. 엔드 돌가루는 엔드 돌을 분쇄 휠로 갈아 얻습니다.",
           "보상인 &e부양석&r 32개는 굳히는 과정 없이 바로 놓을 수 있습니다. &c한 번 놓으면 캐도 돌아오지 않으니&r 자리를 정한 뒤에 쓰세요."],
          ["give:simulated:engine_assembly*16", "give:simulated:gyroscopic_mechanism*24",
           "give:create:precision_mechanism*16", "give:aeronautics:end_stone_powder*1024"],
          ["xp:30", "table:crate_4", f"item:{EMER}*2", "item:aeronautics:levitite*32"],
          deps=["sky2"], optional=True),

        Q("parts", 4, -4.5, "비행선 부품", "일주일마다 다시",
          ["항구 창고에 부품을 채우는 의뢰입니다. 열기구 기낭 128개, 프로펠러 베어링 4개, 엔진 부품 4개를 납품하세요.",
           "기낭에는 양털과 막대기가 64개씩 들어가고, 베어링에는 황동 케이스와 철 판이 들어갑니다. 항구의 다음 단계에도 쓰는 부품이니 조립 라인을 만들어 두면 양쪽에 모두 쓸 수 있습니다.",
           "재탄생의 인장은 재단조 작업대에서 장비의 접사를 다시 뽑을 때 씁니다."],
          ["give:aeronautics:white_envelope*128", "give:aeronautics:propeller_bearing*4", "give:simulated:engine_assembly*4"],
          ["xp:15", "table:crate_3", "item:apotheosis:sigil_of_rebirth*4"],
          deps=["sky1"], optional=True, repeat=7 * DAY),

        # ---------------- repeatables open from the start ----------------
        Q("patrol", 0, -1.5, "하늘 순찰", "팬텀 막 6개, 사흘마다 다시",
          ["밤하늘의 &c팬텀&r을 처치해 팬텀 막 6개를 모아 납품하세요. 급강하할 때를 기다렸다가 치거나 활로 떨어뜨리면 됩니다.",
           "팬텀은 게임 시간으로 사흘(현실 시간 1시간) 넘게 자지 않은 사람을 노리고, 밤에 해수면보다 높고 하늘이 트인 곳에 나타납니다. 오래 자지 않을수록 자주 나오고, 침대에서 자면 처음부터 다시 셉니다.",
           "막은 플레이어가 처치해야 나오고 하나도 안 나올 때도 많으니 약탈이 붙은 무기를 쓰세요."],
          ["give:minecraft:phantom_membrane*6"],
          ["xp:8", "table:crate_2", "item:apotheosis:gem_dust*12"],
          deps=["info"], optional=True, repeat=3 * DAY),

        Q("arcana", 2, 3, "마법 재료 창고", "일주일마다 다시",
          ["함께 쓸 마법 재료를 모으는 의뢰입니다. 마나 보석 64개와 신비한 정수 24개를 납품하세요.",
           "&e마나 보석&r은 주입 챔버에 청금석이나 자수정 조각을 넣어 만들고, 챔버에서 두 칸 안에 마나가 든 마나 단지를 두면 훨씬 빨라집니다. &e신비한 정수&r는 이교도, 강령술사, 화염술사 같은 마법사 몹이 떨어뜨립니다.",
           "향상의 인장은 증강 작업대에서 접사 하나의 수치를 다시 굴릴 때 씁니다."],
          ["give:ars_nouveau:source_gem*64", "give:irons_spellbooks:arcane_essence*24"],
          ["xp:12", "table:magic_box", "item:apotheosis:sigil_of_enhancement*1", "item:apotheosis:gem_dust*12"],
          deps=["info"], optional=True, repeat=7 * DAY),
    ])

CHAPTERS = [gateways, projects]
