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

public class GothicCandelabraBlock extends Block implements EntityBlock {
    private static final VoxelShape SHAPE = Block.box(3.5, 0.0, 3.5, 12.5, 16.0, 12.5);

    public GothicCandelabraBlock(Properties props) {
        super(props);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new GothicCandelabraBlockEntity(pos, state);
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
        if (rand.nextInt(3) == 0) {
            level.addParticle(ParticleTypes.FLAME, cx, pos.getY() + 1.88, cz, 0.0, 0.004, 0.0);
        }
        if (rand.nextInt(2) == 0) {
            int i = rand.nextInt(4);
            double ang = Math.PI * 0.25 + i * Math.PI * 0.5;
            double off = 0.42;
            level.addParticle(ParticleTypes.FLAME,
                    cx + Math.cos(ang) * off, pos.getY() + 1.62, cz + Math.sin(ang) * off,
                    0.0, 0.004, 0.0);
        }
    }
}
