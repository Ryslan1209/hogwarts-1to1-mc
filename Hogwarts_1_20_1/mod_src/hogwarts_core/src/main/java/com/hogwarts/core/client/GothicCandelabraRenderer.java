package com.hogwarts.core.client;

import com.hogwarts.core.HogwartsCoreMod;
import com.hogwarts.core.block.GothicCandelabraBlockEntity;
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

public class GothicCandelabraRenderer implements BlockEntityRenderer<GothicCandelabraBlockEntity> {
    private static final ResourceLocation STONE_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/hogwarts_limestone_carved.png");
    private static final ResourceLocation IRON_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/wrought_iron.png");
    private static final ResourceLocation GOLD_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/hogwarts_gold.png");
    private static final ResourceLocation WAX_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/candle_wax.png");
    private static final ResourceLocation FLAME_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/candle_flame.png");

    public GothicCandelabraRenderer(BlockEntityRendererProvider.Context ctx) {}

    @Override
    public int getViewDistance() {
        return 112;
    }

    @Override
    public void render(GothicCandelabraBlockEntity be, float partialTick, PoseStack pose,
                       MultiBufferSource buffer, int packedLight, int packedOverlay) {
        BlockPos pos = be.getBlockPos();
        float time = (be.getLevel() != null ? be.getLevel().getGameTime() : 0L) + partialTick;
        float phase = (pos.getX() * 13 + pos.getZ() * 19) * 0.2f;

        // 1. Stepped carved-limestone plinth base
        VertexConsumer stoneVc = buffer.getBuffer(RenderType.entityCutoutNoCull(STONE_TEX));
        BoxRenderer.drawBoxPx(pose, stoneVc, 3.0f, 0.0f, 3.0f, 13.0f, 2.2f, 13.0f,
                packedLight, packedOverlay, 0.96f, 0.94f, 0.90f, 1f);

        // 2. Wrought-iron stepped collar & scroll claw accents
        VertexConsumer ironVc = buffer.getBuffer(RenderType.entityCutoutNoCull(IRON_TEX));
        BoxRenderer.drawBoxPx(pose, ironVc, 4.4f, 2.2f, 4.4f, 11.6f, 4.0f, 11.6f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        BoxRenderer.drawBoxPx(pose, ironVc, 6.4f, 11.2f, 6.4f, 9.6f, 12.6f, 9.6f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);

        // 3. Turned golden gothic shaft, mid-knops & 4 sweeping diagonal arms
        VertexConsumer goldVc = buffer.getBuffer(RenderType.entityCutoutNoCull(GOLD_TEX));
        BoxRenderer.drawBoxPx(pose, goldVc, 5.2f, 4.0f, 5.2f, 10.8f, 5.4f, 10.8f,
                packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 6.8f, 5.4f, 6.8f, 9.2f, 23.0f, 9.2f,
                packedLight, packedOverlay, 1f, 0.96f, 0.82f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 5.7f, 16.5f, 5.7f, 10.3f, 18.2f, 10.3f,
                packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);
        // Central candle bobèche saucer
        BoxRenderer.drawBoxPx(pose, goldVc, 5.8f, 22.8f, 5.8f, 10.2f, 24.0f, 10.2f,
                packedLight, packedOverlay, 1f, 0.97f, 0.84f, 1f);

        float armLen = 9.0f;
        for (int i = 0; i < 4; i++) {
            float ang = 45.0f + i * 90.0f;
            pose.pushPose();
            pose.translate(0.5f, 17.5f / 16f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees(ang));
            // Diagonal curved brass branch
            pose.pushPose();
            pose.mulPose(Axis.ZP.rotationDegrees(-62.0f));
            BoxRenderer.drawBoxPx(pose, goldVc, -0.7f, 0.0f, -0.7f, 0.7f, armLen, 0.7f,
                    packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);
            pose.popPose();
            // Vertical riser stem + bobèche cup at branch tip
            BoxRenderer.drawBoxPx(pose, goldVc, armLen * 0.86f - 0.7f, 2.2f, -0.7f, armLen * 0.86f + 0.7f, 4.5f, 0.7f,
                    packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);
            BoxRenderer.drawBoxPx(pose, goldVc, armLen * 0.86f - 2.0f, 3.8f, -2.0f, armLen * 0.86f + 2.0f, 4.8f, 2.0f,
                    packedLight, packedOverlay, 1f, 0.97f, 0.84f, 1f);
            pose.popPose();
        }

        // 4. Five ivory beeswax candles (FULL_BRIGHT)
        VertexConsumer waxVc = buffer.getBuffer(RenderType.entityCutoutNoCull(WAX_TEX));
        BoxRenderer.drawBoxPx(pose, waxVc, 6.85f, 24.0f, 6.85f, 9.15f, 29.8f, 9.15f,
                LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.96f, 0.86f, 1.0f);
        for (int i = 0; i < 4; i++) {
            float ang = 45.0f + i * 90.0f;
            float ch = 4.5f + (i % 2) * 0.8f;
            pose.pushPose();
            pose.translate(0.5f, 17.5f / 16f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees(ang));
            BoxRenderer.drawBoxPx(pose, waxVc, armLen * 0.86f - 1.05f, 4.8f, -1.05f,
                    armLen * 0.86f + 1.05f, 4.8f + ch, 1.05f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.96f, 0.86f, 1.0f);
            pose.popPose();
        }

        // 5. Five animated FULL_BRIGHT flickering flames
        VertexConsumer flameVc = buffer.getBuffer(RenderType.entityCutoutNoCull(FLAME_TEX));
        float cf = 0.88f + 0.22f * (float) Math.sin(time * 0.42f + phase);
        float cfh = 2.6f * cf;
        BoxRenderer.drawBoxPx(pose, flameVc, 7.25f, 30.0f, 7.25f, 8.75f, 30.0f + cfh, 8.75f,
                LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.80f, 0.26f, 1.0f);
        BoxRenderer.drawBoxPx(pose, flameVc, 7.58f, 30.35f, 7.58f, 8.42f, 30.35f + cfh * 0.78f, 8.42f,
                LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.97f, 0.80f, 1.0f);
        for (int i = 0; i < 4; i++) {
            float ang = 45.0f + i * 90.0f;
            float ch = 4.5f + (i % 2) * 0.8f;
            float flick = 0.86f + 0.24f * (float) Math.sin(time * (0.37f + i * 0.08f) + phase + i * 1.9f);
            float fh = 2.2f * flick;
            pose.pushPose();
            pose.translate(0.5f, 17.5f / 16f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees(ang));
            BoxRenderer.drawBoxPx(pose, flameVc, armLen * 0.86f - 0.68f, 4.8f + ch + 0.2f, -0.68f,
                    armLen * 0.86f + 0.68f, 4.8f + ch + 0.2f + fh, 0.68f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.80f, 0.26f, 1.0f);
            BoxRenderer.drawBoxPx(pose, flameVc, armLen * 0.86f - 0.36f, 4.8f + ch + 0.5f, -0.36f,
                    armLen * 0.86f + 0.36f, 4.8f + ch + 0.5f + fh * 0.76f, 0.36f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.97f, 0.80f, 1.0f);
            pose.popPose();
        }
    }
}
