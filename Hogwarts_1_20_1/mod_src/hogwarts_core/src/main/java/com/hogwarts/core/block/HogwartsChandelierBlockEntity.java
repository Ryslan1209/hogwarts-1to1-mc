package com.hogwarts.core.block;

import com.hogwarts.core.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

public class HogwartsChandelierBlockEntity extends BlockEntity {
    public HogwartsChandelierBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.HOGWARTS_CHANDELIER_BE.get(), pos, state);
    }

    @Override
    public AABB getRenderBoundingBox() {
        return INFINITE_EXTENT_AABB;
    }
}
