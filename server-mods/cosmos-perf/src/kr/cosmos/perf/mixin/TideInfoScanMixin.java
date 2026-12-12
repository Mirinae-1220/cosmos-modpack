package kr.cosmos.perf.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(targets = "com.li64.tide.data.informational.FishingInfoManager")
public abstract class TideInfoScanMixin {
    // Tide 2.1.1 scans blocks around every player each tick and ServerLevel.getBlockState loads unloaded chunks
    // synchronously. Recheck this target when Tide is updated.
    @Redirect(method = "scanForNearbyInformationalBlocks", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/server/level/ServerLevel;getBlockState(Lnet/minecraft/core/BlockPos;)Lnet/minecraft/world/level/block/state/BlockState;"))
    private static BlockState cosmosperf$onlyLoaded(ServerLevel level, BlockPos pos) {
        LevelChunk chunk = level.getChunkSource().getChunkNow(SectionPos.blockToSectionCoord(pos.getX()),
                SectionPos.blockToSectionCoord(pos.getZ()));
        return chunk != null ? chunk.getBlockState(pos) : Blocks.AIR.defaultBlockState();
    }
}
