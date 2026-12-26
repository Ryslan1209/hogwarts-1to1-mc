package com.hogwarts.core.block;

import com.hogwarts.core.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

public class HagridLanternBlockEntity extends BlockEntity {
    private int lineIndex = 0;

    public HagridLanternBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.HAGRID_LANTERN_BE.get(), pos, state);
    }

    public int nextLineIndex(int count) {
        int current = Math.floorMod(this.lineIndex, count);
        this.lineIndex = current + 1;
        setChanged();
        return current;
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        tag.putInt("LineIndex", lineIndex);
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        lineIndex = tag.getInt("LineIndex");
    }
}
