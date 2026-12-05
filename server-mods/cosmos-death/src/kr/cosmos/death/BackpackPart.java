package kr.cosmos.death;

import net.minecraft.world.item.ItemStack;
import net.p3pp3rf1y.sophisticatedbackpacks.backpack.BackpackItem;
import net.p3pp3rf1y.sophisticatedbackpacks.backpack.wrapper.BackpackWrapper;

/** Contents of a Sophisticated Backpack. The full inventory handler is used, not the input/output view that upgrades can filter. */
final class BackpackPart {
    private BackpackPart() {}

    static int wear(ItemStack stack) {
        if (stack.isEmpty() || !(stack.getItem() instanceof BackpackItem)) {
            return 0;
        }
        return CosmosDeath.wear(BackpackWrapper.fromStack(stack).getInventoryHandler());
    }
}
