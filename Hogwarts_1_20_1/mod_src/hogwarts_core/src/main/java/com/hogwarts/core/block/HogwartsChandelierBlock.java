package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

public class HogwartsChandelierBlock extends Block implements EntityBlock {
    public static final BooleanProperty GRAND = BooleanProperty.create("grand");
    private static final VoxelShape SELECT_SHAPE = Block.box(2.0, 0.0, 2.0, 14.0, 16.0, 14.0);

    public HogwartsChandelierBlock(Properties props) {
        super(props);
        registerDefaultState(stateDefinition.any().setValue(GRAND, true));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(GRAND);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new HogwartsChandelierBlockEntity(pos, state);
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

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource rand) {
        boolean grand = state.getValue(GRAND);
        double cx = pos.getX() + 0.5;
        double cz = pos.getZ() + 0.5;
        double radius = grand ? 2.625 : 1.5;
        double yLower = pos.getY() + (grand ? 0.92 : 0.85);
        int count = grand ? 3 : 2;
        for (int i = 0; i < count; i++) {
            int seg = rand.nextInt(grand ? 12 : 8);
            double ang = (Math.PI * 2.0 * seg) / (grand ? 12.0 : 8.0);
            double px = cx + Math.cos(ang) * radius;
            double pz = cz + Math.sin(ang) * radius;
            level.addParticle(ParticleTypes.FLAME, px, yLower, pz, 0.0, 0.004, 0.0);
            if (rand.nextInt(8) == 0) {
                level.addParticle(ParticleTypes.SMOKE, px, yLower + 0.08, pz, 0.0, 0.012, 0.0);
            }
        }
        if (grand && rand.nextInt(2) == 0) {
            int seg = rand.nextInt(6);
            double ang = (Math.PI * 2.0 * seg) / 6.0;
            double px = cx + Math.cos(ang) * 1.375;
            double pz = cz + Math.sin(ang) * 1.375;
            level.addParticle(ParticleTypes.FLAME, px, pos.getY() + 2.02, pz, 0.0, 0.004, 0.0);
        }
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (!level.isClientSide && level instanceof ServerLevel srv) {
            boolean grand = state.getValue(GRAND);
            double cx = pos.getX() + 0.5;
            double cz = pos.getZ() + 0.5;
            double radius = grand ? 2.625 : 1.5;
            int candles = grand ? 12 : 8;
            for (int i = 0; i < candles; i++) {
                double ang = (Math.PI * 2.0 * i) / candles;
                double px = cx + Math.cos(ang) * radius;
                double pz = cz + Math.sin(ang) * radius;
                srv.sendParticles(ParticleTypes.FLAME, px, pos.getY() + 0.95, pz, 2, 0.05, 0.08, 0.05, 0.01);
            }
            srv.sendParticles(ParticleTypes.END_ROD, cx, pos.getY() - 0.55, cz, 12, 0.4, 0.4, 0.4, 0.03);
            srv.playSound(null, pos, SoundEvents.FIRECHARGE_USE, SoundSource.BLOCKS, 0.45f, 1.3f);
            player.sendSystemMessage(Component.literal("§6[Люстра Хогвартса] §eСвечи вспыхивают ярким золотым сиянием..."));
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
