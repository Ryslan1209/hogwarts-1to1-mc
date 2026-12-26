package com.hogwarts.core.block;

import com.hogwarts.core.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

public class HogwartsWallSconceBlockEntity extends BlockEntity {
    public HogwartsWallSconceBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.HOGWARTS_WALL_SCONCE_BE.get(), pos, state);
    }

    @Override
    public AABB getRenderBoundingBox() {
        return new AABB(
                worldPosition.getX() - 0.5, worldPosition.getY() - 0.5, worldPosition.getZ() - 0.5,
                worldPosition.getX() + 1.5, worldPosition.getY() + 1.8, worldPosition.getZ() + 1.5
        );
    }
}
