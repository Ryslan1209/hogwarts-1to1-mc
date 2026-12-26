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
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

public class FloatingCandleBlock extends Block implements EntityBlock {
    private static final VoxelShape SELECT_SHAPE = Block.box(2.0, 1.0, 2.0, 14.0, 15.0, 14.0);

    public FloatingCandleBlock(Properties props) {
        super(props);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new FloatingCandleBlockEntity(pos, state);
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE;
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SELECT_SHAPE;
    }

    @Override
    public VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return Shapes.empty();
    }

    public static float bobOffset(BlockPos pos, float time, int idx) {
        long h = pos.getX() * 341873128712L + pos.getY() * 132897987541L + pos.getZ() * 42317861L + idx * 1973L;
        float phase = (float) ((h & 0xFFFF) / 65535.0 * Math.PI * 2.0);
        float speed = 0.055f + idx * 0.011f;
        return (float) Math.sin(time * speed + phase) * 0.14f;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource rand) {
        double x = pos.getX();
        double y = pos.getY();
        double z = pos.getZ();
        float t = level.getGameTime();
        if (rand.nextInt(3) == 0) {
            float dy = bobOffset(pos, t, 0);
            level.addParticle(ParticleTypes.FLAME, x + 0.3125, y + 0.78 + dy, z + 0.34375, 0.0, 0.004, 0.0);
        }
        if (rand.nextInt(3) == 0) {
            float dy = bobOffset(pos, t, 1);
            level.addParticle(ParticleTypes.FLAME, x + 0.6875, y + 0.94 + dy, z + 0.4375, 0.0, 0.004, 0.0);
        }
        if (rand.nextInt(3) == 0) {
            float dy = bobOffset(pos, t, 2);
            level.addParticle(ParticleTypes.FLAME, x + 0.46875, y + 0.62 + dy, z + 0.71875, 0.0, 0.004, 0.0);
        }
        if (rand.nextInt(20) == 0) {
            float dy = bobOffset(pos, t, 1);
            level.addParticle(ParticleTypes.SMOKE, x + 0.6875, y + 0.98 + dy, z + 0.4375, 0.0, 0.01, 0.0);
        }
    }
}
