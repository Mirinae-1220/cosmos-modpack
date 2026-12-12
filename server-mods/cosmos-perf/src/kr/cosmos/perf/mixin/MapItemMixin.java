package kr.cosmos.perf.mixin;

import kr.cosmos.perf.EmptyChunks;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.chunk.LevelChunk;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(MapItem.class)
public abstract class MapItemMixin {
    // A held map redraws up to 128 blocks around the player, past view-distance 7, and vanilla Level.getChunk
    // then loads or generates those chunks on the server thread (12-08~12-10 stall dumps). Chunks that are not
    // fully loaded yet are skipped; their pixels are drawn once the chunk is loaded normally. getChunkNow never
    // waits, unlike hasChunk, which also answers true for chunks that are still loading.
    @Redirect(method = "update", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/Level;getChunk(II)Lnet/minecraft/world/level/chunk/LevelChunk;"))
    private LevelChunk cosmosperf$onlyLoaded(Level level, int x, int z) {
        LevelChunk chunk = level.getChunkSource().getChunkNow(x, z);
        return chunk != null ? chunk : EmptyChunks.of(level);
    }
}
