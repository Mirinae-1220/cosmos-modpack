package kr.cosmos.death;

import io.github.lightman314.lightmanscurrency.api.capability.money.IMoneyHandler;
import io.github.lightman314.lightmanscurrency.api.money.MoneyAPI;
import io.github.lightman314.lightmanscurrency.api.money.bank.IBankAccount;
import io.github.lightman314.lightmanscurrency.api.money.bank.reference.BankReference;
import io.github.lightman314.lightmanscurrency.api.money.bank.reference.builtin.PlayerBankReference;
import io.github.lightman314.lightmanscurrency.api.money.value.MoneyValue;
import io.github.lightman314.lightmanscurrency.api.money.value.builtin.CoinValue;
import io.github.lightman314.lightmanscurrency.common.gamerule.ModGameRules;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.GameRules;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerPlayer;

import io.github.lightman314.lightmanscurrency.common.items.WalletItem;
import io.github.lightman314.lightmanscurrency.common.items.data.WalletDataWrapper;
import net.minecraft.world.Container;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.List;

/** Only loaded when Lightman's Currency is present. */
final class Coins {
    private Coins() {
    }

    /** The wallet must stay with the player (the coin cut happens in {@link #take}), and nothing may drop on top of it. */
    static void keepWallet(MinecraftServer server) {
        GameRules rules = server.getGameRules();
        if (!rules.getRule(ModGameRules.KEEP_WALLET).get()) {
            rules.getRule(ModGameRules.KEEP_WALLET).set(true, server);
            CosmosDeath.LOG.info("keepWallet was off; turned it on");
        }
        if (rules.getRule(ModGameRules.COIN_DROP_PERCENT).get() != 0) {
            rules.getRule(ModGameRules.COIN_DROP_PERCENT).set(0, server);
            CosmosDeath.LOG.info("coinDropPercent set to 0");
        }
    }

    /** Destroys {@code percent}% of the wallet, loose inventory coins, coins in carried storages and the personal bank account. Returns what was lost, or null if nothing. */
    static Component take(ServerPlayer player, int percent) {
        List<MoneyValue> lost = new ArrayList<>();
        // Loose coins first, then the wallet: change the wallet cannot hold spills into the inventory,
        // and must not be cut a second time. Only the 36 main slots are offered, so change never lands
        // in armor or offhand slots; change that does not fit is dropped at the (respawned) player.
        takeFrom(MoneyAPI.getApi().GetContainersMoneyHandler(new MainInventory(player.getInventory()), player), percent, lost);
        // coins kept in backpacks, shulker boxes and other carried storages, and in spare wallets kept there
        Carried.visit(player, h -> {
            HandlerContainer box = new HandlerContainer(h);
            takeFrom(MoneyAPI.getApi().GetContainersMoneyHandler(box, player), percent, lost);
            box.flush();
            for (int i = 0; i < h.getSlots(); i++) {
                ItemStack wallet = h.getStackInSlot(i).copy();
                if (cutSpareWallet(wallet, player, percent, lost)) {
                    h.setStackInSlot(i, wallet);
                }
            }
            return 0;
        });
        // spare wallets in the inventory (the equipped one lives in the wallet slot and is handled below)
        Inventory inv = player.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            cutSpareWallet(inv.getItem(i), player, percent, lost);
        }
        takeFrom(MoneyAPI.getApi().GetPlayersMoneyHandler(player), percent, lost);

        BankReference ref = PlayerBankReference.of(player);
        IBankAccount account = ref == null ? null : ref.get();
        if (account != null) {
            for (MoneyValue value : List.copyOf(account.getMoneyStorage().allValues())) {
                if (!isCoin(value)) {
                    continue;
                }
                MoneyValue cut = value.percentageOfValue(percent);
                if (!cut.isEmpty()) {
                    add(lost, account.withdrawMoney(cut));
                }
            }
            account.markDirty();
        }
        if (lost.isEmpty()) {
            return null;
        }
        MutableComponent text = Component.empty();
        for (int i = 0; i < lost.size(); i++) {
            if (i > 0) {
                text.append(" + ");
            }
            text.append(lost.get(i).getText());
        }
        return text;
    }

    /** Cuts the coins inside a wallet item that is not the equipped one. Changes the stack in place. */
    private static boolean cutSpareWallet(ItemStack stack, ServerPlayer player, int percent, List<MoneyValue> lost) {
        if (stack.isEmpty() || !WalletItem.isWallet(stack) || WalletItem.isEmpty(stack)) {
            return false;
        }
        WalletDataWrapper data = WalletItem.getDataWrapper(stack);
        Container contents = data.getContents();
        takeFrom(MoneyAPI.getApi().GetContainersMoneyHandler(contents, player), percent, lost);
        data.setContents(contents, player);
        return true;
    }

    /**
     * Lightman's Currency also defines an "emeralds" money chain (emeralds and emerald blocks count as money in its
     * money handlers). Those are trade goods here, not coins, so the death cut leaves them alone.
     */
    static boolean isCoin(MoneyValue value) {
        return !(value instanceof CoinValue coin) || !"emeralds".equals(coin.getChain());
    }

    private static void takeFrom(IMoneyHandler handler, int percent, List<MoneyValue> lost) {
        for (MoneyValue value : List.copyOf(handler.getStoredMoney().allValues())) {
            if (!isCoin(value)) {
                continue;
            }
            MoneyValue cut = value.percentageOfValue(percent);
            if (cut.isEmpty()) {
                continue;
            }
            // extractMoney returns the part it could NOT take
            MoneyValue left = handler.extractMoney(cut, false);
            add(lost, left.isEmpty() ? cut : cut.subtractValue(left));
        }
    }

    private static void add(List<MoneyValue> lost, MoneyValue value) {
        if (value == null || value.isEmpty()) {
            return;
        }
        for (int i = 0; i < lost.size(); i++) {
            if (lost.get(i).sameType(value)) {
                lost.set(i, lost.get(i).addValue(value));
                return;
            }
        }
        lost.add(value);
    }
}
