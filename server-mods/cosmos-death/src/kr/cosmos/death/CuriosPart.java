package kr.cosmos.death;

import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.CuriosApi;

/** Curios slots: worn items lose durability like armor, and what sits there (a backpack on the back) is handed back for the backpack pass. */
final class CuriosPart {
    private CuriosPart() {}

    static int wear(ServerPlayer player, List<ItemStack> carried) {
        return CuriosApi.getCuriosInventory(player).map(curios -> {
            var handler = curios.getEquippedCurios();
            int count = CosmosDeath.wear(handler);
            for (int i = 0; i < handler.getSlots(); i++) {
                carried.add(handler.getStackInSlot(i));
            }
            return count;
        }).orElse(0);
    }
}
