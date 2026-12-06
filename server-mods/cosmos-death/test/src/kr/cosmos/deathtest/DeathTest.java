package kr.cosmos.deathtest;

import com.mojang.authlib.GameProfile;
import io.github.lightman314.lightmanscurrency.api.money.MoneyAPI;
import io.github.lightman314.lightmanscurrency.api.money.bank.IBankAccount;
import io.github.lightman314.lightmanscurrency.api.money.bank.reference.BankReference;
import io.github.lightman314.lightmanscurrency.api.money.bank.reference.builtin.PlayerBankReference;
import io.github.lightman314.lightmanscurrency.api.money.value.MoneyValue;
import io.github.lightman314.lightmanscurrency.common.attachments.WalletHandler;
import net.minecraft.commands.Commands;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;

import java.util.UUID;

@Mod("cosmosdeathtest")
public final class DeathTest {
    public DeathTest(IEventBus bus) {
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(
                Commands.literal("cdtest").requires(s -> s.hasPermission(2)).executes(ctx -> {
                    ctx.getSource().sendSuccess(() -> Component.literal(run(ctx.getSource().getServer().overworld())), false);
                    return 1;
                })));
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(
                Commands.literal("cdstruct").requires(s -> s.hasPermission(2)).then(Commands.argument("ids", com.mojang.brigadier.arguments.StringArgumentType.greedyString()).executes(ctx -> {
                    var ra = ctx.getSource().getServer().registryAccess();
                    var structs = ra.registryOrThrow(net.minecraft.core.registries.Registries.STRUCTURE);
                    var sets = ra.registryOrThrow(net.minecraft.core.registries.Registries.STRUCTURE_SET);
                    java.util.Set<ResourceLocation> placed = new java.util.HashSet<>();
                    for (var set : sets) {
                        for (var entry : set.structures()) {
                            entry.structure().unwrapKey().ifPresent(k -> placed.add(k.location()));
                        }
                    }
                    StringBuilder sb = new StringBuilder();
                    for (String id : com.mojang.brigadier.arguments.StringArgumentType.getString(ctx, "ids").split(" ")) {
                        if (id.startsWith("#")) {
                            var tag = net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.STRUCTURE, ResourceLocation.parse(id.substring(1)));
                            var members = structs.getTag(tag).map(t -> t.stream().map(h -> h.unwrapKey().get().location()).toList()).orElse(java.util.List.of());
                            long gen = members.stream().filter(placed::contains).count();
                            sb.append(id).append(" members=").append(members.size()).append(" generating=").append(gen).append("\n");
                        } else {
                            ResourceLocation rl = ResourceLocation.parse(id);
                            sb.append(id).append(" registered=").append(structs.containsKey(rl)).append(" generating=").append(placed.contains(rl)).append("\n");
                        }
                    }
                    String out = sb.toString();
                    ctx.getSource().sendSuccess(() -> Component.literal(out), false);
                    return 1;
                }))));
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(
                Commands.literal("cdcheck").requires(s -> s.hasPermission(2)).executes(ctx -> {
                    var server = ctx.getSource().getServer();
                    var hidden = net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.ITEM, ResourceLocation.parse("c:hidden_from_recipe_viewers"));
                    StringBuilder sb = new StringBuilder();
                    for (String id : new String[]{"createdeco:netherite_coin", "createdeco:netherite_coinstack", "createdeco:pressing/coins/gold_coin", "createdeco:copper_coin", "minecraft:iron_ingot_from_blasting_iron_ore"}) {
                        sb.append(id).append(" recipe=").append(server.getRecipeManager().byKey(ResourceLocation.parse(id)).isPresent()).append("\n");
                    }
                    for (String id : new String[]{"createdeco:netherite_coin", "createdeco:zinc_coinstack", "lightmanscurrency:coin_gold"}) {
                        sb.append(id).append(" hidden=").append(new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.parse(id))).is(hidden)).append("\n");
                    }
                    String out = sb.toString();
                    ctx.getSource().sendSuccess(() -> Component.literal(out), false);
                    return 1;
                })));
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(
                Commands.literal("cdbackpack").requires(s -> s.hasPermission(2)).executes(ctx -> {
                    String out;
                    try {
                        out = backpack(ctx.getSource().getServer().overworld());
                    } catch (Throwable t) {
                        out = "ERROR " + t;
                        t.printStackTrace();
                    }
                    String o = out;
                    ctx.getSource().sendSuccess(() -> Component.literal(o), false);
                    return 1;
                })));
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(
                Commands.literal("cdskills").requires(s -> s.hasPermission(2)).executes(ctx -> {
                    String out;
                    try {
                        out = skills(ctx.getSource().getServer().overworld());
                    } catch (Throwable t) {
                        out = "ERROR " + t;
                        t.printStackTrace();
                    }
                    String o = out;
                    ctx.getSource().sendSuccess(() -> Component.literal(o), false);
                    return 1;
                })));
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(
                Commands.literal("cdguard").requires(s -> s.hasPermission(2)).executes(ctx -> {
                    String out;
                    try {
                        out = guard(ctx.getSource().getServer().overworld());
                    } catch (Throwable t) {
                        out = "ERROR " + t;
                    }
                    String o = out;
                    ctx.getSource().sendSuccess(() -> Component.literal(o), false);
                    return 1;
                })));
    }

    /** Death penalty reaches tools inside a backpack in the inventory and inside a backpack worn in the Curios back slot. */
    static String backpack(ServerLevel level) {
        StringBuilder sb = new StringBuilder();
        FakePlayer fp = connected(FakePlayerFactory.get(level, new GameProfile(UUID.fromString("00000000-0000-0000-0000-00000000c0d4"), "cdbackpack")));
        fp.setGameMode(net.minecraft.world.level.GameType.SURVIVAL);
        fp.getInventory().clearContent();
        var bpItem = BuiltInRegistries.ITEM.get(ResourceLocation.parse("sophisticatedbackpacks:backpack"));
        ItemStack bp = new ItemStack(bpItem);
        fp.getInventory().setItem(5, bp);
        var h = net.p3pp3rf1y.sophisticatedbackpacks.backpack.wrapper.BackpackWrapper.fromStack(fp.getInventory().getItem(5)).getInventoryHandler();
        h.setStackInSlot(0, new ItemStack(Items.DIAMOND_PICKAXE));
        h.setStackInSlot(1, new ItemStack(Items.IRON_CHESTPLATE));
        h.setStackInSlot(2, new ItemStack(Items.BREAD, 10));
        h.setStackInSlot(3, coins("lightmanscurrency:coin_gold", 10));
        // a shulker box inside the backpack, holding a pickaxe
        ItemStack innerBox = new ItemStack(Items.SHULKER_BOX);
        innerBox.set(net.minecraft.core.component.DataComponents.CONTAINER,
                net.minecraft.world.item.component.ItemContainerContents.fromItems(java.util.List.of(new ItemStack(Items.IRON_PICKAXE))));
        h.setStackInSlot(4, innerBox);
        // a shulker box in the inventory, holding a sword and coins
        ItemStack box = new ItemStack(Items.SHULKER_BOX);
        box.set(net.minecraft.core.component.DataComponents.CONTAINER, net.minecraft.world.item.component.ItemContainerContents.fromItems(
                java.util.List.of(new ItemStack(Items.DIAMOND_SWORD), coins("lightmanscurrency:coin_gold", 10))));
        fp.getInventory().setItem(6, box);
        // a spare wallet (not equipped) in the inventory with 10 gold
        ItemStack spare = coins("lightmanscurrency:wallet_gold", 1);
        var wd = io.github.lightman314.lightmanscurrency.common.items.WalletItem.getDataWrapper(spare);
        var wc = wd.getContents();
        wc.setItem(0, coins("lightmanscurrency:coin_gold", 10));
        wd.setContents(wc, fp);
        fp.getInventory().setItem(7, spare);
        String back = "not tried";
        ItemStack bp2 = new ItemStack(bpItem);
        var curios = top.theillusivec4.curios.api.CuriosApi.getCuriosInventory(fp);
        if (curios.isPresent() && curios.get().getStacksHandler("back").isPresent()) {
            curios.get().getStacksHandler("back").get().getStacks().setStackInSlot(0, bp2);
            var h2 = net.p3pp3rf1y.sophisticatedbackpacks.backpack.wrapper.BackpackWrapper.fromStack(
                    curios.get().getStacksHandler("back").get().getStacks().getStackInSlot(0)).getInventoryHandler();
            h2.setStackInSlot(0, new ItemStack(Items.NETHERITE_SWORD));
            back = "set";
        } else {
            back = "no curios back slot for fake player";
        }
        NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerRespawnEvent(fp, false));
        var after = net.p3pp3rf1y.sophisticatedbackpacks.backpack.wrapper.BackpackWrapper.fromStack(fp.getInventory().getItem(5)).getInventoryHandler();
        sb.append("backpack in inventory: pick damage=").append(after.getStackInSlot(0).getDamageValue()).append(" (want 223)")
                .append(" chest damage=").append(after.getStackInSlot(1).getDamageValue()).append(" (want 35)")
                .append(" bread=").append(after.getStackInSlot(2).getCount()).append("\n");
        sb.append("coins in backpack after=").append(MoneyAPI.getApi().GetContainersMoneyHandler(
                new net.minecraft.world.SimpleContainer(after.getStackInSlot(3).copy(), after.getStackInSlot(5).copy(), after.getStackInSlot(6).copy()), fp)
                .getStoredMoney().getString()).append(" (want 8g, change may sit in the next slots)\n");
        var inner = after.getStackInSlot(4).getOrDefault(net.minecraft.core.component.DataComponents.CONTAINER,
                net.minecraft.world.item.component.ItemContainerContents.EMPTY);
        sb.append("shulker in backpack: pick damage=").append(inner.copyOne().getDamageValue()).append(" (want 36)\n");
        var boxAfter = fp.getInventory().getItem(6).getOrDefault(net.minecraft.core.component.DataComponents.CONTAINER,
                net.minecraft.world.item.component.ItemContainerContents.EMPTY);
        var boxItems = new java.util.ArrayList<ItemStack>();
        boxAfter.nonEmptyItemsCopy().forEach(boxItems::add);
        sb.append("shulker in inventory: ").append(boxItems).append(" (want sword damaged 223, 8 gold)\n");
        for (ItemStack s : boxItems) {
            if (s.is(Items.DIAMOND_SWORD)) sb.append("  sword damage=").append(s.getDamageValue()).append("\n");
        }
        var wd2 = io.github.lightman314.lightmanscurrency.common.items.WalletItem.getDataWrapper(fp.getInventory().getItem(7));
        sb.append("spare wallet after=").append(MoneyAPI.getApi().GetContainersMoneyHandler(wd2.getContents(), fp).getStoredMoney().getString())
                .append(" (want 8g)\n");
        if (back.equals("set")) {
            var h2 = net.p3pp3rf1y.sophisticatedbackpacks.backpack.wrapper.BackpackWrapper.fromStack(
                    curios.get().getStacksHandler("back").get().getStacks().getStackInSlot(0)).getInventoryHandler();
            sb.append("backpack on back: sword damage=").append(h2.getStackInSlot(0).getDamageValue()).append(" (want 291)\n");
        } else {
            sb.append("back slot: ").append(back).append("\n");
        }
        fp.getInventory().clearContent();
        return sb.toString();
    }

    /** Skill trees: categories load, crop harvest gives life experience, new nodes give their attributes. */
    static String skills(ServerLevel level) {
        StringBuilder sb = new StringBuilder();
        net.puffish.skillsmod.api.SkillsAPI.streamCategories().forEach(c ->
                sb.append(c.getId()).append(" skills=").append(c.streamSkills().count()).append("\n"));
        FakePlayer fp = connected(FakePlayerFactory.get(level, new GameProfile(UUID.fromString("00000000-0000-0000-0000-00000000c0d3"), "cdskills")));
        fp.setGameMode(net.minecraft.world.level.GameType.SURVIVAL);
        var life = net.puffish.skillsmod.api.SkillsAPI.getCategory(ResourceLocation.parse("puffish_skills:life")).orElseThrow();
        var lifeXp = life.getExperience().orElseThrow();
        var pos = new net.minecraft.core.BlockPos(0, 250, 0);
        level.setBlock(pos.below(), net.minecraft.world.level.block.Blocks.FARMLAND.defaultBlockState(), 3);
        // control: the default mining tree (known to work for real players) with a stone block and a pickaxe
        var mining = net.puffish.skillsmod.api.SkillsAPI.getCategory(ResourceLocation.parse("puffish_skills:mining")).orElseThrow();
        fp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new ItemStack(Items.DIAMOND_PICKAXE));
        level.setBlock(pos, net.minecraft.world.level.block.Blocks.IRON_ORE.defaultBlockState(), 3);
        fp.setPos(0.5, 251, 2.5);
        int m0 = mining.getExperience().orElseThrow().getTotal(fp);
        boolean mb = fp.gameMode.destroyBlock(pos);
        sb.append("control: iron ore with pickaxe broke=").append(mb).append(" mining xp +")
                .append(mining.getExperience().orElseThrow().getTotal(fp) - m0)
                .append(" unlocked life=").append(life.isUnlocked(fp)).append(" mining=").append(mining.isUnlocked(fp)).append("\n");
        fp.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        String[][] cases = {{"wheat age 7", "7"}, {"wheat age 0", "0"}};
        for (String[] cs : cases) {
            int before = lifeXp.getTotal(fp);
            level.setBlock(pos, net.minecraft.world.level.block.Blocks.WHEAT.defaultBlockState()
                    .setValue(net.minecraft.world.level.block.CropBlock.AGE, Integer.parseInt(cs[1])), 3);
            fp.setPos(0.5, 251, 2.5);
            boolean broke = fp.gameMode.destroyBlock(pos);
            sb.append(cs[0]).append(" broke=").append(broke).append(" life xp +").append(lifeXp.getTotal(fp) - before).append("\n");
        }
        level.setBlock(pos, net.minecraft.world.level.block.Blocks.NETHER_WART.defaultBlockState()
                .setValue(net.minecraft.world.level.block.NetherWartBlock.AGE, 3), 2);
        int b2 = lifeXp.getTotal(fp);
        fp.gameMode.destroyBlock(pos);
        sb.append("nether wart age 3 life xp +").append(lifeXp.getTotal(fp) - b2).append("\n");
        level.setBlock(pos, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 3);
        level.setBlock(pos.below(), net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 3);

        var expl = net.puffish.skillsmod.api.SkillsAPI.getCategory(ResourceLocation.parse("puffish_skills:exploration")).orElseThrow();
        int e0 = expl.getExperience().orElseThrow().getTotal(fp);
        fp.awardStat(net.minecraft.stats.Stats.CUSTOM.get(net.minecraft.stats.Stats.WALK_ONE_CM), 30);
        sb.append("walk stat exploration xp +").append(expl.getExperience().orElseThrow().getTotal(fp) - e0).append(" (fake players may not record stats)\n");

        String[][] nodes = {
                {"exploration", "0_-12", "minecraft:generic.step_height"},
                {"exploration", "2_0", "minecraft:generic.oxygen_bonus"},
                {"mining", "-1_-15", "minecraft:player.block_interaction_range"},
                {"mining", "15_-1", "puffish_attributes:pickaxe_speed"},
                {"life", "0_-12", "minecraft:generic.max_health"},
                {"life", "0_2", "puffish_attributes:tamed_damage"},
                {"combat", "-19_0", "puffish_attributes:melee_damage"},
                {"combat", "0_19", "minecraft:generic.knockback_resistance"},
                {"combat", "-14_14", "minecraft:generic.safe_fall_distance"}};
        for (String[] n : nodes) {
            var cat = net.puffish.skillsmod.api.SkillsAPI.getCategory(ResourceLocation.parse("puffish_skills:" + n[0])).orElseThrow();
            var holder = BuiltInRegistries.ATTRIBUTE.getHolder(ResourceLocation.parse(n[2]));
            if (holder.isEmpty()) {
                sb.append(n[0]).append(" ").append(n[1]).append(" attribute missing ").append(n[2]).append("\n");
                continue;
            }
            var inst = fp.getAttribute(holder.get());
            int mods0 = inst == null ? -1 : inst.getModifiers().size();
            double v0 = inst == null ? Double.NaN : inst.getValue();
            var skill = cat.getSkill(n[1]);
            if (skill.isEmpty()) {
                sb.append(n[0]).append(" ").append(n[1]).append(" NO SUCH SKILL\n");
                continue;
            }
            skill.get().unlock(fp);
            int mods1 = inst == null ? -1 : inst.getModifiers().size();
            double v1 = inst == null ? Double.NaN : inst.getValue();
            sb.append(n[0]).append(" ").append(n[1]).append(" ").append(n[2]).append(" modifiers ").append(mods0).append("->").append(mods1)
                    .append(" value ").append(v0).append("->").append(v1).append("\n");
            skill.get().lock(fp);
        }
        return sb.toString();
    }

    /** Join protection: guarded after login, no damage, not targetable; ends when the player moves. */
    static String guard(ServerLevel level) throws Exception {
        StringBuilder sb = new StringBuilder();
        Class<?> jg = Class.forName("kr.cosmos.death.JoinGuard");
        var isGuarded = jg.getDeclaredMethod("isGuarded", net.minecraft.world.entity.Entity.class);
        isGuarded.setAccessible(true);
        // posting the real login event makes other mods send packets to the fake player's missing connection
        var start = jg.getDeclaredMethod("start", net.minecraft.world.entity.Entity.class);
        start.setAccessible(true);
        FakePlayer fp = connected(FakePlayerFactory.get(level, new GameProfile(UUID.fromString("00000000-0000-0000-0000-00000000c0d2"), "cdguard")));
        fp.setGameMode(net.minecraft.world.level.GameType.SURVIVAL);
        fp.setPos(0.5, 200, 0.5);
        start.invoke(null, fp);
        sb.append("after login guarded=").append(isGuarded.invoke(null, fp)).append("\n");

        var dmg = new net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent(fp,
                new net.neoforged.neoforge.common.damagesource.DamageContainer(level.damageSources().generic(), 5f));
        NeoForge.EVENT_BUS.post(dmg);
        sb.append("damage canceled=").append(dmg.isCanceled()).append("\n");

        var zombie = net.minecraft.world.entity.EntityType.ZOMBIE.create(level);
        zombie.setPos(2.5, 200, 0.5);
        zombie.setTarget(fp);
        sb.append("zombie target while guarded=").append(zombie.getTarget()).append("\n");

        NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.tick.PlayerTickEvent.Post(fp));
        sb.append("still guarded when not moving=").append(isGuarded.invoke(null, fp)).append("\n");

        fp.setPos(1.5, 200, 0.5);
        NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.tick.PlayerTickEvent.Post(fp));
        sb.append("after move guarded=").append(isGuarded.invoke(null, fp)).append("\n");

        var dmg2 = new net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent(fp,
                new net.neoforged.neoforge.common.damagesource.DamageContainer(level.damageSources().generic(), 5f));
        NeoForge.EVENT_BUS.post(dmg2);
        sb.append("damage canceled after move=").append(dmg2.isCanceled()).append("\n");
        zombie.setTarget(fp);
        sb.append("zombie target after move=").append(zombie.getTarget() == fp).append("\n");

        start.invoke(null, fp);
        NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.entity.player.AttackEntityEvent(fp, zombie));
        sb.append("after attack guarded=").append(isGuarded.invoke(null, fp)).append("\n");

        start.invoke(null, fp);
        try {
            NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerLoggedOutEvent(fp));
        } catch (Throwable t) {
            sb.append("(logout event: other mod threw ").append(t.getClass().getSimpleName()).append(") ");
        }
        sb.append("after logout guarded=").append(isGuarded.invoke(null, fp)).append("\n");
        zombie.discard();
        return sb.toString();
    }

    static ItemStack coins(String id, int n) {
        return new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.parse(id)), n);
    }

    static FakePlayer connected(FakePlayer player) {
        var connection = player.connection.getConnection();
        if (connection.channel() == null) {
            try {
                // TrashSlot이 가짜 플레이어 부활 때도 채널을 확인하므로 시험용 채널을 붙입니다.
                var channel = net.minecraft.network.Connection.class.getDeclaredField("channel");
                channel.setAccessible(true);
                channel.set(connection, new io.netty.channel.embedded.EmbeddedChannel());
            } catch (ReflectiveOperationException error) {
                throw new IllegalStateException(error);
            }
        }
        return player;
    }

    static String run(ServerLevel level) {
        StringBuilder sb = new StringBuilder();
        FakePlayer p = connected(FakePlayerFactory.get(level, new GameProfile(UUID.fromString("0000c05e-0000-0000-0000-00000000d1e5"), "cdtest")));
        Inventory inv = p.getInventory();
        inv.clearContent();
        ItemStack pick = new ItemStack(Items.DIAMOND_PICKAXE);           // 1561 -> +223
        ItemStack sword = new ItemStack(Items.IRON_SWORD);               // 250, at 3 left -> stays 1 left
        sword.setDamageValue(247);
        ItemStack chest = new ItemStack(Items.NETHERITE_CHESTPLATE);     // 592 -> +85
        ItemStack shield = new ItemStack(Items.SHIELD);                  // offhand 336 -> +48
        ItemStack unbreakable = new ItemStack(Items.STONE, 10);
        inv.setItem(0, pick);
        inv.setItem(1, sword);
        inv.setItem(2, unbreakable);
        p.setItemSlot(EquipmentSlot.CHEST, chest);
        p.setItemSlot(EquipmentSlot.OFFHAND, shield);
        inv.setItem(5, coins("lightmanscurrency:coin_gold", 1));       // loose coin: 20% cut forces change
        for (int i = 6; i < 36; i++) inv.setItem(i, new ItemStack(Items.DIRT, 64));
        inv.setItem(6, new ItemStack(Items.EMERALD, 10));                // emeralds are a money chain in LC but not coins: must stay
        p.experienceLevel = 30;
        p.totalExperience = 1395;
        // wallet with coins
        WalletHandler.get(p).setWallet(coins("lightmanscurrency:wallet_gold", 1));
        MoneyValue tenGold = MoneyAPI.getApi().GetContainersMoneyHandler(new net.minecraft.world.SimpleContainer(coins("lightmanscurrency:coin_gold", 10)), p).getStoredMoney().allValues().get(0);
        MoneyValue walletLeft = MoneyAPI.getApi().GetPlayersMoneyHandler(p).insertMoney(tenGold, false);
        sb.append("wallet before=").append(MoneyAPI.getApi().GetPlayersMoneyHandler(p).getStoredMoney().getString()).append(" (insert left ").append(walletLeft.getString()).append(")\n");
        sb.append("inv coins before=").append(MoneyAPI.getApi().GetContainersMoneyHandler(inv, p).getStoredMoney().getString()).append("\n");
        BankReference ref = PlayerBankReference.of(p);
        IBankAccount acc = ref == null ? null : ref.get();
        if (acc != null) {
            for (MoneyValue existing : java.util.List.copyOf(acc.getMoneyStorage().allValues())) {
                acc.withdrawMoney(existing);
            }
            acc.depositMoney(tenGold);
            sb.append("bank before=").append(acc.getMoneyStorage().getAllValueText().getString()).append("\n");
        } else {
            sb.append("bank: no account for fake player\n");
        }
        boolean cancelled = NeoForge.EVENT_BUS.post(new LivingDeathEvent(p, level.damageSources().generic())).isCanceled();
        NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerRespawnEvent(p, false));
        sb.append("(respawn event posted)\n");
        java.util.List<net.minecraft.world.entity.item.ItemEntity> drops = new java.util.ArrayList<>();
        NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.entity.living.LivingDropsEvent(p, level.damageSources().generic(), drops, true));
        sb.append("drops=").append(drops.size()).append(" ").append(drops.stream().map(e -> e.getItem().toString()).toList()).append("\n");
        sb.append("cancelled=").append(cancelled).append("\n");
        sb.append("pick damage=").append(pick.getDamageValue()).append(" (want 223)\n");
        sb.append("sword damage=").append(sword.getDamageValue()).append(" (want 249 = 1 left)\n");
        sb.append("chest damage=").append(p.getItemBySlot(EquipmentSlot.CHEST).getDamageValue()).append(" (want 85)\n");
        sb.append("shield damage=").append(p.getItemBySlot(EquipmentSlot.OFFHAND).getDamageValue()).append(" (want 48)\n");
        sb.append("wallet item after=").append(WalletHandler.get(p).getWallet()).append("\n");
        sb.append("offhand=").append(p.getItemBySlot(EquipmentSlot.OFFHAND)).append(" head=").append(p.getItemBySlot(EquipmentSlot.HEAD)).append("\n");
        sb.append("stone=").append(inv.getItem(2).getCount()).append("\n");
        int expectedLevel = 15;
        int expectedTotal = expectedLevel * expectedLevel + 6 * expectedLevel;
        if (p.experienceLevel != expectedLevel || p.totalExperience != expectedTotal || p.experienceProgress != 0.0F) {
            throw new IllegalStateException("XP penalty mismatch: level=" + p.experienceLevel + " total=" + p.totalExperience);
        }
        sb.append("xp level=").append(p.experienceLevel).append(" total=").append(p.totalExperience).append(" (want 15 / 315)\n");
        sb.append("wallet after=").append(MoneyAPI.getApi().GetPlayersMoneyHandler(p).getStoredMoney().getString()).append(" (want 8 gold)\n");
        sb.append("inv coins after=").append(MoneyAPI.getApi().GetContainersMoneyHandler(inv, p).getStoredMoney().getString()).append(" (want 8 iron as change in main slots or dropped)\n");
        if (acc != null) {
            var balances = acc.getMoneyStorage().allValues();
            if (balances.size() != 1 || !balances.get(0).equals(tenGold.percentageOfValue(80))) {
                throw new IllegalStateException("Bank penalty mismatch: " + acc.getMoneyStorage().getAllValueText().getString());
            }
            sb.append("bank after=").append(acc.getMoneyStorage().getAllValueText().getString()).append(" (want 8 gold)\n");
            acc.withdrawMoney(acc.getMoneyStorage().allValues().get(0));
        }
        if (inv.getItem(6).getItem() != Items.EMERALD || inv.getItem(6).getCount() != 10) {
            throw new IllegalStateException("Emeralds were cut: " + inv.getItem(6));
        }
        sb.append("emeralds=").append(inv.getItem(6).getCount()).append(" (want 10)\n");
        String out = sb.toString();
        com.mojang.logging.LogUtils.getLogger().info("CDTEST\n{}", out);
        return out;
    }
}
