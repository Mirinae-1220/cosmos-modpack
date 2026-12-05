package kr.cosmos.death;

import java.util.function.ToIntFunction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.IItemHandlerModifiable;

/**
 * Item storages the player carries: Sophisticated Backpacks, shulker boxes and any other item that holds items
 * (through NeoForge's item handler capability), in the inventory or in Curios slots, nested up to {@link #MAX_DEPTH}
 * deep (a shulker box inside a backpack). Without this, tools and coins kept in them skipped the death penalty.
 * The Lightman's Currency wallet is left out: its coins are cut once through the wallet handler.
 * Mod-specific code sits in separate classes so nothing of theirs loads when a mod is missing.
 */
final class Carried {
    static final int MAX_DEPTH = 3;

    private Carried() {}

    /** Runs {@code action} on every carried storage, innermost first, and returns the sum of its results. */
    static int visit(ServerPlayer player, ToIntFunction<IItemHandlerModifiable> action) {
        int sum = 0;
        Inventory inv = player.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack stack = inv.getItem(i);
            int[] got = scan(stack, action, 0);
            if (got != null) {
                sum += got[0];
                inv.setItem(i, stack);
            }
        }
        if (ModList.get().isLoaded("curios")) {
            IItemHandlerModifiable curios = CuriosPart.equipped(player);
            if (curios != null) {
                sum += visitSlots(curios, action, 0);
            }
        }
        return sum;
    }

    private static int visitSlots(IItemHandlerModifiable handler, ToIntFunction<IItemHandlerModifiable> action, int depth) {
        int sum = 0;
        for (int j = 0; j < handler.getSlots(); j++) {
            ItemStack child = handler.getStackInSlot(j);
            int[] got = scan(child, action, depth);
            if (got != null) {
                sum += got[0];
                // put the (possibly changed) inner storage back so its owner saves it
                handler.setStackInSlot(j, child);
            }
        }
        return sum;
    }

    /** null if the stack holds no items. */
    private static int[] scan(ItemStack stack, ToIntFunction<IItemHandlerModifiable> action, int depth) {
        if (stack.isEmpty() || depth >= MAX_DEPTH) {
            return null;
        }
        if ("lightmanscurrency".equals(BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace())) {
            return null;
        }
        IItemHandlerModifiable handler = handlerOf(stack);
        if (handler == null) {
            return null;
        }
        int sum = visitSlots(handler, action, depth + 1);
        sum += action.applyAsInt(handler);
        return new int[] {sum};
    }

    private static IItemHandlerModifiable handlerOf(ItemStack stack) {
        if (ModList.get().isLoaded("sophisticatedbackpacks") && BackpackPart.isBackpack(stack)) {
            // the full inventory, not the input/output view that upgrades can filter
            return BackpackPart.handler(stack);
        }
        IItemHandler handler = stack.getCapability(Capabilities.ItemHandler.ITEM);
        return handler instanceof IItemHandlerModifiable modifiable ? modifiable : null;
    }
}
