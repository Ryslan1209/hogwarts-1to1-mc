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

public class OwlLecternBlockEntity extends BlockEntity {
    private long shimmerUntil = 0L;
    private int speechIndex = 0;

    public OwlLecternBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.OWL_LECTERN_BE.get(), pos, state);
    }

    public void triggerShimmer(long currentGameTime) {
        this.shimmerUntil = currentGameTime + 60L;
        setChanged();
        if (level != null) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), 3);
        }
    }

    public int nextSpeechIndex(int count) {
        int current = Math.floorMod(this.speechIndex, count);
        this.speechIndex = current + 1;
        setChanged();
        return current;
    }

    public long getShimmerUntil() {
        return shimmerUntil;
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        tag.putLong("ShimmerUntil", shimmerUntil);
        tag.putInt("SpeechIndex", speechIndex);
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        shimmerUntil = tag.getLong("ShimmerUntil");
        speechIndex = tag.getInt("SpeechIndex");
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
        return new AABB(
                worldPosition.getX() - 1.5, worldPosition.getY() - 0.2, worldPosition.getZ() - 1.5,
                worldPosition.getX() + 2.5, worldPosition.getY() + 2.8, worldPosition.getZ() + 2.5
        );
    }
}
