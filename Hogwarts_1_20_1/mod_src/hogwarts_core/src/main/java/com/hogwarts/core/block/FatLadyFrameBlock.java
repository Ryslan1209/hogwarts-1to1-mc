package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.Queue;
import java.util.Set;

public class FatLadyFrameBlock extends HorizontalDirectionalBlock {
    public static final BooleanProperty OPEN = BlockStateProperties.OPEN;
    public static final IntegerProperty PART_U = IntegerProperty.create("part_u", 0, 2);
    public static final IntegerProperty PART_V = IntegerProperty.create("part_v", 0, 3);

    private static final VoxelShape SHAPE_N = Block.box(0, 0, 12, 16, 16, 16);
    private static final VoxelShape SHAPE_S = Block.box(0, 0, 0, 16, 16, 4);
    private static final VoxelShape SHAPE_W = Block.box(12, 0, 0, 16, 16, 16);
    private static final VoxelShape SHAPE_E = Block.box(0, 0, 0, 4, 16, 16);

    public FatLadyFrameBlock(Properties props) {
        super(props);
        this.registerDefaultState(this.stateDefinition.any()
                .setValue(FACING, Direction.EAST)
                .setValue(OPEN, Boolean.FALSE)
                .setValue(PART_U, 1)
                .setValue(PART_V, 1));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, OPEN, PART_U, PART_V);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        return this.defaultBlockState()
                .setValue(FACING, ctx.getHorizontalDirection().getOpposite())
                .setValue(OPEN, Boolean.FALSE)
                .setValue(PART_U, 1)
                .setValue(PART_V, 1);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        if (state.getValue(OPEN)) {
            return Shapes.empty();
        }
        return switch (state.getValue(FACING)) {
            case NORTH -> SHAPE_N;
            case SOUTH -> SHAPE_S;
            case WEST -> SHAPE_W;
            default -> SHAPE_E;
        };
    }

    @Override
    public VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        if (state.getValue(OPEN)) {
            return Shapes.empty();
        }
        return getShape(state, level, pos, ctx);
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (level.isClientSide) {
            return InteractionResult.SUCCESS;
        }
        if (state.getValue(OPEN)) {
            return InteractionResult.CONSUME;
        }
        long now = level.getGameTime();
        long asked = player.getPersistentData().getLong("hogwarts_fatlady_asked");
        if (now - asked <= 200L) {
            openDoorGroup((ServerLevel) level, pos, player);
        } else {
            player.getPersistentData().putLong("hogwarts_fatlady_asked", now);
            level.playSound(null, pos, SoundEvents.VILLAGER_AMBIENT, SoundSource.BLOCKS, 0.8f, 1.35f);
            player.sendSystemMessage(Component.literal(
                    "§d[Полная Дама] §fПароль? §7(Напишите «Капут Драконис» в чат или нажмите ПКМ ещё раз)"));
        }
        return InteractionResult.CONSUME;
    }

    public void openDoorGroup(ServerLevel level, BlockPos origin, Player player) {
        Set<BlockPos> visited = collectGroup(level, origin);
        boolean anyChanged = false;
        BlockPos master = origin;
        for (BlockPos p : visited) {
            BlockState st = level.getBlockState(p);
            if (st.getBlock() instanceof FatLadyFrameBlock) {
                if (st.getValue(PART_U) == 1 && st.getValue(PART_V) == 1) {
                    master = p;
                }
                if (!st.getValue(OPEN)) {
                    level.setBlock(p, st.setValue(OPEN, Boolean.TRUE), 3);
                    anyChanged = true;
                }
            }
        }
        if (anyChanged) {
            // Single shared close timer on the master center tile (no duplicate sounds or partial close!)
            level.scheduleTick(master, this, 160);
            level.playSound(null, master, SoundEvents.WOODEN_DOOR_OPEN, SoundSource.BLOCKS, 1.0f, 0.65f);
            level.playSound(null, master, SoundEvents.BOOK_PAGE_TURN, SoundSource.BLOCKS, 0.85f, 0.8f);
            if (player != null) {
                player.sendSystemMessage(Component.literal(
                        "§d[Полная Дама] §f«Капут Драконис» — верно! Проходите. §7(Гостиная Гриффиндора появится в Объекте №4; чтобы выйти обратно, нажмите ПКМ на портрет.)"));
            }
        }
    }

    @Override
    public void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource rand) {
        if (!state.getValue(OPEN)) {
            return;
        }
        Set<BlockPos> group = collectGroup(level, pos);
        // Never slam the portrait shut while a player is standing inside the doorway!
        for (BlockPos p : group) {
            if (!level.getEntitiesOfClass(Player.class, new AABB(p).inflate(0.25)).isEmpty()) {
                level.scheduleTick(pos, this, 40);
                return;
            }
        }
        boolean closedAny = false;
        for (BlockPos p : group) {
            BlockState st = level.getBlockState(p);
            if (st.getBlock() instanceof FatLadyFrameBlock && st.getValue(OPEN)) {
                level.setBlock(p, st.setValue(OPEN, Boolean.FALSE), 3);
                closedAny = true;
            }
        }
        if (closedAny) {
            level.playSound(null, pos, SoundEvents.WOODEN_DOOR_CLOSE, SoundSource.BLOCKS, 0.9f, 0.65f);
        }
    }

    private Set<BlockPos> collectGroup(Level level, BlockPos start) {
        Set<BlockPos> out = new HashSet<>();
        Queue<BlockPos> q = new ArrayDeque<>();
        q.add(start);
        out.add(start);
        while (!q.isEmpty() && out.size() < 32) {
            BlockPos cur = q.poll();
            for (Direction d : Direction.values()) {
                BlockPos n = cur.relative(d);
                if (!out.contains(n) && level.getBlockState(n).getBlock() instanceof FatLadyFrameBlock) {
                    out.add(n);
                    q.add(n);
                }
            }
        }
        return out;
    }
}
