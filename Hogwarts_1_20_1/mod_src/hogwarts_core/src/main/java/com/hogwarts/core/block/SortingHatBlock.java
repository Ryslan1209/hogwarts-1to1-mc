package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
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
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public class SortingHatBlock extends HorizontalDirectionalBlock implements EntityBlock {
    private static final VoxelShape SHAPE = Block.box(1.5, 0.0, 1.5, 14.5, 16.0, 14.5);

    private static final String[][] HOUSES = new String[][] {
            { "§c§lГРИФФИНДОР!", "§6[Распределяющая шляпа] §f«Хм-м... отвага в сердце, дерзость и благородство! Я точно знаю, куда тебя отправить... §c§lГРИФФИНДОР!§f»" },
            { "§2§lСЛИЗЕРИН!", "§6[Распределяющая шляпа] §f«Ого, какие амбиции, острый ум и жажда величия! Нет сомнений... §2§lСЛИЗЕРИН!§f»" },
            { "§9§lКОГТЕВРАН!", "§6[Распределяющая шляпа] §f«Блестящий разум, тяга к тайнам и редкая мудрость... Путь твой ясен — §9§lКОГТЕВРАН!§f»" },
            { "§e§lПУФФЕНДУЙ!", "§6[Распределяющая шляпа] §f«Верность, честное сердце и непоколебимое упорство! Твой дом здесь — §e§lПУФФЕНДУЙ!§f»" }
    };

    public SortingHatBlock(Properties props) {
        super(props);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.SOUTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new SortingHatBlockEntity(pos, state);
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SHAPE;
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (!level.isClientSide && level instanceof ServerLevel srv) {
            if (srv.getBlockEntity(pos) instanceof SortingHatBlockEntity be) {
                be.triggerSpeak(srv.getGameTime());
            }
            int idx = srv.random.nextInt(HOUSES.length);
            srv.playSound(null, pos, SoundEvents.ENCHANTMENT_TABLE_USE, SoundSource.BLOCKS, 1.0f, 1.0f);
            srv.playSound(null, pos, SoundEvents.PLAYER_LEVELUP, SoundSource.BLOCKS, 0.75f, 1.2f);
            srv.sendParticles(ParticleTypes.ENCHANT, pos.getX() + 0.5, pos.getY() + 0.9, pos.getZ() + 0.5,
                    34, 0.5, 0.4, 0.5, 0.14);
            srv.sendParticles(ParticleTypes.END_ROD, pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5,
                    16, 0.4, 0.35, 0.4, 0.05);
            player.sendSystemMessage(Component.literal(HOUSES[idx][1]));
            player.displayClientMessage(Component.literal("§6Твой факультет: " + HOUSES[idx][0]), true);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
