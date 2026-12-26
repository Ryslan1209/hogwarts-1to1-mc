package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

public class HogwartsWallSconceBlock extends HorizontalDirectionalBlock implements EntityBlock {
    private static final VoxelShape SHAPE_SOUTH = Block.box(3.0, 2.0, 0.0, 13.0, 15.0, 8.5);
    private static final VoxelShape SHAPE_NORTH = Block.box(3.0, 2.0, 7.5, 13.0, 15.0, 16.0);
    private static final VoxelShape SHAPE_EAST  = Block.box(0.0, 2.0, 3.0, 8.5, 15.0, 13.0);
    private static final VoxelShape SHAPE_WEST  = Block.box(7.5, 2.0, 3.0, 16.0, 15.0, 13.0);

    public HogwartsWallSconceBlock(Properties props) {
        super(props);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.SOUTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new HogwartsWallSconceBlockEntity(pos, state);
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        Direction clicked = ctx.getClickedFace();
        if (clicked.getAxis().isHorizontal()) {
            return defaultBlockState().setValue(FACING, clicked);
        }
        return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return switch (state.getValue(FACING)) {
            case NORTH -> SHAPE_NORTH;
            case EAST -> SHAPE_EAST;
            case WEST -> SHAPE_WEST;
            default -> SHAPE_SOUTH;
        };
    }

    @Override
    public VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return Shapes.empty();
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource rand) {
        if (rand.nextInt(2) != 0) {
            return;
        }
        Direction facing = state.getValue(FACING);
        // Twin candle local offsets (dx, dy, dz) in south-facing frame: (-3, +13.2, +6) and (+3, +13.2, +6) px from center
        float lat = (rand.nextBoolean() ? -3.0f : 3.0f) / 16.0f;
        float out = -2.2f / 16.0f;
        double dx = switch (facing) {
            case SOUTH -> lat;
            case NORTH -> -lat;
            case EAST -> out;
            case WEST -> -out;
            default -> lat;
        };
        double dz = switch (facing) {
            case SOUTH -> out;
            case NORTH -> -out;
            case EAST -> -lat;
            case WEST -> lat;
            default -> out;
        };
        level.addParticle(ParticleTypes.FLAME,
                pos.getX() + 0.5 + dx, pos.getY() + 0.88, pos.getZ() + 0.5 + dz,
                0.0, 0.004, 0.0);
    }
}
