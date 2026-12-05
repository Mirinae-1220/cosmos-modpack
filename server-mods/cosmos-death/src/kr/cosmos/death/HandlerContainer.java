package kr.cosmos.death;

import net.minecraft.world.Container;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.IItemHandlerModifiable;

/**
 * A mod item storage seen as a vanilla Container, so Lightman's Currency can count and take the coins in it.
 * Works on its own copies of the stacks (some storages, like shulker boxes, hand out copies, and the coin code
 * shrinks stacks in place); {@link #flush} writes every slot back afterwards.
 */
final class HandlerContainer implements Container {
    private final IItemHandlerModifiable handler;
    private final ItemStack[] items;

    HandlerContainer(IItemHandlerModifiable handler) {
        this.handler = handler;
        this.items = new ItemStack[handler.getSlots()];
        for (int i = 0; i < items.length; i++) {
            items[i] = handler.getStackInSlot(i).copy();
        }
    }

    void flush() {
        for (int i = 0; i < items.length; i++) {
            if (!ItemStack.matches(items[i], handler.getStackInSlot(i))) {
                handler.setStackInSlot(i, items[i]);
            }
        }
    }

    @Override
    public int getContainerSize() {
        return items.length;
    }

    @Override
    public boolean isEmpty() {
        for (ItemStack s : items) {
            if (!s.isEmpty()) {
                return false;
            }
        }
        return true;
    }

    @Override
    public ItemStack getItem(int slot) {
        return items[slot];
    }

    @Override
    public ItemStack removeItem(int slot, int amount) {
        if (items[slot].isEmpty() || amount <= 0) {
            return ItemStack.EMPTY;
        }
        return items[slot].split(amount);
    }

    @Override
    public ItemStack removeItemNoUpdate(int slot) {
        ItemStack s = items[slot];
        items[slot] = ItemStack.EMPTY;
        return s;
    }

    @Override
    public void setItem(int slot, ItemStack stack) {
        items[slot] = stack;
    }

    @Override
    public int getMaxStackSize() {
        return 64;
    }

    @Override
    public void setChanged() {
    }

    @Override
    public boolean stillValid(Player player) {
        return true;
    }

    @Override
    public void clearContent() {
        java.util.Arrays.fill(items, ItemStack.EMPTY);
    }
}
