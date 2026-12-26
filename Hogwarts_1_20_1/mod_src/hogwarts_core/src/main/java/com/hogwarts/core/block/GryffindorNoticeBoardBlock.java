package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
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
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public class GryffindorNoticeBoardBlock extends HorizontalDirectionalBlock {
    private static final VoxelShape SHAPE_SOUTH = Block.box(1.0, 1.0, 0.0, 15.0, 15.0, 2.5);
    private static final VoxelShape SHAPE_NORTH = Block.box(1.0, 1.0, 13.5, 15.0, 15.0, 16.0);
    private static final VoxelShape SHAPE_EAST  = Block.box(0.0, 1.0, 1.0, 2.5, 15.0, 15.0);
    private static final VoxelShape SHAPE_WEST  = Block.box(13.5, 1.0, 1.0, 16.0, 15.0, 15.0);

    private static final String[] NOTICES = new String[] {
            "§c[Объявление · Квиддич] §fОтбор в команду Гриффиндора состоится в субботу на рассвете! Приносите свои мётлы. §7— Оливер Вуд",
            "§c[Объявление · Хогсмид] §fНапоминаем: разрешения на поход в деревню Хогсмид сдать профессору Макгонагалл до пятницы!",
            "§c[Объявление · Розыск] §fПропала жаба Тревор! Если увидите — пожалуйста, верните Невиллу Долгопупсу в спальню мальчиков.",
            "§c[Объявление · Фред и Джордж] §e«Всевозможные волшебные вредилки»: новые блевательные батончики и забастовочные завтраки — строго по секрету после отбоя!",
            "§c[Объявление · Декан] §fУченикам запрещено покидать Башню Гриффиндора после 21:00. Нарушение карается снятием очков факультета. §7— Профессор Макгонагалл"
    };

    public GryffindorNoticeBoardBlock(Properties props) {
        super(props);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.WEST));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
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
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (!level.isClientSide) {
            int idx = Math.floorMod(player.getPersistentData().getInt("hogwarts_gf_notice_idx"), NOTICES.length);
            player.getPersistentData().putInt("hogwarts_gf_notice_idx", idx + 1);
            level.playSound(null, pos, SoundEvents.BOOK_PAGE_TURN, SoundSource.BLOCKS, 0.9f, 1.0f);
            player.sendSystemMessage(Component.literal(NOTICES[idx]));
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
