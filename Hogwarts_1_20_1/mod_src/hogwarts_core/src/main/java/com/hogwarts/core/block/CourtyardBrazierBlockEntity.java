package com.hogwarts.core.block;

import com.hogwarts.core.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

public class CourtyardBrazierBlockEntity extends BlockEntity {
    public CourtyardBrazierBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.COURTYARD_BRAZIER_BE.get(), pos, state);
    }

    @Override
    public AABB getRenderBoundingBox() {
        return new AABB(
                worldPosition.getX() - 0.8, worldPosition.getY(), worldPosition.getZ() - 0.8,
                worldPosition.getX() + 1.8, worldPosition.getY() + 2.2, worldPosition.getZ() + 1.8
        );
    }
}
