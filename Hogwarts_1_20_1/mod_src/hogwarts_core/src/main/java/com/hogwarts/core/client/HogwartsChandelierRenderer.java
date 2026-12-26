package com.hogwarts.core.client;

import com.hogwarts.core.HogwartsCoreMod;
import com.hogwarts.core.block.HogwartsChandelierBlock;
import com.hogwarts.core.block.HogwartsChandelierBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

public class HogwartsChandelierRenderer implements BlockEntityRenderer<HogwartsChandelierBlockEntity> {
    private static final ResourceLocation IRON_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/wrought_iron.png");
    private static final ResourceLocation GOLD_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/hogwarts_gold.png");
    private static final ResourceLocation WAX_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/candle_wax.png");
    private static final ResourceLocation FLAME_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/candle_flame.png");

    public HogwartsChandelierRenderer(BlockEntityRendererProvider.Context ctx) {}

    @Override
    public int getViewDistance() {
        return 160;
    }

    @Override
    public boolean shouldRenderOffScreen(HogwartsChandelierBlockEntity be) {
        return true;
    }

    @Override
    public boolean shouldRender(HogwartsChandelierBlockEntity be, Vec3 camPos) {
        double dx = (be.getBlockPos().getX() + 0.5) - camPos.x;
        double dy = (be.getBlockPos().getY() + 0.5) - camPos.y;
        double dz = (be.getBlockPos().getZ() + 0.5) - camPos.z;
        return (dx * dx + dy * dy + dz * dz) < (160.0 * 160.0);
    }

    @Override
    public void render(HogwartsChandelierBlockEntity be, float partialTick, PoseStack pose,
                       MultiBufferSource buffer, int packedLight, int packedOverlay) {
        boolean grand = be.getBlockState().getValue(HogwartsChandelierBlock.GRAND);
        BlockPos pos = be.getBlockPos();
        float time = (be.getLevel() != null ? be.getLevel().getGameTime() : 0L) + partialTick;
        float phase = (pos.getX() * 17 + pos.getY() * 11 + pos.getZ() * 23) * 0.13f;
        float sway = (float) Math.sin(time * 0.025f + phase) * 0.45f;

        float lowerY = 6.0f;
        float lowerRad = grand ? 42.0f : 24.0f;
        int lowerSegs = grand ? 12 : 8;
        int lowerArms = grand ? 6 : 4;
        float lowerSegLen = (float) (2.0 * lowerRad * Math.tan(Math.PI / lowerSegs)) + 2.2f;

        float upperY = 24.0f;
        float upperRad = 22.0f;
        int upperSegs = 6;
        float upperSegLen = (float) (2.0 * upperRad * Math.tan(Math.PI / upperSegs)) + 2.0f;

        float anchorY = grand ? 32.0f : 22.0f;
        float shaftBot = grand ? -8.0f : -4.0f;

        // Dynamically detect exact ceiling block directly above so continuous chain ALWAYS seats flush!
        float ceilTopPx = grand ? 112.0f : 64.0f;
        if (be.getLevel() != null) {
            for (int dy = 1; dy <= 18; dy++) {
                BlockState above = be.getLevel().getBlockState(pos.above(dy));
                if (!above.isAir() && !above.is(Blocks.LIGHT)) {
                    ceilTopPx = dy * 16.0f;
                    break;
                }
            }
        }
        if (ceilTopPx < anchorY + 4.0f) {
            ceilTopPx = anchorY + 4.0f;
        }

        pose.pushPose();
        // Gentle pendulum sway pivoted strictly from the ceiling anchor plate!
        pose.translate(0.5f, ceilTopPx / 16f, 0.5f);
        pose.mulPose(Axis.ZP.rotationDegrees(sway));
        pose.mulPose(Axis.XP.rotationDegrees(sway * 0.55f));
        pose.translate(-0.5f, -ceilTopPx / 16f, -0.5f);

        // ---- 1. FORGED WROUGHT-IRON FRAME, SPOKES, RINGS & SEAMLESS INTERLOCKED CHAIN ----
        VertexConsumer ironVc = buffer.getBuffer(RenderType.entityCutoutNoCull(IRON_TEX));
        // Central vertical shaft
        BoxRenderer.drawBoxPx(pose, ironVc, 6.2f, shaftBot, 6.2f, 9.8f, anchorY + 2.0f, 9.8f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);

        // Continuous interlocked 3D forged chain links rising straight from hub crown to ceiling rosette!
        int linkIdx = 0;
        for (float cy = anchorY; cy < ceilTopPx - 1.5f; cy += 4.4f) {
            pose.pushPose();
            pose.translate(0.5f, cy / 16f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees((linkIdx % 2 == 0) ? 0f : 90f));
            // Two vertical sides + top/bottom crossbars (6.4 px tall, 2.0 px vertical overlap between links = ZERO gaps!)
            BoxRenderer.drawBoxPx(pose, ironVc, -2.2f, 0.0f, -0.65f, -1.55f, 6.4f, 0.65f,
                    packedLight, packedOverlay, 0.96f, 0.96f, 1f, 1f);
            BoxRenderer.drawBoxPx(pose, ironVc, 1.55f, 0.0f, -0.65f, 2.2f, 6.4f, 0.65f,
                    packedLight, packedOverlay, 0.96f, 0.96f, 1f, 1f);
            BoxRenderer.drawBoxPx(pose, ironVc, -2.2f, 0.0f, -0.65f, 2.2f, 1.2f, 0.65f,
                    packedLight, packedOverlay, 0.88f, 0.88f, 0.94f, 1f);
            BoxRenderer.drawBoxPx(pose, ironVc, -2.2f, 5.2f, -0.65f, 2.2f, 6.4f, 0.65f,
                    packedLight, packedOverlay, 1f, 1f, 1f, 1f);
            pose.popPose();
            linkIdx++;
        }
        // Forged iron ceiling rosette anchor plate pressed flush into beam/stone
        BoxRenderer.drawBoxPx(pose, ironVc, 3.0f, ceilTopPx - 2.4f, 3.0f, 13.0f, ceilTopPx + 0.5f, 13.0f,
                packedLight, packedOverlay, 0.92f, 0.92f, 0.96f, 1f);
        // Sculpted central hub drum
        BoxRenderer.drawBoxPx(pose, ironVc, 3.8f, lowerY - 3.0f, 3.8f, 12.2f, lowerY + 4.5f, 12.2f,
                packedLight, packedOverlay, 0.92f, 0.92f, 0.96f, 1f);
        if (grand) {
            BoxRenderer.drawBoxPx(pose, ironVc, 4.6f, upperY - 2.0f, 4.6f, 11.4f, upperY + 3.0f, 11.4f,
                    packedLight, packedOverlay, 0.92f, 0.92f, 0.96f, 1f);
        }

        // Lower ring iron segments
        for (int i = 0; i < lowerSegs; i++) {
            float ang = (360.0f * i) / lowerSegs;
            pose.pushPose();
            pose.translate(0.5f, lowerY / 16f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees(ang));
            // Outer iron band
            BoxRenderer.drawBoxPx(pose, ironVc, lowerRad - 1.3f, -2.25f, -lowerSegLen * 0.5f,
                    lowerRad + 1.3f, 2.25f, lowerSegLen * 0.5f,
                    packedLight, packedOverlay, 1f, 1f, 1f, 1f);
            pose.popPose();
        }

        // Radial forged spoke arms + angled suspension rods rising to crown collar
        float dySusp = anchorY - (lowerY + 2.0f);
        float suspLen = (float) Math.hypot(lowerRad - 2.0f, dySusp);
        float suspTilt = (float) Math.toDegrees(Math.atan2(lowerRad - 2.0f, dySusp));
        for (int i = 0; i < lowerArms; i++) {
            float ang = (360.0f * i) / lowerArms + (grand ? 15.0f : 45.0f);
            pose.pushPose();
            pose.translate(0.5f, lowerY / 16f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees(ang));
            // Radial arm from central hub to ring
            BoxRenderer.drawBoxPx(pose, ironVc, 3.0f, -1.0f, -1.0f, lowerRad, 1.0f, 1.0f,
                    packedLight, packedOverlay, 0.96f, 0.96f, 1f, 1f);
            // Underside curved gothic brace step
            BoxRenderer.drawBoxPx(pose, ironVc, 5.0f, -3.2f, -0.8f, lowerRad * 0.55f, -1.0f, 0.8f,
                    packedLight, packedOverlay, 0.86f, 0.86f, 0.92f, 1f);
            // Angled suspension chain/rod rising inward toward top crown collar
            pose.pushPose();
            pose.translate((lowerRad - 0.5f) / 16f, 2.0f / 16f, 0.0f);
            pose.mulPose(Axis.ZP.rotationDegrees(suspTilt));
            BoxRenderer.drawBoxPx(pose, ironVc, -0.85f, 0.0f, -0.85f, 0.85f, suspLen, 0.85f,
                    packedLight, packedOverlay, 0.95f, 0.95f, 1f, 1f);
            pose.popPose();
            pose.popPose();
        }

        // Upper crown ring (grand=true only)
        if (grand) {
            for (int i = 0; i < upperSegs; i++) {
                float ang = (360.0f * i) / upperSegs + 30.0f;
                pose.pushPose();
                pose.translate(0.5f, upperY / 16f, 0.5f);
                pose.mulPose(Axis.YP.rotationDegrees(ang));
                BoxRenderer.drawBoxPx(pose, ironVc, upperRad - 1.1f, -1.6f, -upperSegLen * 0.5f,
                        upperRad + 1.1f, 1.6f, upperSegLen * 0.5f,
                        packedLight, packedOverlay, 1f, 1f, 1f, 1f);
                // Radial upper spoke arm
                BoxRenderer.drawBoxPx(pose, ironVc, 2.5f, -0.85f, -0.85f, upperRad, 0.85f, 0.85f,
                        packedLight, packedOverlay, 0.96f, 0.96f, 1f, 1f);
                pose.popPose();
            }
        }

        // ---- 2. BURNISHED GOLD COLLARS, TRIM BANDS, BOBÈCHES & FINIAL ----
        VertexConsumer goldVc = buffer.getBuffer(RenderType.entityCutoutNoCull(GOLD_TEX));
        // Crown collar, ceiling gold boss & lower collar rings
        BoxRenderer.drawBoxPx(pose, goldVc, 5.0f, ceilTopPx - 3.0f, 5.0f, 11.0f, ceilTopPx - 1.2f, 11.0f,
                packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 4.6f, anchorY - 1.8f, 4.6f, 11.4f, anchorY + 1.6f, 11.4f,
                packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 3.2f, lowerY - 3.8f, 3.2f, 12.8f, lowerY - 2.4f, 12.8f,
                packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 3.2f, lowerY + 3.8f, 3.2f, 12.8f, lowerY + 5.2f, 12.8f,
                packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);
        // Sculpted bottom finial cup
        BoxRenderer.drawBoxPx(pose, goldVc, 5.2f, shaftBot - 1.5f, 5.2f, 10.8f, shaftBot + 1.2f, 10.8f,
                packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);

        // Lower ring gold rim accents & candle bobèche saucers
        for (int i = 0; i < lowerSegs; i++) {
            float ang = (360.0f * i) / lowerSegs;
            pose.pushPose();
            pose.translate(0.5f, lowerY / 16f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees(ang));
            // Gold top & bottom rim moldings
            BoxRenderer.drawBoxPx(pose, goldVc, lowerRad - 1.5f, 2.0f, -lowerSegLen * 0.48f,
                    lowerRad + 1.5f, 2.85f, lowerSegLen * 0.48f,
                    packedLight, packedOverlay, 1f, 0.96f, 0.82f, 1f);
            BoxRenderer.drawBoxPx(pose, goldVc, lowerRad - 1.5f, -2.85f, -lowerSegLen * 0.48f,
                    lowerRad + 1.5f, -2.0f, lowerSegLen * 0.48f,
                    packedLight, packedOverlay, 1f, 0.92f, 0.74f, 1f);
            // Ornate gilded bobèche saucer under candle
            BoxRenderer.drawBoxPx(pose, goldVc, lowerRad - 2.6f, 2.7f, -2.6f,
                    lowerRad + 2.6f, 3.7f, 2.6f,
                    packedLight, packedOverlay, 1f, 0.96f, 0.82f, 1f);
            // Small hanging gold drop tassel under each candle
            BoxRenderer.drawBoxPx(pose, goldVc, lowerRad - 0.8f, -5.0f, -0.8f,
                    lowerRad + 0.8f, -2.8f, 0.8f,
                    packedLight, packedOverlay, 1f, 0.92f, 0.74f, 1f);
            pose.popPose();
        }
        if (grand) {
            for (int i = 0; i < upperSegs; i++) {
                float ang = (360.0f * i) / upperSegs + 30.0f;
                pose.pushPose();
                pose.translate(0.5f, upperY / 16f, 0.5f);
                pose.mulPose(Axis.YP.rotationDegrees(ang));
                BoxRenderer.drawBoxPx(pose, goldVc, upperRad - 1.3f, 1.4f, -upperSegLen * 0.48f,
                        upperRad + 1.3f, 2.15f, upperSegLen * 0.48f,
                        packedLight, packedOverlay, 1f, 0.96f, 0.82f, 1f);
                BoxRenderer.drawBoxPx(pose, goldVc, upperRad - 2.3f, 2.0f, -2.3f,
                        upperRad + 2.3f, 3.0f, 2.3f,
                        packedLight, packedOverlay, 1f, 0.96f, 0.82f, 1f);
                pose.popPose();
            }
        }

        // ---- 3. IVORY BEESWAX CANDLES (FULL_BRIGHT warm glow) ----
        VertexConsumer waxVc = buffer.getBuffer(RenderType.entityCutoutNoCull(WAX_TEX));
        for (int i = 0; i < lowerSegs; i++) {
            float ang = (360.0f * i) / lowerSegs;
            float ch = 6.2f + ((i % 3) * 0.9f);
            pose.pushPose();
            pose.translate(0.5f, lowerY / 16f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees(ang));
            BoxRenderer.drawBoxPx(pose, waxVc, lowerRad - 1.25f, 3.7f, -1.25f,
                    lowerRad + 1.25f, 3.7f + ch, 1.25f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.96f, 0.86f, 1.0f);
            BoxRenderer.drawBoxPx(pose, waxVc, lowerRad - 1.5f, 3.7f + ch - 1.4f, -1.4f,
                    lowerRad + 1.4f, 3.7f + ch - 0.1f, 1.5f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 0.96f, 0.90f, 0.76f, 1.0f);
            pose.popPose();
        }
        if (grand) {
            for (int i = 0; i < upperSegs; i++) {
                float ang = (360.0f * i) / upperSegs + 30.0f;
                float ch = 5.8f + ((i % 2) * 1.1f);
                pose.pushPose();
                pose.translate(0.5f, upperY / 16f, 0.5f);
                pose.mulPose(Axis.YP.rotationDegrees(ang));
                BoxRenderer.drawBoxPx(pose, waxVc, upperRad - 1.15f, 3.0f, -1.15f,
                        upperRad + 1.15f, 3.0f + ch, 1.15f,
                        LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.96f, 0.86f, 1.0f);
                pose.popPose();
            }
        }

        // ---- 4. ANIMATED FULL_BRIGHT FLICKERING FLAMES & GLOWING AMBER CRYSTAL DROP ----
        VertexConsumer flameVc = buffer.getBuffer(RenderType.entityCutoutNoCull(FLAME_TEX));
        // Central hanging glowing amber crystal drop
        float crysGlow = 0.92f + 0.08f * (float) Math.sin(time * 0.12f + phase);
        BoxRenderer.drawBoxPx(pose, flameVc, 6.2f, shaftBot - 5.2f, 6.2f, 9.8f, shaftBot - 1.5f, 9.8f,
                LightTexture.FULL_BRIGHT, packedOverlay, 1.0f * crysGlow, 0.78f * crysGlow, 0.28f * crysGlow, 1.0f);
        BoxRenderer.drawBoxPx(pose, flameVc, 7.0f, shaftBot - 7.0f, 7.0f, 9.0f, shaftBot - 5.2f, 9.0f,
                LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.94f, 0.65f, 1.0f);

        for (int i = 0; i < lowerSegs; i++) {
            float ang = (360.0f * i) / lowerSegs;
            float ch = 6.2f + ((i % 3) * 0.9f);
            float flick = 0.88f + 0.22f * (float) Math.sin(time * (0.38f + (i % 4) * 0.09f) + phase + i * 1.7f);
            float fh = 2.8f * flick;
            pose.pushPose();
            pose.translate(0.5f, lowerY / 16f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees(ang));
            BoxRenderer.drawBoxPx(pose, flameVc, lowerRad - 0.85f, 3.7f + ch + 0.2f, -0.85f,
                    lowerRad + 0.85f, 3.7f + ch + 0.2f + fh, 0.85f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.80f, 0.26f, 1.0f);
            BoxRenderer.drawBoxPx(pose, flameVc, lowerRad - 0.45f, 3.7f + ch + 0.6f, -0.45f,
                    lowerRad + 0.45f, 3.7f + ch + 0.6f + fh * 0.78f, 0.45f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.97f, 0.80f, 1.0f);
            pose.popPose();
        }
        if (grand) {
            for (int i = 0; i < upperSegs; i++) {
                float ang = (360.0f * i) / upperSegs + 30.0f;
                float ch = 5.8f + ((i % 2) * 1.1f);
                float flick = 0.88f + 0.22f * (float) Math.sin(time * (0.42f + (i % 3) * 0.11f) + phase + i * 2.3f);
                float fh = 2.6f * flick;
                pose.pushPose();
                pose.translate(0.5f, upperY / 16f, 0.5f);
                pose.mulPose(Axis.YP.rotationDegrees(ang));
                BoxRenderer.drawBoxPx(pose, flameVc, upperRad - 0.8f, 3.0f + ch + 0.2f, -0.8f,
                        upperRad + 0.8f, 3.0f + ch + 0.2f + fh, 0.8f,
                        LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.80f, 0.26f, 1.0f);
                BoxRenderer.drawBoxPx(pose, flameVc, upperRad - 0.42f, 3.0f + ch + 0.55f, -0.42f,
                        upperRad + 0.42f, 3.0f + ch + 0.55f + fh * 0.78f, 0.42f,
                        LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.97f, 0.80f, 1.0f);
                pose.popPose();
            }
        }

        pose.popPose();
    }
}
