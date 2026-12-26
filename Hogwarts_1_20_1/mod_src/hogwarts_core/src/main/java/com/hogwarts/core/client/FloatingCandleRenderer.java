package com.hogwarts.core.client;

import com.hogwarts.core.HogwartsCoreMod;
import com.hogwarts.core.block.FloatingCandleBlock;
import com.hogwarts.core.block.FloatingCandleBlockEntity;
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

public class FloatingCandleRenderer implements BlockEntityRenderer<FloatingCandleBlockEntity> {
    private static final ResourceLocation WAX_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/candle_wax.png");
    private static final ResourceLocation FLAME_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/candle_flame.png");

    // 3 staggered candles per cluster: (cx_px, y0_px, y1_px, cz_px, radius_px)
    private static final float[][] CANDLES = new float[][] {
            { 5.0f,  4.0f, 11.2f, 5.5f, 1.15f },
            { 11.0f, 6.2f, 14.0f, 7.0f, 1.20f },
            { 7.5f,  2.0f,  8.6f, 11.5f, 1.10f },
    };

    public FloatingCandleRenderer(BlockEntityRendererProvider.Context ctx) {}

    @Override
    public int getViewDistance() {
        return 96;
    }

    @Override
    public void render(FloatingCandleBlockEntity be, float partialTick, PoseStack pose,
                       MultiBufferSource buffer, int packedLight, int packedOverlay) {
        BlockPos pos = be.getBlockPos();
        float time = (be.getLevel() != null ? be.getLevel().getGameTime() : 0L) + partialTick;

        VertexConsumer waxVc = buffer.getBuffer(RenderType.entityCutoutNoCull(WAX_TEX));
        for (int i = 0; i < CANDLES.length; i++) {
            float cx = CANDLES[i][0];
            float y0 = CANDLES[i][1];
            float y1 = CANDLES[i][2];
            float cz = CANDLES[i][3];
            float rad = CANDLES[i][4];

            float bob = FloatingCandleBlock.bobOffset(pos, time, i);
            float sway = (float) Math.sin(time * (0.032f + i * 0.008f) + (pos.getX() * 13 + pos.getZ() * 7 + i * 2.1f)) * 2.4f;

            pose.pushPose();
            pose.translate(cx / 16f, (y0 + (y1 - y0) * 0.5f) / 16f + bob, cz / 16f);
            pose.mulPose(Axis.ZP.rotationDegrees(sway));
            pose.mulPose(Axis.XP.rotationDegrees(sway * 0.6f));
            pose.translate(-cx / 16f, -(y0 + (y1 - y0) * 0.5f) / 16f, -cz / 16f);

            // Warm ivory beeswax candle body
            BoxRenderer.drawBoxPx(pose, waxVc,
                    cx - rad, y0, cz - rad,
                    cx + rad, y1, cz + rad,
                    LightTexture.FULL_BRIGHT, packedOverlay,
                    1.0f, 0.96f, 0.86f, 1.0f);
            // Melted wax collar drip near top
            BoxRenderer.drawBoxPx(pose, waxVc,
                    cx - rad - 0.25f, y1 - 1.6f, cz - rad - 0.15f,
                    cx + rad + 0.15f, y1 - 0.1f, cz + rad + 0.2f,
                    LightTexture.FULL_BRIGHT, packedOverlay,
                    0.96f, 0.90f, 0.76f, 1.0f);
            // Dark braided wick
            BoxRenderer.drawBoxPx(pose, waxVc,
                    cx - 0.25f, y1, cz - 0.25f,
                    cx + 0.25f, y1 + 1.1f, cz + 0.25f,
                    LightTexture.FULL_BRIGHT, packedOverlay,
                    0.18f, 0.14f, 0.10f, 1.0f);
            pose.popPose();
        }

        // Glowing flickering golden flames rendered bright!
        VertexConsumer flameVc = buffer.getBuffer(RenderType.entityCutoutNoCull(FLAME_TEX));
        for (int i = 0; i < CANDLES.length; i++) {
            float cx = CANDLES[i][0];
            float y1 = CANDLES[i][2];
            float cz = CANDLES[i][3];
            float bob = FloatingCandleBlock.bobOffset(pos, time, i);
            float flicker = 0.88f + 0.22f * (float) Math.sin(time * (0.45f + i * 0.17f) + pos.getX());
            float fh = 2.0f * flicker;

            pose.pushPose();
            pose.translate(0.0f, bob, 0.0f);
            // Outer warm amber flame halo
            BoxRenderer.drawBoxPx(pose, flameVc,
                    cx - 0.65f, y1 + 0.8f, cz - 0.65f,
                    cx + 0.65f, y1 + 0.8f + fh, cz + 0.65f,
                    LightTexture.FULL_BRIGHT, packedOverlay,
                    1.0f, 0.82f, 0.30f, 1.0f);
            // Bright hot core tip
            BoxRenderer.drawBoxPx(pose, flameVc,
                    cx - 0.38f, y1 + 1.1f, cz - 0.38f,
                    cx + 0.38f, y1 + 1.1f + fh * 0.8f, cz + 0.38f,
                    LightTexture.FULL_BRIGHT, packedOverlay,
                    1.0f, 0.97f, 0.78f, 1.0f);
            pose.popPose();
        }
    }
}
