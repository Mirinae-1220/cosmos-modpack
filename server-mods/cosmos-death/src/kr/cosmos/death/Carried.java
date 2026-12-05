package kr.cosmos.death;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.ModList;

/**
 * Items the player carries outside the 41 vanilla slots: Curios slots (rings, the backpack on the back)
 * and the contents of every Sophisticated Backpack the player carries. Without this, a tool kept in a
 * backpack skipped the death penalty.
 * The mod-specific code sits in separate classes so nothing of theirs loads when a mod is missing.
 */
final class Carried {
    private Carried() {}

    static int wear(ServerPlayer player) {
        int count = 0;
        List<ItemStack> carried = new ArrayList<>();
        Inventory inv = player.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            carried.add(inv.getItem(i));
        }
        if (ModList.get().isLoaded("curios")) {
            count += CuriosPart.wear(player, carried);
        }
        if (ModList.get().isLoaded("sophisticatedbackpacks")) {
            for (ItemStack stack : carried) {
                count += BackpackPart.wear(stack);
            }
        }
        return count;
    }
}
