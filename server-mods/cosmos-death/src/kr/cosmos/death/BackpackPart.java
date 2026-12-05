package kr.cosmos.death;

import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.IItemHandlerModifiable;
import net.p3pp3rf1y.sophisticatedbackpacks.backpack.BackpackItem;
import net.p3pp3rf1y.sophisticatedbackpacks.backpack.wrapper.BackpackWrapper;

/** Sophisticated Backpacks: only loaded when the mod is present. */
final class BackpackPart {
    private BackpackPart() {}

    static boolean isBackpack(ItemStack stack) {
        return stack.getItem() instanceof BackpackItem;
    }

    static IItemHandlerModifiable handler(ItemStack stack) {
        return BackpackWrapper.fromStack(stack).getInventoryHandler();
    }
}
