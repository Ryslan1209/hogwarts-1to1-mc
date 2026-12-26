package com.hogwarts.core.client;

import com.hogwarts.core.HogwartsCoreMod;
import com.hogwarts.core.block.CourtyardBrazierBlockEntity;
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

public class CourtyardBrazierRenderer implements BlockEntityRenderer<CourtyardBrazierBlockEntity> {
    private static final ResourceLocation STONE_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/hogwarts_limestone_carved.png");
    private static final ResourceLocation IRON_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/wrought_iron.png");
    private static final ResourceLocation GOLD_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/hogwarts_gold.png");
    private static final ResourceLocation EMBER_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/ember_glow.png");
    private static final ResourceLocation FLAME_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/candle_flame.png");

    // 5 dancing fire tongues: (ox, oz, baseWidth, baseHeight, speed, phaseOff)
    private static final float[][] TONGUES = new float[][] {
            { 0.0f,  0.0f,  2.8f, 9.2f, 0.44f, 0.0f },
            { -2.6f, -2.0f, 1.9f, 6.2f, 0.51f, 1.3f },
            { 2.5f,  -1.8f, 1.8f, 5.6f, 0.47f, 2.5f },
            { -2.1f, 2.5f,  1.8f, 5.9f, 0.55f, 3.8f },
            { 2.4f,  2.2f,  1.9f, 6.4f, 0.41f, 5.0f },
    };

    public CourtyardBrazierRenderer(BlockEntityRendererProvider.Context ctx) {}

    @Override
    public int getViewDistance() {
        return 128;
    }

    @Override
    public void render(CourtyardBrazierBlockEntity be, float partialTick, PoseStack pose,
                       MultiBufferSource buffer, int packedLight, int packedOverlay) {
        BlockPos pos = be.getBlockPos();
        float time = (be.getLevel() != null ? be.getLevel().getGameTime() : 0L) + partialTick;
        float phase = (pos.getX() * 19 + pos.getZ() * 11) * 0.17f;

        // 1. Carved stone pedestal collar
        VertexConsumer stoneVc = buffer.getBuffer(RenderType.entityCutoutNoCull(STONE_TEX));
        BoxRenderer.drawBoxPx(pose, stoneVc, 3.0f, 0.0f, 3.0f, 13.0f, 3.2f, 13.0f,
                packedLight, packedOverlay, 0.96f, 0.94f, 0.90f, 1f);

        // 2. Wrought-iron scroll legs & flared octagonal fire cauldron
        VertexConsumer ironVc = buffer.getBuffer(RenderType.entityCutoutNoCull(IRON_TEX));
        BoxRenderer.drawBoxPx(pose, ironVc, 5.5f, 3.0f, 5.5f, 10.5f, 7.2f, 10.5f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        for (int i = 0; i < 4; i++) {
            float ang = 45.0f + i * 90.0f;
            pose.pushPose();
            pose.translate(0.5f, 0.0f, 0.5f);
            pose.mulPose(Axis.YP.rotationDegrees(ang));
            // Scroll leg climbing from stone base to cauldron rim
            BoxRenderer.drawBoxPx(pose, ironVc, 4.2f, 2.8f, -1.0f, 6.2f, 9.6f, 1.0f,
                    packedLight, packedOverlay, 0.96f, 0.96f, 1f, 1f);
            BoxRenderer.drawBoxPx(pose, ironVc, 5.4f, 8.6f, -1.1f, 7.6f, 12.6f, 1.1f,
                    packedLight, packedOverlay, 0.96f, 0.96f, 1f, 1f);
            pose.popPose();
        }
        // Cauldron lower bowl & wide flared rim walls
        BoxRenderer.drawBoxPx(pose, ironVc, 3.2f, 7.0f, 3.2f, 12.8f, 9.4f, 12.8f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        BoxRenderer.drawBoxPx(pose, ironVc, 2.0f, 9.4f, 2.0f, 14.0f, 12.8f, 3.4f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        BoxRenderer.drawBoxPx(pose, ironVc, 2.0f, 9.4f, 12.6f, 14.0f, 12.8f, 14.0f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        BoxRenderer.drawBoxPx(pose, ironVc, 2.0f, 9.4f, 3.4f, 3.4f, 12.8f, 12.6f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        BoxRenderer.drawBoxPx(pose, ironVc, 12.6f, 9.4f, 3.4f, 14.0f, 12.8f, 12.6f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);

        // 3. Burnished gold trim band, corner rivets & gothic spikes
        VertexConsumer goldVc = buffer.getBuffer(RenderType.entityCutoutNoCull(GOLD_TEX));
        BoxRenderer.drawBoxPx(pose, goldVc, 1.6f, 11.4f, 1.6f, 14.4f, 12.5f, 3.0f,
                packedLight, packedOverlay, 1f, 0.94f, 0.78f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 1.6f, 11.4f, 13.0f, 14.4f, 12.5f, 14.4f,
                packedLight, packedOverlay, 1f, 0.94f, 0.78f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 1.6f, 11.4f, 3.0f, 3.0f, 12.5f, 13.0f,
                packedLight, packedOverlay, 1f, 0.94f, 0.78f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 13.0f, 11.4f, 3.0f, 14.4f, 12.5f, 13.0f,
                packedLight, packedOverlay, 1f, 0.94f, 0.78f, 1f);
        // 4 corner gothic finial spikes
        for (float cx : new float[] { 1.9f, 12.7f }) {
            for (float cz : new float[] { 1.9f, 12.7f }) {
                BoxRenderer.drawBoxPx(pose, goldVc, cx, 12.5f, cz, cx + 1.4f, 15.0f, cz + 1.4f,
                        packedLight, packedOverlay, 1f, 0.96f, 0.80f, 1f);
            }
        }

        // 4. Glowing bed of incandescent coals (FULL_BRIGHT)
        VertexConsumer emberVc = buffer.getBuffer(RenderType.entityCutoutNoCull(EMBER_TEX));
        float pulse = 0.90f + 0.10f * (float) Math.sin(time * 0.18f + phase);
        BoxRenderer.drawBoxPx(pose, emberVc, 3.2f, 9.6f, 3.2f, 12.8f, 13.0f, 12.8f,
                LightTexture.FULL_BRIGHT, packedOverlay, 1.0f * pulse, 0.88f * pulse, 0.78f * pulse, 1f);

        // 5. Five animated dancing 3D fire tongues (FULL_BRIGHT)
        VertexConsumer flameVc = buffer.getBuffer(RenderType.entityCutoutNoCull(FLAME_TEX));
        for (int i = 0; i < TONGUES.length; i++) {
            float ox = TONGUES[i][0];
            float oz = TONGUES[i][1];
            float bw = TONGUES[i][2];
            float bh = TONGUES[i][3];
            float spd = TONGUES[i][4];
            float poff = TONGUES[i][5];

            float hScale = 0.82f + 0.30f * (float) Math.sin(time * spd + phase + poff);
            float h = bh * hScale;
            float swayX = (float) Math.sin(time * (spd * 0.7f) + phase + poff) * 6.0f;
            float swayZ = (float) Math.cos(time * (spd * 0.65f) + phase + poff) * 5.0f;

            pose.pushPose();
            pose.translate((8.0f + ox) / 16f, 12.4f / 16f, (8.0f + oz) / 16f);
            pose.mulPose(Axis.ZP.rotationDegrees(swayX));
            pose.mulPose(Axis.XP.rotationDegrees(swayZ));
            // Outer orange-amber tongue
            BoxRenderer.drawBoxPx(pose, flameVc, -bw * 0.5f, 0.0f, -bw * 0.5f, bw * 0.5f, h, bw * 0.5f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.66f, 0.16f, 1.0f);
            // Hot golden-white inner flame core
            BoxRenderer.drawBoxPx(pose, flameVc, -bw * 0.28f, 0.3f, -bw * 0.28f, bw * 0.28f, h * 0.72f, bw * 0.28f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.96f, 0.72f, 1.0f);
            pose.popPose();
        }
    }
}
