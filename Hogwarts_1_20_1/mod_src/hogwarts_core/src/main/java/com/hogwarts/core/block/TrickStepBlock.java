package com.hogwarts.core.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;

import java.util.function.Supplier;

public class TrickStepBlock extends StairBlock {
    public TrickStepBlock(Supplier<BlockState> state, Properties props) {
        super(state, props);
    }

    @Override
    public void stepOn(Level level, BlockPos pos, BlockState state, Entity entity) {
        super.stepOn(level, pos, state, entity);
        if (level.isClientSide || !(entity instanceof ServerPlayer player)) {
            return;
        }
        if (player.getAbilities().flying) {
            return;
        }
        long now = level.getGameTime();
        long cd = player.getPersistentData().getLong("hogwarts_trick_cd");
        if (now < cd) {
            return;
        }
        player.getPersistentData().putLong("hogwarts_trick_cd", now + 70L);
        player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 24, 3, false, false, false));
        level.playSound(null, pos, SoundEvents.WOODEN_TRAPDOOR_OPEN, SoundSource.BLOCKS, 0.9f, 0.65f);
        level.playSound(null, pos, SoundEvents.STONE_PRESSURE_PLATE_CLICK_OFF, SoundSource.BLOCKS, 0.8f, 0.6f);
        if (level instanceof ServerLevel sl) {
            sl.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state),
                    pos.getX() + 0.5, pos.getY() + 0.65, pos.getZ() + 0.5,
                    12, 0.25, 0.1, 0.25, 0.05);
        }
        player.displayClientMessage(
                Component.literal("§6Ваша нога провалилась в исчезающую ступеньку! Перепрыгните её!"), true);
    }
}
