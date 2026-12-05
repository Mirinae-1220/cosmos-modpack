package kr.cosmos.death;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Right after joining (or changing dimension, or respawning) a modded client can be busy for 30 seconds or more
 * building recipe lists before it sends anything. The player already stands in the world, so mobs kill them
 * before they can see the screen. Vanilla only protects for 3 seconds.
 * Here the player takes no damage and is not targeted until the client shows it is ready: the first time the
 * player moves, turns or attacks. The protection never lasts longer than {@link #MAX_TICKS}.
 */
final class JoinGuard {
    static final int MAX_TICKS = 60 * 20;

    private record Guard(long until, double x, double y, double z, float yRot, float xRot) {}

    private static final Map<UUID, Guard> GUARDS = new ConcurrentHashMap<>();

    private JoinGuard() {}

    static void register() {
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> start(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerChangedDimensionEvent e) -> start(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerRespawnEvent e) -> start(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> GUARDS.remove(e.getEntity().getUUID()));
        NeoForge.EVENT_BUS.addListener(JoinGuard::onTick);
        NeoForge.EVENT_BUS.addListener(JoinGuard::onDamage);
        NeoForge.EVENT_BUS.addListener(JoinGuard::onTarget);
        NeoForge.EVENT_BUS.addListener((AttackEntityEvent e) -> end(e.getEntity(), "attacked"));
    }

    static boolean isGuarded(Entity entity) {
        return entity instanceof ServerPlayer && GUARDS.containsKey(entity.getUUID());
    }

    private static void start(Entity entity) {
        if (!(entity instanceof ServerPlayer p) || p.isSpectator() || p.isCreative()) {
            return;
        }
        GUARDS.put(p.getUUID(), new Guard(p.serverLevel().getGameTime() + MAX_TICKS, p.getX(), p.getY(), p.getZ(), p.getYRot(), p.getXRot()));
    }

    private static void end(Entity entity, String why) {
        if (entity != null && GUARDS.remove(entity.getUUID()) != null) {
            CosmosDeath.LOG.debug("Join protection ended for {}: {}", entity.getName().getString(), why);
        }
    }

    private static void onTick(PlayerTickEvent.Post e) {
        if (!(e.getEntity() instanceof ServerPlayer p)) {
            return;
        }
        Guard g = GUARDS.get(p.getUUID());
        if (g == null) {
            return;
        }
        // The server does not simulate player movement; position and view only change when the client sends them,
        // so any change means the client is running again.
        boolean moved = p.distanceToSqr(g.x, g.y, g.z) > 0.01 || Math.abs(p.getYRot() - g.yRot) > 0.5F || Math.abs(p.getXRot() - g.xRot) > 0.5F;
        if (moved) {
            end(p, "moved");
        } else if (p.serverLevel().getGameTime() >= g.until) {
            end(p, "timeout");
        }
    }

    private static void onDamage(LivingIncomingDamageEvent e) {
        if (isGuarded(e.getEntity())) {
            e.setCanceled(true);
        }
    }

    private static void onTarget(LivingChangeTargetEvent e) {
        if (isGuarded(e.getNewAboutToBeSetTarget())) {
            e.setCanceled(true);
        }
    }

    /** For tests: remaining protection or -1. */
    static long remaining(ServerPlayer p) {
        Guard g = GUARDS.get(p.getUUID());
        return g == null ? -1 : g.until - p.serverLevel().getGameTime();
    }
}
