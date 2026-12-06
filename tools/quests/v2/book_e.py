# -*- coding: utf-8 -*-
"""Quest book v2, part E: group 'power' -> 17. 마법, 18. 장비와 성장"""
from dsl import Q, chapter

CU = "lightmanscurrency:coin_copper"
FE = "lightmanscurrency:coin_iron"
AU = "lightmanscurrency:coin_gold"
EM = "lightmanscurrency:coin_emerald"
DI = "lightmanscurrency:coin_diamond"

# ---------------------------------------------------------------------------
# 17. 마법  (Iron's Spells 'n Spellbooks = upper lane y=-1.5, Ars Nouveau = lower lane y=+1.5)
# Each lane ends in its own peak quest; the payoff "archmage" opens when EITHER peak is done.
# ---------------------------------------------------------------------------
MAGIC = chapter(
    "magic", "17. 마법", "power", "irons_spellbooks:gold_spell_book",
    ["두 마법 학파, Iron's Spells와 Ars Nouveau를 따라가는 장입니다.",
     "위쪽 길은 두루마리와 주문서, 아래쪽 길은 글리프와 마나입니다. 어느 한쪽 길만 끝까지 가도 장을 마칠 수 있습니다."],
    [
        Q("two_books", 0, 0, "책 두 권", "책 2권",
          ["이 서버에는 마법 모드가 둘 있습니다. &bIron's Spells&r는 두루마리로 주문을 모아 주문서에 새기는 방식이고, Ars Nouveau는 글리프를 조합해 나만의 주문을 설계하는 방식입니다.",
           "두 학파 모두 책 한 권에서 출발하니 책 두 권을 준비해 양쪽을 확인하세요. 위쪽 길이 Iron's Spells, 아래쪽 길이 Ars Nouveau이며, 둘 중 한쪽 길의 마지막 퀘스트만 완료해도 장의 목표가 열립니다."],
          ["item:minecraft:book*2"],
          ["xpp:80", "item:minecraft:lapis_lazuli*4"],
          shape="hexagon", size=1.5),

        # ---------------- Iron's Spells lane (y = -1.5) ----------------
        Q("inscription", 2, -1.5, "각인 테이블", "주문을 책에 옮겨 적는 책상",
          ["&e각인 테이블&r은 두루마리에 담긴 주문을 주문서에 새겨 넣는 작업대입니다. 책 1권, 나무 반 블록 3개, 나무 울타리 2개로 만듭니다.",
           "두루마리는 한 번 쓰면 사라지지만, 주문서에 새긴 주문은 마나가 있는 한 몇 번이고 쓸 수 있습니다. 다음 목표는 주문을 담을 첫 주문서입니다."],
          [], deps=["two_books"], live="1632B067CB2071A6",
          extra_rewards=["item:minecraft:paper*8"]),

        Q("first_book", 4, -1.5, "첫 주문서", "약한 일기",
          ["Iron's Spells의 첫 주문서는 &e약한 일기&r입니다. 구리 주괴 2개, 실 1개, 종이 6장으로 만듭니다.",
           "주문서는 장신구 창의 주문서 칸에 착용해 두고 씁니다. 주문 선택과 시전 키는 조작 설정에서 확인하세요. 칸이 적으니 상위 주문서를 만들 때까지 꼭 필요한 주문만 새기세요."],
          [], deps=["inscription"], live="0F1AC7AFE80E0734",
          extra_rewards=[f"item:{CU}*8"]),

        Q("essence", 4, -3, "신비한 정수", "재료 수집",
          ["&e신비한 정수&r는 Iron's Spells 제작에 두루 쓰이는 기본 재료입니다. 여러 구조물의 상자에 덤으로 들어 있고, 이교도나 강령술사 같은 마법사 몹도 떨어뜨립니다.",
           "수습생의 주문서, 방황하는 나침반, 신비한 주괴에 모두 들어가니 보이는 대로 모아 두세요. 바로 옆 퀘스트의 나침반이 첫 사용처입니다."],
          [], deps=["inscription"], live="21AC209B17991962", optional=True),

        Q("catacombs", 6, -3, "지하 묘지", "방황하는 나침반으로 위치 찾기",
          ["&e방황하는 나침반&r(신비한 정수 4개, 철 주괴 4개, 영혼 랜턴)은 가장 가까운 지하 묘지를 가리킵니다. 지하 묘지는 땅속 깊이 묻혀 있으니 바늘을 따라가다 아래로 파 내려가야 합니다.",
           "&c좁은 통로에 언데드와 스포너가 많으니&r 횃불과 음식을 넉넉히 챙기고, 가능하면 둘 이상 함께 가세요. 관과 항아리, 벽 속 상자에서 마법 재료와 잉크가 나옵니다."],
          ["item:irons_spellbooks:wayward_compass", "adv:irons_spellbooks:irons_spellbooks/enter_catacombs"],
          ["xp:6", "table:crate_2"],
          deps=["essence"], optional=True),

        Q("scroll_forge", 6, -1.5, "두루마리 대장간", "잉크와 종이로 두루마리 제작",
          ["주운 두루마리만으로는 원하는 주문을 고르기 어렵습니다. &e두루마리 대장간&r(윤나는 심층암 3개, 우는 흑요석 4개)에 잉크, 종이, 학파를 정하는 재료(블레이즈 막대는 화염, 엔더 진주는 엔더 등)를 넣으면 고른 주문의 두루마리를 직접 만들 수 있습니다.",
           "잉크 등급이 높을수록 높은 레벨의 두루마리가 나옵니다. 첫 잉크는 구조물 상자나 마법사 몹에게서 종종 나오며, 학파별 재료는 JEI에서 대장간을 U로 보면 확인할 수 있습니다."],
          ["adv:irons_spellbooks:irons_spellbooks/make_scroll_forge", "adv:irons_spellbooks:irons_spellbooks/ink_root"],
          ["xpp:250", "item:minecraft:leather*6", f"item:{FE}*3"],
          deps=["first_book"]),

        Q("tomes", 8, -1.5, "상위 주문서", "철제 책, 수습생의 주문서",
          ["주문서는 등급이 오를수록 새길 수 있는 칸이 늘어납니다. &e철제 책&r은 쇠사슬, 가죽, 종이로, &e수습생의 주문서&r는 금 주괴, 신비한 정수, 호글린이 떨어뜨리는 돼지 가죽으로 만듭니다.",
           "호글린은 네더의 진홍빛 숲에 사니 네더 원정 준비가 되면 도전하세요. 그 위로는 마법이 부여된 주문서(다이아몬드, 신비한 천, 돼지 가죽)와 고대의 서(네더라이트, 고대 도시의 망가진 책)가 기다립니다."],
          ["adv:irons_spellbooks:irons_spellbooks/spell_book_iron", "adv:irons_spellbooks:irons_spellbooks/spell_book_gold"],
          ["xp:5", f"item:{AU}*1", "table:magic_box"],
          deps=["scroll_forge"]),

        Q("cauldron", 10, -1.5, "연금술사 가마솥", "재의 정수 필요",
          ["&e연금술사 가마솥&r은 잉크 등급을 올리고, 남는 두루마리를 녹여 일정 확률로 같은 등급의 잉크로 되돌리고, 영약을 끓이는 장치입니다. 재료인 &e재의 정수&r는 네더의 고대 전장이나 성채에서 &c갑옷 더미를 부수면 깨어나는 고대 기사&r가 떨어뜨립니다.",
           "가마솥 아래에 불을 두어야 끓기 시작합니다. 잉크 4병을 붓고 일반 잉크에는 구리, 고급 잉크에는 철, 희귀 잉크에는 금 주괴를 넣으면 한 단계 위 잉크 1병이 됩니다."],
          [], deps=["tomes"], live="050FC505F0F471BA",
          extra_rewards=["item:minecraft:amethyst_shard*4"]),

        Q("mithril", 12, -3, "미스릴", "Y -38 아래의 광맥",
          ["&e미스릴 광석&r은 Y -38보다 깊은 곳에서만, 그것도 공기에 드러나지 않은 자리에만 생깁니다. 동굴 벽을 둘러보기보다 깊은 층에서 굴을 파며 찾는 편이 빠릅니다.",
           "&c네더라이트 곡괭이가 있어야 캘 수 있으니&r 먼저 네더라이트부터 준비하세요. 미스릴 원석을 용광로에 넣으면 미스릴 조각이 되고, 조각 4개로 미스릴 주괴를 만듭니다. 주괴는 다음 퀘스트의 강화 구슬 재료입니다."],
          ["item:irons_spellbooks:mithril_ingot"],
          ["xp:10", "item:irons_spellbooks:arcane_essence*8"],
          deps=["cauldron"], optional=True),

        Q("arcane_anvil", 14, -3, "신비한 모루", "장비 강화",
          ["&e신비한 모루&r(자수정 블록 3개, 다이아몬드, 모루, 윤나는 심층암 2개)는 Iron's Spells 장비를 키우는 곳입니다. 두루마리 레벨을 올리고, 강화 구슬로 갑옷과 주문서에 능력치를 더할 수 있습니다. 자세한 조합은 JEI에서 모루를 U로 확인하세요.",
           "빈 강화 구슬은 신비한 주괴 4개, 재의 정수 4개, 미스릴 주괴로 만들고, 룬 8개로 감싸 화염, 얼음, 마나 등 원하는 종류로 바꿉니다. 어느 능력치를 올릴지 친구들과 역할을 나눠 보세요."],
          ["adv:irons_spellbooks:irons_spellbooks/make_arcane_anvil", "item:irons_spellbooks:upgrade_orb"],
          ["xp:12", f"item:{AU}*4", "table:magic_box"],
          deps=["mithril"], optional=True),

        Q("iron_peak", 12, -1.5, "전설 잉크", "Iron's Spells 마지막 목표",
          ["가장 강한 주문은 &e전설 잉크&r로만 두루마리에 담을 수 있습니다. 연금술사 가마솥에 영웅 잉크 4병을 붓고 자수정 조각을 넣으면 전설 잉크 1병이 됩니다.",
           "한 단계마다 4병이 1병이 되니 아래 단계부터 쌓으면 양이 많이 듭니다. 마법 구조물의 보물 상자와 마법사 몹이 높은 등급 잉크를 주고, 남는 희귀 두루마리와 영웅 두루마리를 녹여 보태는 것이 지름길입니다.",
           "전설 잉크로 두루마리 대장간에서 최상위 주문을 찍어 내고, 신비한 모루로 레벨을 더 끌어올리세요."],
          ["adv:irons_spellbooks:irons_spellbooks/ink_legendary"],
          ["xp:25", f"item:{EM}*2", "table:crate_3"],
          deps=["cauldron"]),

        # ---------------- Ars Nouveau lane (y = +1.5) ----------------
        Q("notebook", 2, 1.5, "낡은 공책", "Ars Nouveau의 안내서",
          ["&e낡은 공책&r(책 + 청금석)은 Ars Nouveau의 안내서입니다. 글리프, 장치, 의식, 마법 생물이 모두 정리되어 있으니 막히면 이 책부터 펼쳐 보세요.",
           "Ars의 장치는 대부분 아크우드로 만듭니다. 아크우드 나무는 어느 바이옴에서나 드물게 자라고, 색색의 나무가 가득한 아크우드 숲도 있으니 탐험 중에 눈여겨보세요."],
          ["item:ars_nouveau:worn_notebook"],
          ["xpp:60", "item:minecraft:iron_ingot*4"],
          deps=["two_books"]),

        Q("novice_book", 4, 1.5, "견습생의 마도서", "형태, 효과, 보강 순서대로",
          ["&e견습생의 마도서&r는 책(또는 낡은 공책)에 철 삽, 곡괭이, 도끼, 검을 하나씩 합쳐 만듭니다. Ars의 주문은 '형태(어떻게 닿는가) → 효과(무엇을 하는가) → 보강(얼마나 세게, 넓게)' 순서로 글리프를 늘어놓아 짭니다.",
           "새 글리프는 필기 작업대(아크우드 반 블록, 금 조각, 아크우드 원목)에 마도서를 대고 고른 뒤, 재료와 경험치를 바쳐 배웁니다. &c죽으면 경험치 레벨의 절반이 사라지니&r 레벨이 모이는 대로 글리프에 바로 쓰세요."],
          ["adv:ars_nouveau:novice_spell_book", "item:ars_nouveau:scribes_table"],
          ["xpp:200", "item:minecraft:gold_ingot*2", "item:minecraft:lapis_lazuli*8"],
          deps=["notebook"]),

        Q("source", 6, 1.5, "마나 준비", "마나 보석과 마나 단지",
          ["Ars의 장치와 의식은 마나를 먹고 돌아갑니다. &e주입 챔버&r(아크우드 판자 + 금 주괴)에 청금석이나 자수정 조각을 넣으면 마나 보석이 되는데, 처음에는 챔버가 스스로 천천히 마나를 모으니 기다리기만 하면 됩니다.",
           "보석이 모이면 마나 단지를 놓고 마나링크로 채우세요. 화산성 마나링크는 태울 것(아크우드면 더 많이)을, 농작물 마나링크는 주변 작물과 나무의 성장을, 생명의 마나링크는 동물 번식과 몹의 죽음을 마나로 바꿉니다."],
          ["item:ars_nouveau:imbuement_chamber", "item:ars_nouveau:source_gem*4",
           "item:ars_nouveau:source_jar", "item:ars_nouveau:volcanic_sourcelink"],
          ["xp:5", "item:ars_nouveau:source_gem*4", f"item:{FE}*4"],
          deps=["novice_book"]),

        Q("apparatus", 8, 1.5, "마법 부여 장치", "아케인 받침대와 아케인 코어",
          ["&e마법 부여 장치&r는 Ars의 고급 제작대입니다. 장치 아래에 아케인 코어를 받치고, 3칸 안에 아케인 받침대를 둘러 재료를 올린 뒤, 가운데 재료를 들고 장치를 우클릭하면 제작됩니다. 마나가 드는 제작은 근처 마나 단지에서 끌어 씁니다.",
           "별다람쥐 부적, 도미니언 완드 같은 많은 물건이 여기서 나오니 받침대는 넉넉히 만들어 두세요. 코어와 받침대에 들어가는 마나 돌은 돌 8개와 마나 보석 1개로 만듭니다."],
          ["item:ars_nouveau:enchanting_apparatus", "item:ars_nouveau:arcane_core", "item:ars_nouveau:arcane_pedestal*2"],
          ["xp:6", "item:minecraft:gold_ingot*4", f"item:{AU}*1"],
          deps=["source"]),

        Q("helpers", 8, 3, "별다람쥐 부적", "숲에서 별다람쥐 찾기",
          ["숲에서 &e별다람쥐&r를 보면 금 조각을 손에 들고 다가간 뒤 바닥에 던져 주세요. 금 조각을 주워 간 별다람쥐는 별다람쥐 조각을 남기고, 이를 마법 부여 장치에서 금 주괴 4개와 합치면 부적이 됩니다. 부른 별다람쥐는 상자 사이로 물건을 날라 줍니다.",
           "윌스프링은 주변 자연을 가꾸며 나무와 작물을 만들어 내고, 드리그미는 몹을 죽이지 않고 전리품을 모으며, 윅시는 제작과 물약 양조를 대신하고, 자수정 골렘은 싹트는 자수정을 돌봅니다."],
          ["item:ars_nouveau:starbuncle_charm"],
          ["table:magic_box", f"item:{AU}*1"],
          deps=["apparatus"], optional=True),

        Q("mage_book", 10, 1.5, "마법사의 마도서", "2단계 글리프",
          ["견습생의 마도서로는 1단계 글리프만 쓸 수 있습니다. 견습생의 마도서에 흑요석, 다이아몬드 3개, 석영 블록 2개, 블레이즈 막대 2개를 더해 제작하면 &e마법사의 마도서&r가 되고 2단계 글리프가 열립니다.",
           "이미 배운 글리프는 새 마도서로 그대로 옮겨집니다. 블레이즈 막대와 석영은 네더에서 구해야 하니 원정 때 넉넉히 챙겨 오세요."],
          ["adv:ars_nouveau:apprentice_spell_book"],
          ["xp:12", f"item:{AU}*3", "table:crate_3"],
          deps=["apparatus"]),

        Q("brazier", 12, 1.5, "의식용 화로", "의식용 화로와 의식 서판",
          ["&e의식용 화로&r(아케인 받침대, 마나 보석 블록, 금 주괴 3개)에 의식 서판을 쓰면 화로가 대기 상태가 되고, 빈손으로 우클릭하면 의식이 시작됩니다. 시작 전에 화로 위로 아이템을 던져 넣으면 의식을 보강할 수 있고, 마나가 드는 의식은 근처 마나 단지에서 끌어 씁니다.",
           "첫 사역마는 별다람쥐 곁에서 결속 의식을 치러 얻은 결속 두루마리로 배웁니다. 각성 의식은 아크우드 나무나 싹트는 자수정을 마법 생물로 깨웁니다."],
          ["adv:ars_nouveau:ritual_brazier", "adv:ars_nouveau:familiar"],
          ["xp:8", f"item:{AU}*2", "item:ars_nouveau:source_gem*8"],
          deps=["mage_book"]),

        Q("wilden", 12, 3, "와일든 사냥", "밤, 와일든 소굴 주변",
          ["와일든은 주로 밤에 와일든 소굴 주변에 모입니다. 숲의 소굴에는 헌터(뿔)와 스토커(날개)가, 추운 바이옴의 소굴에는 디펜더(가시)가 삽니다.",
           "소굴을 찾기 어렵다면 &e와일든 소환&r 의식을 보강 없이 치러 보세요. 무작위 와일든이 잠시 소환됩니다. 의식 서판은 와일든 전리품 대신 에메랄드 블록, 철 검, 활로도 만들 수 있습니다. 여럿이 한꺼번에 덤비니 갑옷을 갖추고 하세요."],
          ["item:ars_nouveau:wilden_horn", "item:ars_nouveau:wilden_spike", "item:ars_nouveau:wilden_wing"],
          ["xp:10", "item:minecraft:lapis_block*1", "table:crate_2"],
          deps=["brazier"]),

        Q("chimera", 14, 1.5, "와일든 키메라", "보스, 화로 주변 블록 파괴",
          ["와일든 소환 의식에 와일든 뿔, 가시, 날개를 하나씩 던져 넣고 시작하면 보스인 와일든 키메라가 나타납니다. &c이때 의식이 화로 주변 블록을 부수므로&r 집과 농장에서 멀리 떨어진 빈 터에서 치르세요.",
           "2단계 주문과 장비를 갖춘 뒤 도전하고, 냉기 피해에 강하니 다른 속성으로 공격하세요. 처치는 마지막 일격을 넣은 사람(파티를 맺었다면 그 파티)만 완료되니, 파티가 다른 친구와는 차례로 소환해 각자 처치하세요. 쓰러뜨리면 와일든 공물을 남깁니다."],
          ["kill:ars_nouveau:wilden_boss*1"],
          ["xp:20", f"item:{EM}*1", "skill:combat*2"],
          deps=["brazier", "wilden"]),

        Q("ars_peak", 16, 1.5, "대마법사의 마도서", "3단계 글리프",
          ["&e대마법사의 마도서&r는 3단계 글리프를 여는 Ars Nouveau의 마지막 책입니다. 마법사의 마도서에 엔더 진주 3개, 에메랄드 2개, 불사의 토템, 네더의 별, 와일든 공물을 더해 제작대에서 만듭니다.",
           "불사의 토템은 소환사(삼림 대저택이나 습격)에게서, 네더의 별은 위더에게서 나옵니다. &c위더는 폭발로 주변을 부수니&r 친구들과 날을 잡아 외딴 곳에서 상대하세요.",
           "3단계 글리프에는 가장 강력한 효과와 보강이 모여 있으니 필기 작업대에서 하나씩 배워 나가세요."],
          ["adv:ars_nouveau:archmage_spell_book"],
          ["xp:25", f"item:{EM}*2", "table:crate_3"],
          deps=["chimera"]),

        # ---------------- payoff ----------------
        Q("archmage", 18, 0, "마법 장 완료", "",
          ["전설 잉크와 대마법사의 마도서, 두 목표 중 &e어느 한쪽&r만 완료해도 이 퀘스트가 자동으로 완료됩니다.",
           "남은 쪽 학파도 언제든 이어서 진행할 수 있습니다.",
           "다음 목표로 '장비와 성장' 장의 높은 세계 티어와 보스가 있습니다."],
          ["stat:minecraft:play_time*1"],
          ["xp:40", f"item:{DI}*1", "choice:gear_choice", "table:crate_4"],
          deps=["iron_peak", "ars_peak"], any=True, shape="gear", size=2.0),
    ])

# ---------------------------------------------------------------------------
# 18. 장비와 성장  (Apotheosis world tiers on the spine)
# ---------------------------------------------------------------------------
GEAR = chapter(
    "gear", "18. 장비와 성장", "power", "apotheosis:gem_cutting_table",
    ["접사 장비, 보석, 마법 부여, 유물, 스킬로 강해지는 장입니다.",
     "세계 티어를 올릴수록 몬스터도 전리품도 강해집니다."],
    [
        # ---------------- spine: world tiers ----------------
        Q("haven", 0, 0, "첫 접사 장비", "접사 장비 획득",
          ["몬스터나 상자에서 나온 장비 중 이름이 색으로 표시되고 특수 능력(접사)이 붙은 것이 &bApotheosis&r의 접사 장비입니다. 하나를 줍는 순간 첫 세계 티어 '안식처'가 열립니다.",
           "세계 티어를 올리면 몬스터가 강해지는 대신 더 높은 등급의 전리품과 보석이 나옵니다. CTRL+T로 티어 선택창을 열어 각 티어의 조건과 효과를 확인하세요."],
          ["adv:apotheosis:progression/haven"],
          ["xpp:80", "table:crate_1"],
          shape="hexagon", size=1.5),

        Q("frontier", 2, 0, "개척지", "접사 장비 다섯 칸",
          ["투구, 흉갑, 레깅스, 부츠, 무기를 모두 일반 등급 이상의 접사 장비로 착용하면 '개척지' 티어가 열립니다. 열린 티어는 CTRL+T 화면에서 직접 켜야 적용됩니다.",
           "&c개척지부터는 어포틱 침략자&r라는 강화된 보스 몹이 월드에 나타나기 시작합니다. 준비가 덜 됐다면 티어는 켜지 말고 장비부터 다듬어도 괜찮습니다."],
          ["adv:apotheosis:progression/frontier"],
          ["xp:5", f"item:{FE}*5", "table:crate_2"],
          deps=["haven"]),

        Q("ascent", 4, 0, "오르막", "고급 장비 한 벌과 침략자 한 마리",
          ["다섯 칸을 모두 고급 등급 이상으로 맞추고 어포틱 침략자를 한 마리 쓰러뜨리면 '오르막'이 열립니다. 침략자는 이름 앞에 등급이 붙고 여러 강화 효과를 두른 채 나타나며, 쓰러뜨리면 좋은 장비를 떨어뜨립니다.",
           "혼자 상대하기 벅차면 친구를 부르세요. 업적은 마지막 일격을 넣은 사람에게만 주어지지만, 파티를 맺었다면 이 퀘스트는 파티 전체가 완료됩니다."],
          ["adv:apotheosis:progression/ascent"],
          ["xp:12", f"item:{AU}*4", "skill:combat*1"],
          deps=["frontier"]),

        Q("summit", 6, 0, "정상", "위더 처치",
          ["희귀 등급 이상 장비 한 벌을 갖추고 위더를 직접 처치하면 '정상'이 열립니다. 위더는 영혼 모래 4개와 위더 스켈레톤 해골 3개로 소환하며, 폭발로 주변을 부수니 지하나 외딴 곳에서 싸우세요.",
           "&c위더 처치도 마지막 일격 기준&r이라, 파티를 맺지 않았다면 각자 처치해야 이 단계가 열립니다. 떨어지는 네더의 별은 마법 장의 대마법사의 마도서 재료이기도 합니다."],
          ["adv:apotheosis:progression/summit"],
          ["xp:25", f"item:{EM}*2", "skill:combat*2"],
          deps=["ascent"]),

        Q("pinnacle", 8, 0, "정점", "엔더 드래곤 처치",
          ["마지막 티어 '정점'은 영웅 등급 이상 장비 한 벌을 갖추고 엔더 드래곤을 처치해야 열립니다.",
           "영웅 장비는 높은 티어에서 침략자와 상자를 털거나, 재단조 작업대로 직접 다듬어 맞출 수 있습니다. 소켓에는 순도를 끌어올린 보석을 채우세요.",
           "정점에서는 몬스터가 가장 강해지는 대신 최고 등급의 전리품과 보석이 나옵니다. 남는 접사 장비는 분해해 친구들과 재료를 나누어 쓰세요. 드래곤 처치도 마지막 일격 기준이고, 파티를 맺었다면 파티 전체가 함께 완료됩니다."],
          ["adv:apotheosis:progression/pinnacle"],
          ["xp:50", f"item:{DI}*1", "choice:gear_choice", "table:crate_4"],
          deps=["summit"], shape="gear", size=2.0),

        # ---------------- upper side: skills & gems ----------------
        Q("skills", 0, -1.5, "숙련의 길", "K 키, Pufferfish's Skills",
          ["&bPufferfish's Skills&r 스킬 트리는 K 키로 엽니다. 전투(몬스터 처치), 채광(돌과 광석 캐기), 생활(작물 수확, 낚시, 동물 번식, 요리), 탐험(이동 거리)의 네 트리가 경험치를 따로 쌓고, 레벨이 오를 때마다 받는 포인트로 그 트리의 능력을 찍습니다.",
           "한 청크에서 짧은 시간에 몹을 너무 많이 잡으면 경험치가 멈추니(농장 방지) 여기저기 다니며 사냥하세요. 이 장의 몇몇 퀘스트도 보상으로 스킬 포인트를 줍니다."],
          ["stat:minecraft:mob_kills*200"],
          ["skill:combat*1", "skill:mining*1"],
          deps=["haven"], optional=True),

        Q("gem", 2, -1.5, "첫 보석", "보석 가루 얻기",
          ["Apotheosis 보석은 몬스터와 상자에서 가끔 나오며, 대장장이 작업대에서 소켓이 있는 장비에 박아 넣으면 능력치가 붙습니다(왼쪽에 장비, 오른쪽에 보석). 박은 보석을 빼는 일은 비싸니 신중하게 고르세요.",
           "첫 &e보석 가루&r는 보석을 바닥에 떨어뜨리고 그 위로 모루를 떨어뜨려 부숴서 얻습니다. 그 가루로 분해 작업대를 만들 수 있습니다."],
          [], deps=["haven"], live="0A65780BBF50A0F6",
          extra_rewards=["item:minecraft:anvil*1"]),

        Q("salvaging", 4, -1.5, "분해 작업대", "접사 장비 분해",
          ["&e분해 작업대&r(구리 주괴 3개, 철 곡괭이, 철 도끼, 대장장이 작업대, 용암 양동이, 보석 가루 2개)는 접사 장비를 부숴 등급별 재료로 바꿉니다. 마음에 안 드는 장비를 상자에 쌓아 두지 말고 갈아 버리세요.",
           "여기서 나온 재료와 보석 가루는 보석 세공과 재단조에 쓰입니다. 첫 가루를 얻은 뒤로는 남는 보석도 여기서 가루로 만들 수 있습니다."],
          [], deps=["gem"], live="0A368AE80032571C",
          extra_rewards=["item:apotheosis:gem_dust*4"]),

        Q("socketing", 6, -1.5, "보석 세공", "순도 올리기와 소켓 뚫기",
          ["&e보석 세공 작업대&r는 보석 가루, 등급 재료, 그리고 같은 순도의 같은 보석 하나를 더 써서 보석의 순도를 한 단계씩 올립니다(갈라진 → 깨진 → 흠있는 → 평범한 → 흠없는 → 완벽한). 정확한 비용은 JEI에서 확인하세요.",
           "소켓이 없는 장비에는 &e소켓의 인장&r(보석 가루, 화약, 보석 융합판, 자수정 조각)을 대장장이 작업대에서 써서 소켓을 하나씩 뚫을 수 있습니다. 인장으로는 최대 2개까지 뚫리고, 보석 융합판은 심층암 8개와 보석 가루로 만듭니다."],
          ["item:apotheosis:gem_cutting_table", "item:apotheosis:sigil_of_socketing"],
          ["xp:6", f"item:{AU}*2", "item:apotheosis:gem_dust*8"],
          deps=["salvaging"]),

        Q("reforging", 6, -3, "재단조", "접사 다시 뽑기",
          ["접사가 아쉬운 장비는 재단조 작업대에서 재탄생의 인장과 등급 재료를 써서 새 접사로 다시 뽑을 수 있습니다. 간이 재단조 작업대(마법 부여대, 보석 가루, 철 주괴, 매끄러운 돌)로 시작할 수 있지만 다룰 수 있는 최고 등급이 정해져 있습니다.",
           "간이 작업대에 네더라이트 주괴와 불가사의한 모래를 더한 &e재단조 작업대&r는 더 높은 등급까지 다루므로, 영웅 장비 한 벌을 맞출 때 핵심이 됩니다."],
          ["item:apotheosis:reforging_table"],
          ["xp:10", f"item:{AU}*4"],
          deps=["socketing"], optional=True),

        # ---------------- lower side: weapons, enchanting, artifacts ----------------
        Q("longsword", 0, 1.5, "새 무기", "Simply Swords",
          ["&bSimply Swords&r는 롱소드, 카타나, 레이피어, 그레이트 액스, 쌍날검 등 여러 무기를 추가합니다. 무기마다 공격 속도와 사거리가 달라 손에 맞는 것을 고르는 재미가 있습니다.",
           "먼저 철 롱소드(막대 1개, 철 주괴 2개)를 만들어 보세요. 이름 붙은 고유 무기도 구조물 상자에서 드물게 나오니 탐험 중에 상자를 꼼꼼히 열어 보세요."],
          [], deps=["haven"], live="606CED3BDDF93141",
          extra_rewards=[f"item:{FE}*2"]),

        Q("artifacts", 0, 3, "유물과 미믹", "유물, 미믹 상자",
          ["&bArtifacts&r의 유물은 장신구 칸에 끼우는 특별한 아이템으로, 하나하나 독특한 효과를 줍니다. 던전, 폐광, 사막 피라미드, 마을 상자 등 여러 곳에서 나오고, 고고학으로 파낼 수도 있습니다.",
           "동굴 속 작은 야영지의 상자 중 일부는 &c미믹&r입니다. 열려는 순간 덤벼드니 무기를 든 채 다가가고, 쓰러뜨리면 유물 하나를 떨어뜨립니다."],
          ["adv:artifacts:amateur_archaeologist", "adv:artifacts:chest_slayer"],
          ["xp:6", "table:crate_2"],
          deps=["longsword"], optional=True),

        Q("hellshelf", 2, 1.5, "지옥책장", "30레벨 이상 마법 부여",
          ["&bApothic Enchanting&r에서는 마법 부여 레벨이 30을 넘을 수 있고, 주변 책장의 종류에 따라 Eterna(레벨), Quanta(무작위성), Arcana(희귀 마법 확률) 수치가 달라집니다. 일부 마법은 30레벨을 넘어야 나옵니다.",
           "지옥책장은 네더 벽돌, 블레이즈 막대, 책장, 재생의 물약으로 만듭니다. 네 개를 마법 부여대 주변에 두고 수치가 어떻게 바뀌는지 직접 확인해 보세요. &c죽으면 경험치 레벨의 절반이 사라지니&r 높은 레벨을 모으는 동안에는 무리한 전투를 피하고, 모이면 바로 쓰세요."],
          [], deps=["frontier"], live="6DB89F2F2016F0BA",
          extra_rewards=["item:minecraft:blaze_rod*4"]),

        Q("library", 4, 1.5, "마법 부여 도서관", "마법 부여 도서관 블록",
          ["지옥책장을 마법 부여대에 올리고 수치를 맞추면 '주입' 선택지가 떠서 &e주입된 지옥책장&r을 만들 수 있습니다. 필요한 수치는 JEI에서 지옥책장을 U로 보면 나옵니다.",
           "주입된 책장 4개, 엔더 상자 4개, 마법 부여대로 만드는 마법 부여 도서관은 넣은 마법 부여된 책의 마법을 저장했다가 원하는 레벨만큼 꺼내 줍니다. 책을 한 블록에 정리해 둘 수 있습니다."],
          ["item:apothic_enchanting:library"],
          ["xp:15", f"item:{AU}*5", "table:crate_3"],
          deps=["hellshelf"]),
    ])

CHAPTERS = [MAGIC, GEAR]
