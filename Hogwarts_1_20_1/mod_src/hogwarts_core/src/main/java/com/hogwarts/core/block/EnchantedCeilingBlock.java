package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;

public class EnchantedCeilingBlock extends Block implements EntityBlock {
    public static final BooleanProperty MASTER = BooleanProperty.create("master");

    public EnchantedCeilingBlock(Properties props) {
        super(props);
        registerDefaultState(stateDefinition.any().setValue(MASTER, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(MASTER);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return state.getValue(MASTER) ? new EnchantedCeilingBlockEntity(pos, state) : null;
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource rand) {
        if (rand.nextInt(40) == 0) {
            double x = pos.getX() + rand.nextDouble();
            double y = pos.getY() - 0.18;
            double z = pos.getZ() + rand.nextDouble();
            level.addParticle(ParticleTypes.END_ROD, x, y, z, 0.0, -0.012, 0.0);
        }
    }
}
