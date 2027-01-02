package kr.cosmos.perf.mixin;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.levelgen.placement.PlacementContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(targets = "com.aetherteam.aether.world.placementmodifier.DungeonBlacklistFilter")
public abstract class AetherDungeonFilterMixin {
    // Aether 1.5.10 looks up dungeons in the live level from a generation worker and can wait forever for a chunk that only
    // this worker could generate, which stops all Aether generation until a restart (The-Aether #2873).
    // Same change as upstream PR #2913. Remove this mixin once an Aether release contains it.
    @Inject(method = "shouldPlace", at = @At("HEAD"), cancellable = true)
    private void cosmosperf$ownChunkOnly(PlacementContext context, RandomSource random, BlockPos pos,
            CallbackInfoReturnable<Boolean> cir) {
        if (context.getLevel() instanceof WorldGenRegion region && ChunkPos.asLong(pos) != region.getCenter().toLong()) {
            cir.setReturnValue(false);
        }
    }

    @Redirect(method = "shouldPlace", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/server/level/ServerLevel;structureManager()Lnet/minecraft/world/level/StructureManager;"))
    private StructureManager cosmosperf$regionStructures(ServerLevel level, PlacementContext context, RandomSource random,
            BlockPos pos) {
        StructureManager manager = level.structureManager();
        return context.getLevel() instanceof WorldGenRegion region ? manager.forWorldGenRegion(region) : manager;
    }
}
