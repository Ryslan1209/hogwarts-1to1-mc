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
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public class HagridLanternBlock extends Block implements EntityBlock {
    private static final VoxelShape SHAPE = Block.box(4.0, 0.0, 4.0, 12.0, 14.0, 12.0);
    private static final String[] LINES = new String[] {
            "§6[Рубеус Хагрид] §f«Первокурсники! Первокурсники, сюда! Не больше четырёх в лодку!»",
            "§6[Рубеус Хагрид] §f«Все сели? Тогда — вперёд! Осторожнее под аркой Лодочного сарая — пригните головы!»",
            "§6[Рубеус Хагрид] §e«Вон он, глядите... прямо за поворотом — первый вид на замок Хогвартс!»",
            "§6[Рубеус Хагрид] §f«Поднимайтесь по скальной лестнице наверх ко Входному двору — профессор Макгонагалл уже ждёт вас!»"
    };

    public HagridLanternBlock(Properties props) {
        super(props);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new HagridLanternBlockEntity(pos, state);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return SHAPE;
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource rand) {
        if (rand.nextInt(4) == 0) {
            level.addParticle(ParticleTypes.FLAME, pos.getX() + 0.5, pos.getY() + 0.48, pos.getZ() + 0.5, 0.0, 0.005, 0.0);
        }
    }

    @Override
    public InteractionResult use(BlockState state, Level level, BlockPos pos, Player player,
                                 InteractionHand hand, BlockHitResult hit) {
        if (!level.isClientSide && level instanceof ServerLevel srv) {
            srv.playSound(null, pos, SoundEvents.LANTERN_HIT, SoundSource.BLOCKS, 0.9f, 0.95f);
            srv.playSound(null, pos, SoundEvents.CAMPFIRE_CRACKLE, SoundSource.BLOCKS, 0.8f, 1.0f);
            srv.sendParticles(ParticleTypes.FLAME, pos.getX() + 0.5, pos.getY() + 0.65, pos.getZ() + 0.5,
                    10, 0.25, 0.25, 0.25, 0.02);
            int idx = 0;
            if (srv.getBlockEntity(pos) instanceof HagridLanternBlockEntity be) {
                idx = be.nextLineIndex(LINES.length);
            }
            player.sendSystemMessage(Component.literal(LINES[idx]));
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
