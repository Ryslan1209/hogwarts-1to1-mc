package com.hogwarts.core.block;

import com.hogwarts.core.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

import java.util.List;

public class StairControllerBlockEntity extends BlockEntity {
    private int interval = 520;      // ~26 seconds pause between shifts
    private int timer = 200;         // staggered initial delay
    private int turnDuration = 80;   // 4.0s for smooth 90-deg Create turn (4 RPM motor / ~3.75 effective RPM)
    private int warnTicks = 0;       // 40-tick (2s) safety gate close warning BEFORE rotation starts
    private int pulseTicks = 0;
    private int lockTicks = 0;
    private int cooldown = 0;
    private int pivotDx = 0;
    private int pivotDy = 2;
    private int pivotDz = 0;
    private String dirAName = "east";
    private String dirBName = "south";
    private int gateSyncCounter = 0;

    public StairControllerBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlocks.STAIR_CONTROLLER_BE.get(), pos, state);
    }

    private static Direction parseDir(String s, Direction def) {
        if ("east".equals(s)) return Direction.EAST;
        if ("west".equals(s)) return Direction.WEST;
        if ("south".equals(s)) return Direction.SOUTH;
        if ("north".equals(s)) return Direction.NORTH;
        return def;
    }

    private boolean isDockedAt(ServerLevel sl, BlockPos pivot, Direction dir) {
        // Verify all 3 top stair treads (dx=9, y=pivotY+8, dz=-1..+1) are physically present!
        Direction side = dir.getClockWise();
        int topY = pivot.getY() + 8;
        int found = 0;
        for (int dz = -1; dz <= 1; dz++) {
            BlockPos tp = new BlockPos(
                    pivot.getX() + dir.getStepX() * 9 + side.getStepX() * dz,
                    topY,
                    pivot.getZ() + dir.getStepZ() * 9 + side.getStepZ() * dz);
            if (sl.getBlockState(tp).is(ModBlocks.CARPETED_LIMESTONE_STAIR.get())) {
                found++;
            }
        }
        return found == 3;
    }

    private void setUpperGate(ServerLevel sl, BlockPos pivot, Direction dir, boolean open) {
        Direction side = dir.getClockWise();
        int gateY = pivot.getY() + 9;
        for (int dz = -1; dz <= 1; dz++) {
            BlockPos gp = new BlockPos(
                    pivot.getX() + dir.getStepX() * 10 + side.getStepX() * dz,
                    gateY,
                    pivot.getZ() + dir.getStepZ() * 10 + side.getStepZ() * dz);
            BlockState gs = sl.getBlockState(gp);
            if (gs.is(ModBlocks.STAIR_SAFETY_GATE.get()) && gs.getValue(StairSafetyGateBlock.OPEN) != open) {
                sl.setBlock(gp, gs.setValue(StairSafetyGateBlock.OPEN, open), 3);
            }
        }
        // When closing, gently step any player standing directly inside the gate 1 block inward onto safe balcony!
        if (!open) {
            BlockPos center = new BlockPos(
                    pivot.getX() + dir.getStepX() * 10,
                    gateY,
                    pivot.getZ() + dir.getStepZ() * 10);
            AABB box = new AABB(center).inflate(1.2, 1.0, 1.2);
            List<Player> players = sl.getEntitiesOfClass(Player.class, box);
            for (Player p : players) {
                p.teleportTo(p.getX() + dir.getStepX() * 1.15, p.getY(), p.getZ() + dir.getStepZ() * 1.15);
            }
        }
    }

    private void syncGatesFromWorld(ServerLevel sl, BlockPos pivot) {
        Direction dA = parseDir(dirAName, Direction.EAST);
        Direction dB = parseDir(dirBName, Direction.SOUTH);
        if (warnTicks > 0 || lockTicks > 0) {
            setUpperGate(sl, pivot, dA, false);
            setUpperGate(sl, pivot, dB, false);
            return;
        }
        // Under ROTATE_NEVER_PLACE (ScrollValue=2), the staircase stays a live ControlledContraptionEntity
        // when docked, so check the bearing's Running + Angle NBT first (falling back to block check when idle).
        BlockEntity bearingBe = sl.getBlockEntity(pivot.below());
        if (bearingBe != null) {
            CompoundTag btag = bearingBe.saveWithoutMetadata();
            if (btag.getBoolean("Running")) {
                float norm = ((btag.getFloat("Angle") % 360.0f) + 360.0f) % 360.0f;
                boolean dockA = (norm < 12.0f || norm > 348.0f);
                boolean dockB = (Math.abs(norm - 90.0f) < 12.0f || Math.abs(norm - 270.0f) < 12.0f);
                setUpperGate(sl, pivot, dA, dockA && !dockB);
                setUpperGate(sl, pivot, dB, dockB && !dockA);
                return;
            }
        }
        boolean dockA = isDockedAt(sl, pivot, dA);
        boolean dockB = isDockedAt(sl, pivot, dB);
        setUpperGate(sl, pivot, dA, dockA && !dockB);
        setUpperGate(sl, pivot, dB, dockB && !dockA);
    }

    public static void serverTick(Level level, BlockPos pos, BlockState state, StairControllerBlockEntity be) {
        if (level.isClientSide) return;
        ServerLevel sl = (ServerLevel) level;
        BlockPos pivot = pos.offset(be.pivotDx, be.pivotDy, be.pivotDz);

        // Periodic verification that upper safety gates strictly match physical docked treads
        be.gateSyncCounter++;
        if (be.gateSyncCounter >= 10) {
            be.gateSyncCounter = 0;
            be.syncGatesFromWorld(sl, pivot);
        }

        if (be.warnTicks > 0) {
            be.warnTicks--;
            if (be.warnTicks == 0) {
                be.executeCreatePulse(sl, pos, level.getBlockState(pos), pivot);
            }
        }

        if (be.pulseTicks > 0) {
            be.pulseTicks--;
            if (be.pulseTicks == 0 && state.getValue(StairControllerBlock.POWERED)) {
                level.setBlock(pos, state.setValue(StairControllerBlock.POWERED, Boolean.FALSE), 3);
                level.updateNeighborsAt(pos, state.getBlock());
            }
        }

        if (be.lockTicks > 0) {
            be.lockTicks--;
            if (be.lockTicks > 8 && be.lockTicks % 16 == 0) {
                level.playSound(null, pivot, SoundEvents.GRINDSTONE_USE, SoundSource.BLOCKS, 0.36f, 0.46f);
                sl.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE,
                        pivot.getX() + 0.5, pivot.getY() + 0.3, pivot.getZ() + 0.5,
                        2, 0.8, 0.1, 0.8, 0.005);
            }
            if (be.lockTicks == 0) {
                level.playSound(null, pivot, SoundEvents.DEEPSLATE_BRICKS_PLACE, SoundSource.BLOCKS, 1.15f, 0.48f);
                level.playSound(null, pivot, SoundEvents.ANVIL_PLACE, SoundSource.BLOCKS, 0.32f, 0.55f);
                be.syncGatesFromWorld(sl, pivot);
            }
        }

        if (be.cooldown > 0) {
            be.cooldown--;
        }

        if (be.interval > 0 && be.warnTicks == 0 && be.lockTicks == 0) {
            if (be.timer > 0) {
                be.timer--;
            } else {
                if (level.hasNearbyAlivePlayer(pivot.getX() + 0.5, pivot.getY() + 0.5, pivot.getZ() + 0.5, 64.0)) {
                    be.requestShift(sl, pos, level.getBlockState(pos));
                }
                be.timer = be.interval;
            }
        }
    }

    /**
     * Request a shift: closes both upper safety gates with a 2-second warning chime before turning!
     * Returns: 1 = started warning/shift, -1 = currently moving/warning, 0 = brief post-dock cooldown.
     */
    public int requestShift(ServerLevel level, BlockPos pos, BlockState state) {
        if (this.warnTicks > 0 || this.lockTicks > 0) {
            return -1;
        }
        if (this.cooldown > 0) {
            return 0;
        }
        BlockPos pivot = pos.offset(this.pivotDx, this.pivotDy, this.pivotDz);
        Direction dA = parseDir(dirAName, Direction.EAST);
        Direction dB = parseDir(dirBName, Direction.SOUTH);
        setUpperGate(level, pivot, dA, false);
        setUpperGate(level, pivot, dB, false);

        this.warnTicks = 40; // exact 2.0s safety gate close warning before pivot starts
        this.cooldown = this.warnTicks + this.turnDuration + 40;
        this.timer = this.interval;

        level.playSound(null, pivot.above(8), SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.BLOCKS, 0.7f, 0.9f);
        setChanged();
        return 1;
    }

    private void executeCreatePulse(ServerLevel level, BlockPos pos, BlockState state, BlockPos pivot) {
        this.pulseTicks = 6;
        this.lockTicks = this.turnDuration + 8; // wait slightly past 80t so Create finishes placing treads
        level.setBlock(pos, state.setValue(StairControllerBlock.POWERED, Boolean.TRUE), 3);
        level.updateNeighborsAt(pos, state.getBlock());

        level.playSound(null, pivot, SoundEvents.PISTON_EXTEND, SoundSource.BLOCKS, 0.75f, 0.45f);
        level.playSound(null, pivot, SoundEvents.GRINDSTONE_USE, SoundSource.BLOCKS, 0.55f, 0.42f);
        level.sendParticles(ParticleTypes.CLOUD,
                pivot.getX() + 0.5, pivot.getY() + 0.4, pivot.getZ() + 0.5,
                6, 1.0, 0.2, 1.0, 0.01);
        setChanged();
    }

    @Override
    protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);
        tag.putInt("Interval", interval);
        tag.putInt("Timer", timer);
        tag.putInt("TurnDuration", turnDuration);
        tag.putInt("WarnTicks", warnTicks);
        tag.putInt("PulseTicks", pulseTicks);
        tag.putInt("LockTicks", lockTicks);
        tag.putInt("Cooldown", cooldown);
        tag.putInt("PivotDx", pivotDx);
        tag.putInt("PivotDy", pivotDy);
        tag.putInt("PivotDz", pivotDz);
        tag.putString("DirA", dirAName);
        tag.putString("DirB", dirBName);
    }

    @Override
    public void load(CompoundTag tag) {
        super.load(tag);
        if (tag.contains("Interval")) interval = tag.getInt("Interval");
        if (tag.contains("Timer")) timer = tag.getInt("Timer");
        if (tag.contains("TurnDuration")) turnDuration = tag.getInt("TurnDuration");
        if (tag.contains("WarnTicks")) warnTicks = tag.getInt("WarnTicks");
        if (tag.contains("PulseTicks")) pulseTicks = tag.getInt("PulseTicks");
        if (tag.contains("LockTicks")) lockTicks = tag.getInt("LockTicks");
        if (tag.contains("Cooldown")) cooldown = tag.getInt("Cooldown");
        if (tag.contains("PivotDx")) pivotDx = tag.getInt("PivotDx");
        if (tag.contains("PivotDy")) pivotDy = tag.getInt("PivotDy");
        if (tag.contains("PivotDz")) pivotDz = tag.getInt("PivotDz");
        if (tag.contains("DirA")) dirAName = tag.getString("DirA");
        if (tag.contains("DirB")) dirBName = tag.getString("DirB");
    }
}
