package com.hogwarts.core.client;

import com.hogwarts.core.HogwartsCoreMod;
import com.hogwarts.core.block.OwlLecternBlock;
import com.hogwarts.core.block.OwlLecternBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;

public class OwlLecternRenderer implements BlockEntityRenderer<OwlLecternBlockEntity> {
    private static final ResourceLocation GOLD_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/hogwarts_gold.png");
    private static final ResourceLocation OAK_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/hogwarts_wainscot.png");
    private static final ResourceLocation PAPER_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/hogwarts_parchment.png");

    public OwlLecternRenderer(BlockEntityRendererProvider.Context ctx) {}

    @Override
    public int getViewDistance() {
        return 128;
    }

    @Override
    public void render(OwlLecternBlockEntity be, float partialTick, PoseStack pose,
                       MultiBufferSource buffer, int packedLight, int packedOverlay) {
        if (be.getBlockState().getValue(OwlLecternBlock.HALF) != DoubleBlockHalf.LOWER) {
            return;
        }
        float time = (be.getLevel() != null ? be.getLevel().getGameTime() : 0L) + partialTick;
        boolean shimmer = be.getLevel() != null && be.getLevel().getGameTime() < be.getShimmerUntil();
        float wingLift = shimmer ? (float) Math.sin(time * 0.28f) * 4.5f : (float) Math.sin(time * 0.04f) * 0.8f;

        Direction facing = be.getBlockState().getValue(OwlLecternBlock.FACING);
        float yRot = switch (facing) {
            case SOUTH -> 0f;
            case WEST -> 270f;
            case NORTH -> 180f;
            case EAST -> 90f;
            default -> 0f;
        };

        pose.pushPose();
        pose.translate(0.5f, 0.0f, 0.5f);
        pose.mulPose(Axis.YP.rotationDegrees(yRot));
        pose.translate(-0.5f, 0.0f, -0.5f);

        // ---- 1. CARVED DARK-OAK BASE & READING DESK ----
        VertexConsumer oakVc = buffer.getBuffer(RenderType.entityCutoutNoCull(OAK_TEX));
        // Wide stepped Gothic dark-oak plinth (Y = 0..5 px)
        BoxRenderer.drawBoxPx(pose, oakVc, 0.0f, 0.0f, 0.0f, 16.0f, 3.0f, 16.0f, packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        BoxRenderer.drawBoxPx(pose, oakVc, 2.0f, 3.0f, 2.0f, 14.0f, 5.5f, 14.0f, packedLight, packedOverlay, 0.95f, 0.95f, 0.95f, 1f);
        // Slanted oak reading desk perched atop the golden eagle's wings (Y = 26..30 px, tilted toward Dumbledore behind!)
        pose.pushPose();
        pose.translate(0.5f, 27.5f / 16f, 7.0f / 16f);
        pose.mulPose(Axis.XP.rotationDegrees(-24.0f));
        BoxRenderer.drawBoxPx(pose, oakVc, -11.0f, -0.9f, -6.5f, 11.0f, 0.9f, 6.5f, packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        // Raised book ledge on speaker's edge
        BoxRenderer.drawBoxPx(pose, oakVc, -11.0f, 0.9f, -6.5f, 11.0f, 2.1f, -5.3f, packedLight, packedOverlay, 0.9f, 0.9f, 0.9f, 1f);
        pose.popPose();

        // ---- 2. MONUMENTAL SCULPTED GOLDEN EAGLE / OWL LECTERN (2.15 BLOCKS TALL, 2.2 BLOCKS WINGSPAN!) ----
        VertexConsumer goldVc = buffer.getBuffer(RenderType.entityCutoutNoCull(GOLD_TEX));
        int goldLight = shimmer ? LightTexture.FULL_BRIGHT : packedLight;

        // Tiered gilded plinth ring & fluted pedestal column (Y = 5.5..24 px)
        BoxRenderer.drawBoxPx(pose, goldVc, 3.0f, 5.5f, 3.0f, 13.0f, 7.5f, 13.0f, goldLight, packedOverlay, 1f, 0.96f, 0.85f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 5.5f, 7.5f, 5.5f, 10.5f, 24.5f, 10.5f, goldLight, packedOverlay, 0.98f, 0.92f, 0.78f, 1f);
        // Ornamental brass collar rings along pedestal
        BoxRenderer.drawBoxPx(pose, goldVc, 4.6f, 12.0f, 4.6f, 11.4f, 13.8f, 11.4f, goldLight, packedOverlay, 1f, 0.95f, 0.82f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 4.2f, 19.0f, 4.2f, 11.8f, 21.0f, 11.8f, goldLight, packedOverlay, 1f, 0.95f, 0.82f, 1f);

        // Golden Eagle / Owl Talons gripping the front collar + Sweeping Tail Feathers!
        BoxRenderer.drawBoxPx(pose, goldVc, 5.0f, 18.0f, 10.5f, 6.8f, 20.0f, 13.2f, goldLight, packedOverlay, 0.95f, 0.86f, 0.65f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 9.2f, 18.0f, 10.5f, 11.0f, 20.0f, 13.2f, goldLight, packedOverlay, 0.95f, 0.86f, 0.65f, 1f);
        // Sculpted cascading feathered tail fan below talons (Y = 10..19 px)
        pose.pushPose();
        pose.translate(0.5f, 18.5f / 16f, 11.0f / 16f);
        pose.mulPose(Axis.XP.rotationDegrees(-14.0f));
        BoxRenderer.drawBoxPx(pose, goldVc, -3.5f, -7.5f, -0.8f, 3.5f, 0.0f, 0.8f, goldLight, packedOverlay, 0.92f, 0.84f, 0.68f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, -2.2f, -9.8f, -0.6f, 2.2f, -7.2f, 0.6f, goldLight, packedOverlay, 0.88f, 0.80f, 0.64f, 1f);
        pose.popPose();

        // Proud Puffed Golden Bird Torso & Feathered Breast facing South (+Z) (Y = 19..28 px)
        BoxRenderer.drawBoxPx(pose, goldVc, 4.2f, 19.5f, 9.2f, 11.8f, 27.5f, 14.8f, goldLight, packedOverlay, 1f, 0.96f, 0.82f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 5.2f, 20.5f, 14.2f, 10.8f, 26.2f, 16.0f, goldLight, packedOverlay, 1f, 0.98f, 0.86f, 1f);

        // Regal Sculpted Golden Eagle/Owl Head (Y = 27.5..33.5 px) + Sharp Hooked Beak + Brow Tufts!
        BoxRenderer.drawBoxPx(pose, goldVc, 5.2f, 27.5f, 10.5f, 10.8f, 33.0f, 15.8f, goldLight, packedOverlay, 1f, 0.97f, 0.84f, 1f);
        // Feathered Horn/Brow Tufts framing the head (iconic Hogwarts lectern silhouette!)
        pose.pushPose();
        pose.translate(5.5f / 16f, 32.5f / 16f, 13.0f / 16f);
        pose.mulPose(Axis.ZP.rotationDegrees(26.0f));
        BoxRenderer.drawBoxPx(pose, goldVc, -1.2f, 0.0f, -1.2f, 1.2f, 3.2f, 1.2f, goldLight, packedOverlay, 1f, 0.94f, 0.78f, 1f);
        pose.popPose();
        pose.pushPose();
        pose.translate(10.5f / 16f, 32.5f / 16f, 13.0f / 16f);
        pose.mulPose(Axis.ZP.rotationDegrees(-26.0f));
        BoxRenderer.drawBoxPx(pose, goldVc, -1.2f, 0.0f, -1.2f, 1.2f, 3.2f, 1.2f, goldLight, packedOverlay, 1f, 0.94f, 0.78f, 1f);
        pose.popPose();
        // Sharp Curved Hooked Golden Beak protruding boldly forward (+Z = 15.8..18.5 px!)
        BoxRenderer.drawBoxPx(pose, goldVc, 7.0f, 29.2f, 15.5f, 9.0f, 31.0f, 18.2f, goldLight, packedOverlay, 0.88f, 0.72f, 0.34f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 7.2f, 27.6f, 17.0f, 8.8f, 29.6f, 18.6f, goldLight, packedOverlay, 0.82f, 0.64f, 0.28f, 1f);
        // Glowing Topaz-Amber Eyes (FULL_BRIGHT so you spot the eagle's gaze across the Great Hall!)
        BoxRenderer.drawBoxPx(pose, goldVc, 5.7f, 30.6f, 15.6f, 7.0f, 31.8f, 16.2f, LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.72f, 0.14f, 1f);
        BoxRenderer.drawBoxPx(pose, goldVc, 9.0f, 30.6f, 15.6f, 10.3f, 31.8f, 16.2f, LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.72f, 0.14f, 1f);

        // ---- 3. MASSIVE SWEEPING SPREAD GOLDEN WINGS (2.2 BLOCKS TOTAL WINGSPAN: -10..+26 px!) ----
        for (int side : new int[] { -1, 1 }) {
            pose.pushPose();
            // Pivot at bird's left/right shoulder
            pose.translate((8.0f + side * 3.5f) / 16f, 25.5f / 16f, 11.2f / 16f);
            pose.mulPose(Axis.YP.rotationDegrees(side * -14.0f));
            pose.mulPose(Axis.ZP.rotationDegrees(side * (16.0f + wingLift)));

            // Upper muscular wing arch bone (sweeping far outward 14 px!)
            float xA = side > 0 ? 0.0f : -13.5f;
            float xB = side > 0 ? 13.5f : 0.0f;
            BoxRenderer.drawBoxPx(pose, goldVc, xA, -1.2f, -1.4f, xB, 2.8f, 1.4f, goldLight, packedOverlay, 1.0f, 0.96f, 0.82f, 1f);

            // 5 Tiered Sculpted Primary & Secondary Golden Feather Pinions fanning downward & outward!
            for (int f = 0; f < 5; f++) {
                float fx = side * (1.8f + f * 2.7f);
                float fw = 2.5f;
                float flen = 10.5f - f * 1.1f;
                float ftop = 1.6f + f * 0.45f;
                pose.pushPose();
                pose.translate(fx / 16f, ftop / 16f, 0.0f);
                pose.mulPose(Axis.ZP.rotationDegrees(side * (6.0f + f * 7.5f)));
                float tint = 1.0f - f * 0.03f;
                BoxRenderer.drawBoxPx(pose, goldVc, -fw * 0.5f, -flen, -0.85f, fw * 0.5f, 0.4f, 0.85f,
                        goldLight, packedOverlay, tint, tint * 0.92f, tint * 0.74f, 1f);
                pose.popPose();
            }
            pose.popPose();
        }

        // ---- 4. ILLUMINATED GOLDEN-SEALED HOGWARTS SPEECH PARCHMENT ON LECTERN DESK ----
        VertexConsumer paperVc = buffer.getBuffer(RenderType.entityCutoutNoCull(PAPER_TEX));
        pose.pushPose();
        pose.translate(0.5f, 27.5f / 16f, 7.0f / 16f);
        pose.mulPose(Axis.XP.rotationDegrees(-24.0f));
        BoxRenderer.drawBoxPx(pose, paperVc, -8.5f, 0.95f, -4.8f, 8.5f, 1.55f, 4.8f,
                LightTexture.FULL_BRIGHT, packedOverlay, 1f, 0.98f, 0.92f, 1f);
        pose.popPose();

        pose.popPose();
    }
}
