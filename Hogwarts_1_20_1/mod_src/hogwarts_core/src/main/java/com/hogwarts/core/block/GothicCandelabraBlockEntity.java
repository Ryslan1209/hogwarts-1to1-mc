package com.hogwarts.core.block;

import com.hogwarts.core.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

public class GothicCandelabraBlockEntity extends BlockEntity {
    public GothicCandelabraBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.GOTHIC_CANDELABRA_BE.get(), pos, state);
    }

    @Override
    public AABB getRenderBoundingBox() {
        return new AABB(
                worldPosition.getX() - 1.0, worldPosition.getY(), worldPosition.getZ() - 1.0,
                worldPosition.getX() + 2.0, worldPosition.getY() + 2.5, worldPosition.getZ() + 2.0
        );
    }
}
