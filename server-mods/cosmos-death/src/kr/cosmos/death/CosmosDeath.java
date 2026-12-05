package kr.cosmos.death;

import com.mojang.logging.LogUtils;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import org.slf4j.Logger;

/**
 * Inventory is kept on death, but the player pays for it:
 * every damageable item (inventory, armor, offhand) loses 1/7 of its max durability, never below 1 left,
 * half of the experience levels are lost, and a share of coins (wallet, loose coins, personal bank account) is destroyed.
 */
@Mod(CosmosDeath.MODID)
public final class CosmosDeath {
    public static final String MODID = "cosmosdeath";
    static final Logger LOG = LogUtils.getLogger();
    static final int DURABILITY_DIVISOR = 7;
    static final int COIN_PERCENT = 20;
    static final int XP_LOSS_PERCENT = 50;

    public CosmosDeath(IEventBus modBus) {
        // Applied on respawn, not on LivingDeathEvent: by then the death is final (no other mod can cancel it),
        // it runs exactly once per death, and coin change that does not fit lands at the respawn point
        // instead of in the lava the player died in.
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, CosmosDeath::onRespawn);
        NeoForge.EVENT_BUS.addListener(CosmosDeath::onServerStarted);
        JoinGuard.register();
    }

    private static void onServerStarted(ServerStartedEvent event) {
        GameRules.BooleanValue keep = event.getServer().getGameRules().getRule(GameRules.RULE_KEEPINVENTORY);
        if (!keep.get()) {
            keep.set(true, event.getServer());
            LOG.info("keepInventory was off; turned it on (cosmos death penalty replaces item loss)");
        }
        if (ModList.get().isLoaded("lightmanscurrency")) {
            Coins.keepWallet(event.getServer());
        }
        // Accessories (used by the Aether) has its own keep rule that ignores keepInventory.
        if (ModList.get().isLoaded("accessories")) {
            var server = event.getServer();
            server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(),
                    "gamerule accessories.keepAccessoryInventory true");
            LOG.info("accessories.keepAccessoryInventory set to true");
        }
    }

    private static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        // Leaving the End through its exit portal also "respawns" the player; that is not a death.
        if (event.isEndConquered() || !(event.getEntity() instanceof ServerPlayer player) || player.isSpectator() || player.isCreative()) {
            return;
        }
        // Without keepInventory the player already loses everything; don't stack a second penalty on top.
        if (!player.serverLevel().getGameRules().getBoolean(GameRules.RULE_KEEPINVENTORY)) {
            return;
        }
        int worn = wearDown(player.getInventory());
        try {
            if (ModList.get().isLoaded("curios")) {
                var curios = CuriosPart.equipped(player);
                if (curios != null) {
                    worn += wear(curios); // rings, charms: worn like armor
                }
            }
            worn += Carried.visit(player, CosmosDeath::wear); // backpacks, shulker boxes and what is inside them
        } catch (Throwable t) {
            LOG.error("Failed to wear down backpack or curios items of {}", player.getGameProfile().getName(), t);
        }

        // Half of the levels (rounded up) and the partial bar are lost.
        int before = player.experienceLevel;
        int keep = before * (100 - XP_LOSS_PERCENT) / 100;
        int levels = before - keep;
        player.experienceProgress = 0.0F;
        player.totalExperience = totalForLevel(keep);
        player.setExperienceLevels(keep); // also resyncs the XP bar

        Component coins = null;
        if (ModList.get().isLoaded("lightmanscurrency")) {
            try {
                coins = Coins.take(player, COIN_PERCENT);
            } catch (Throwable t) {
                LOG.error("Failed to take coins from {} after death", player.getGameProfile().getName(), t);
            }
        }

        MutableComponent msg = Component.literal("[사망 패널티] ").withStyle(ChatFormatting.RED)
                .append(Component.literal("내구도 " + worn + "개 감소, 경험치 " + levels + "레벨 소멸").withStyle(ChatFormatting.GRAY));
        if (coins != null) {
            msg.append(Component.literal(", 코인 ").withStyle(ChatFormatting.GRAY)).append(coins).append(Component.literal(" 소멸").withStyle(ChatFormatting.GRAY));
        }
        player.sendSystemMessage(msg);
        LOG.info("Death penalty for {}: {} items worn, {} levels lost, coins {}", player.getGameProfile().getName(), worn, levels,
                coins == null ? "none" : coins.getString());
    }

    /** Experience points needed to reach a level from zero (vanilla formula). */
    static int totalForLevel(int level) {
        if (level <= 16) {
            return level * level + 6 * level;
        }
        if (level <= 31) {
            return (int) (2.5 * level * level - 40.5 * level + 360);
        }
        return (int) (4.5 * level * level - 162.5 * level + 2220);
    }

    /** Main inventory, armor and offhand all live in Inventory's 41 slots. */
    static int wearDown(Inventory inv) {
        int count = 0;
        for (int i = 0; i < inv.getContainerSize(); i++) {
            if (wear(inv.getItem(i))) {
                count++;
            }
        }
        return count;
    }

    /** Takes 1/7 of max durability off one stack in place, never below 1 left. True if it changed. */
    static boolean wear(ItemStack stack) {
        if (stack.isEmpty() || !stack.isDamageableItem()) {
            return false;
        }
        int max = stack.getMaxDamage();
        int loss = (max + DURABILITY_DIVISOR - 1) / DURABILITY_DIVISOR;
        int target = Math.min(stack.getDamageValue() + loss, max - 1);
        if (target <= stack.getDamageValue()) {
            return false;
        }
        stack.setDamageValue(target);
        return true;
    }

    /** Same for a slot of a mod inventory: change a copy and put it back so the owner saves it. */
    static int wear(net.neoforged.neoforge.items.IItemHandlerModifiable handler) {
        int count = 0;
        for (int i = 0; i < handler.getSlots(); i++) {
            ItemStack copy = handler.getStackInSlot(i).copy();
            if (wear(copy)) {
                handler.setStackInSlot(i, copy);
                count++;
            }
        }
        return count;
    }
}
