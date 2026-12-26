package com.hogwarts.core.block;

import com.hogwarts.core.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

public class SortingHatBlockEntity extends BlockEntity {
    private long speakUntil = 0L;

    public SortingHatBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.SORTING_HAT_BE.get(), pos, state);
    }

    public void triggerSpeak(long currentGameTime) {
        this.speakUntil = currentGameTime + 70L;
        setChanged();
        if (level != null) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
        }
    }

    public long getSpeakUntil() {
        return speakUntil;
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        tag.putLong("SpeakUntil", speakUntil);
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        speakUntil = tag.getLong("SpeakUntil");
    }

    @Override
    public CompoundTag getUpdateTag() {
        return saveWithoutMetadata();
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    @Override
    public AABB getRenderBoundingBox() {
        return new AABB(worldPosition).inflate(1.0);
    }
}
