package kr.cosmos.death;

import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.items.IItemHandlerModifiable;
import top.theillusivec4.curios.api.CuriosApi;

/** Curios slots (rings, the backpack on the back): only loaded when the mod is present. */
final class CuriosPart {
    private CuriosPart() {}

    static IItemHandlerModifiable equipped(ServerPlayer player) {
        return CuriosApi.getCuriosInventory(player).map(c -> c.getEquippedCurios()).orElse(null);
    }
}
