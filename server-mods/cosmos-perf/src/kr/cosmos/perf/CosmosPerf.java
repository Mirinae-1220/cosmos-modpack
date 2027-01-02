package kr.cosmos.perf;

import com.mojang.logging.LogUtils;
import net.neoforged.fml.common.Mod;

@Mod(CosmosPerf.MODID)
public final class CosmosPerf {
    public static final String MODID = "cosmosperf";

    public CosmosPerf() {
        LogUtils.getLogger().info("cosmos perf: maps and Tide info scan no longer load chunks, Aether generation no longer locks up");
    }
}
