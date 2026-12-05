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
    }

    static ItemStack coins(String id, int n) {
        return new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.parse(id)), n);
    }

    static String run(ServerLevel level) {
        StringBuilder sb = new StringBuilder();
        FakePlayer p = FakePlayerFactory.get(level, new GameProfile(UUID.fromString("0000c05e-0000-0000-0000-00000000d1e5"), "cdtest"));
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
        sb.append("xp level=").append(p.experienceLevel).append(" total=").append(p.totalExperience).append(" (want 0)\n");
        sb.append("wallet after=").append(MoneyAPI.getApi().GetPlayersMoneyHandler(p).getStoredMoney().getString()).append(" (want 8 gold)\n");
        sb.append("inv coins after=").append(MoneyAPI.getApi().GetContainersMoneyHandler(inv, p).getStoredMoney().getString()).append(" (want 8 iron as change in main slots or dropped)\n");
        if (acc != null) {
            sb.append("bank after=").append(acc.getMoneyStorage().getAllValueText().getString()).append(" (want 8 gold)\n");
            acc.withdrawMoney(acc.getMoneyStorage().allValues().get(0));
        }
        String out = sb.toString();
        com.mojang.logging.LogUtils.getLogger().info("CDTEST\n{}", out);
        return out;
    }
}
