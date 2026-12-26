package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public class HouseHourglassBlock extends Block {
    private static final VoxelShape SHAPE = Block.box(3.0, 0.0, 3.0, 13.0, 16.0, 13.0);
    private final String houseTranslationKey;
    private final String colorCode;
    private final int points;

    public HouseHourglassBlock(String houseTranslationKey, String colorCode, int points) {
        super(BlockBehaviour.Properties.of()
                .noOcclusion()
                .sound(SoundType.GLASS)
                .strength(1.5f)
                .lightLevel(s -> 10));
        this.houseTranslationKey = houseTranslationKey;
        this.colorCode = colorCode;
        this.points = points;
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SHAPE;
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (!level.isClientSide) {
            level.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 0.9f, 1.15f);
            Component coloredHouse = Component.literal(colorCode).append(Component.translatable(houseTranslationKey));
            player.displayClientMessage(Component.translatable("message.hogwarts_core.hourglass", coloredHouse, points), true);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
