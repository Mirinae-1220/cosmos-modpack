package kr.cosmos.perf;

import java.util.Collections;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.chunk.EmptyLevelChunk;
import net.minecraft.world.level.chunk.LevelChunk;

public final class EmptyChunks {
    private static final Map<Level, LevelChunk> CACHE = Collections.synchronizedMap(new WeakHashMap<>());

    private EmptyChunks() {}

    public static LevelChunk of(Level level) {
        return CACHE.computeIfAbsent(level, l -> new EmptyLevelChunk(l, new ChunkPos(0, 0),
                l.registryAccess().registryOrThrow(Registries.BIOME).getHolderOrThrow(Biomes.PLAINS)));
    }
}
