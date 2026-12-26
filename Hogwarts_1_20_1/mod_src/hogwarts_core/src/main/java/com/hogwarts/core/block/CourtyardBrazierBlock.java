package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public class CourtyardBrazierBlock extends Block implements EntityBlock {
    private static final VoxelShape SHAPE = Block.box(2.0, 0.0, 2.0, 14.0, 14.0, 14.0);

    public CourtyardBrazierBlock(Properties props) {
        super(props);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new CourtyardBrazierBlockEntity(pos, state);
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE;
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SHAPE;
    }

    @Override
    public VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SHAPE;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource rand) {
        double cx = pos.getX() + 0.5;
        double cz = pos.getZ() + 0.5;
        level.addParticle(ParticleTypes.FLAME,
                cx + (rand.nextDouble() - 0.5) * 0.45,
                pos.getY() + 0.98 + rand.nextDouble() * 0.25,
                cz + (rand.nextDouble() - 0.5) * 0.45,
                0.0, 0.025, 0.0);
        if (rand.nextInt(3) == 0) {
            level.addParticle(ParticleTypes.SMOKE,
                    cx + (rand.nextDouble() - 0.5) * 0.35,
                    pos.getY() + 1.15,
                    cz + (rand.nextDouble() - 0.5) * 0.35,
                    0.0, 0.04, 0.0);
        }
        if (rand.nextInt(10) == 0) {
            level.addParticle(ParticleTypes.LAVA, cx, pos.getY() + 0.92, cz, 0.0, 0.0, 0.0);
        }
    }
}
