package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public class BrassStairSwitchBlock extends HorizontalDirectionalBlock implements EntityBlock {
    private static final VoxelShape SHAPE_N = Block.box(4, 4, 14, 12, 12, 16);
    private static final VoxelShape SHAPE_S = Block.box(4, 4, 0, 12, 12, 2);
    private static final VoxelShape SHAPE_W = Block.box(14, 4, 4, 16, 12, 12);
    private static final VoxelShape SHAPE_E = Block.box(0, 4, 4, 2, 12, 12);

    public BrassStairSwitchBlock(Properties props) {
        super(props);
        this.registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new BrassStairSwitchBlockEntity(pos, state);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        return this.defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return switch (state.getValue(FACING)) {
            case NORTH -> SHAPE_N;
            case SOUTH -> SHAPE_S;
            case WEST -> SHAPE_W;
            default -> SHAPE_E;
        };
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (level.isClientSide) {
            return InteractionResult.SUCCESS;
        }
        ServerLevel sl = (ServerLevel) level;
        StairControllerBlockEntity target = null;
        BlockPos targetPos = null;

        // O(1) direct addressed lookup via BlockEntity (works from both lower AND upper balconies!)
        if (level.getBlockEntity(pos) instanceof BrassStairSwitchBlockEntity sw && sw.hasTarget()) {
            BlockPos tp = sw.getTargetPos();
            if (level.getBlockEntity(tp) instanceof StairControllerBlockEntity be) {
                target = be;
                targetPos = tp;
            }
        }
        // Compact fallback if manually placed in Creative without NBT
        if (target == null) {
            double bestDist = Double.MAX_VALUE;
            for (BlockPos p : BlockPos.betweenClosed(pos.offset(-14, -14, -14), pos.offset(14, 4, 14))) {
                if (level.getBlockEntity(p) instanceof StairControllerBlockEntity be) {
                    double d = p.distSqr(pos);
                    if (d < bestDist) {
                        bestDist = d;
                        target = be;
                        targetPos = p.immutable();
                    }
                }
            }
        }

        level.playSound(null, pos, SoundEvents.LEVER_CLICK, SoundSource.BLOCKS, 0.7f, 1.35f);
        if (target != null && targetPos != null) {
            int status = target.requestShift(sl, targetPos, level.getBlockState(targetPos));
            if (status == 1) {
                level.playSound(null, pos, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 0.45f, 1.55f);
                player.displayClientMessage(Component.literal(
                        "§6[Парадная лестница] §fБарьеры закрываются — через 2 секунды лестница повернётся..."), true);
            } else if (status == -1) {
                player.displayClientMessage(Component.literal(
                        "§e[Парадная лестница] §7Лестница уже движется, дождитесь стыковки..."), true);
            } else {
                player.displayClientMessage(Component.literal(
                        "§7[Парадная лестница] Повторный вызов будет доступен через пару секунд..."), true);
            }
        } else {
            player.displayClientMessage(Component.literal("§7Рядом не найден механизм лестницы."), true);
        }
        return InteractionResult.CONSUME;
    }
}
