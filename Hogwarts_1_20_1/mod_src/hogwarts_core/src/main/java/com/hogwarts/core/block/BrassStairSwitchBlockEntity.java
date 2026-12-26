package com.hogwarts.core.block;

import com.hogwarts.core.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

public class BrassStairSwitchBlockEntity extends BlockEntity {
    private boolean hasTarget = false;
    private int targetX = 0;
    private int targetY = 0;
    private int targetZ = 0;

    public BrassStairSwitchBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.BRASS_STAIR_SWITCH_BE.get(), pos, state);
    }

    public boolean hasTarget() {
        return hasTarget;
    }

    public BlockPos getTargetPos() {
        return new BlockPos(targetX, targetY, targetZ);
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        if (hasTarget) {
            tag.putInt("TargetX", targetX);
            tag.putInt("TargetY", targetY);
            tag.putInt("TargetZ", targetZ);
        }
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        if (tag.contains("TargetX") && tag.contains("TargetY") && tag.contains("TargetZ")) {
            hasTarget = true;
            targetX = tag.getInt("TargetX");
            targetY = tag.getInt("TargetY");
            targetZ = tag.getInt("TargetZ");
        }
    }
}
