package com.hogwarts.core.client;

import com.hogwarts.core.HogwartsCoreMod;
import com.hogwarts.core.block.HogwartsWallSconceBlock;
import com.hogwarts.core.block.HogwartsWallSconceBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;

public class HogwartsWallSconceRenderer implements BlockEntityRenderer<HogwartsWallSconceBlockEntity> {
    private static final ResourceLocation IRON_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/wrought_iron.png");
    private static final ResourceLocation BRASS_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/brass_ornate.png");
    private static final ResourceLocation WAX_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/candle_wax.png");
    private static final ResourceLocation FLAME_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/candle_flame.png");

    public HogwartsWallSconceRenderer(BlockEntityRendererProvider.Context ctx) {}

    @Override
    public int getViewDistance() {
        return 112;
    }

    @Override
    public void render(HogwartsWallSconceBlockEntity be, float partialTick, PoseStack pose,
                       MultiBufferSource buffer, int packedLight, int packedOverlay) {
        BlockPos pos = be.getBlockPos();
        float time = (be.getLevel() != null ? be.getLevel().getGameTime() : 0L) + partialTick;
        float phase = (pos.getX() * 11 + pos.getY() * 7 + pos.getZ() * 17) * 0.19f;

        Direction facing = be.getBlockState().getValue(HogwartsWallSconceBlock.FACING);
        // Local frame: backplate flush against z=0..1.5 px (North wall), arm juts toward +Z (South).
        float yRot = switch (facing) {
            case SOUTH -> 0f;
            case EAST -> 90f;
            case NORTH -> 180f;
            case WEST -> 270f;
            default -> 0f;
        };

        pose.pushPose();
        pose.translate(0.5f, 0.5f, 0.5f);
        pose.mulPose(Axis.YP.rotationDegrees(yRot));
        pose.translate(-0.5f, -0.5f, -0.5f);

        // 1. Wrought-iron heraldic shield backplate & curved bracket arm
        VertexConsumer ironVc = buffer.getBuffer(RenderType.entityCutoutNoCull(IRON_TEX));
        BoxRenderer.drawBoxPx(pose, ironVc, 5.0f, 3.0f, 0.0f, 11.0f, 12.2f, 1.4f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        // Tapered shield crest top & point bottom
        BoxRenderer.drawBoxPx(pose, ironVc, 6.2f, 12.2f, 0.0f, 9.8f, 13.8f, 1.4f,
                packedLight, packedOverlay, 0.96f, 0.96f, 1f, 1f);
        BoxRenderer.drawBoxPx(pose, ironVc, 6.4f, 1.5f, 0.0f, 9.6f, 3.0f, 1.4f,
                packedLight, packedOverlay, 0.92f, 0.92f, 0.96f, 1f);
        // Bracket arm jutting out from wall
        BoxRenderer.drawBoxPx(pose, ironVc, 7.1f, 5.8f, 1.4f, 8.9f, 7.3f, 6.4f,
                packedLight, packedOverlay, 1f, 1f, 1f, 1f);
        // Scroll brace under bracket arm
        pose.pushPose();
        pose.translate(8.0f / 16f, 4.0f / 16f, 1.5f / 16f);
        pose.mulPose(Axis.XP.rotationDegrees(48.0f));
        BoxRenderer.drawBoxPx(pose, ironVc, -0.65f, -0.65f, 0.0f, 0.65f, 0.65f, 4.8f,
                packedLight, packedOverlay, 0.92f, 0.92f, 0.96f, 1f);
        pose.popPose();

        // 2. Ornate brass fleur-de-lis trim, crossbar & twin candle cups
        VertexConsumer brassVc = buffer.getBuffer(RenderType.entityCutoutNoCull(BRASS_TEX));
        BoxRenderer.drawBoxPx(pose, brassVc, 6.0f, 4.2f, 1.1f, 10.0f, 11.4f, 1.9f,
                packedLight, packedOverlay, 1f, 0.94f, 0.78f, 1f);
        // Horizontal twin-arm crossbar
        BoxRenderer.drawBoxPx(pose, brassVc, 3.8f, 6.6f, 5.1f, 12.2f, 7.8f, 6.7f,
                packedLight, packedOverlay, 1f, 0.95f, 0.80f, 1f);
        // Twin gilded candle bobèche cups at x=5.0 & x=11.0 px
        for (float cx : new float[] { 5.0f, 11.0f }) {
            BoxRenderer.drawBoxPx(pose, brassVc, cx - 1.6f, 7.6f, 4.3f, cx + 1.6f, 8.7f, 7.5f,
                    packedLight, packedOverlay, 1f, 0.96f, 0.82f, 1f);
            BoxRenderer.drawBoxPx(pose, brassVc, cx - 0.6f, 5.4f, 5.3f, cx + 0.6f, 6.6f, 6.5f,
                    packedLight, packedOverlay, 1f, 0.92f, 0.74f, 1f);
        }

        // 3. Twin ivory beeswax candles (FULL_BRIGHT)
        VertexConsumer waxVc = buffer.getBuffer(RenderType.entityCutoutNoCull(WAX_TEX));
        for (int i = 0; i < 2; i++) {
            float cx = i == 0 ? 5.0f : 11.0f;
            float ch = i == 0 ? 4.4f : 4.9f;
            BoxRenderer.drawBoxPx(pose, waxVc, cx - 0.95f, 8.7f, 4.95f, cx + 0.95f, 8.7f + ch, 6.85f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.96f, 0.86f, 1.0f);
        }

        // 4. Twin animated FULL_BRIGHT flickering flames
        VertexConsumer flameVc = buffer.getBuffer(RenderType.entityCutoutNoCull(FLAME_TEX));
        for (int i = 0; i < 2; i++) {
            float cx = i == 0 ? 5.0f : 11.0f;
            float ch = i == 0 ? 4.4f : 4.9f;
            float flick = 0.86f + 0.24f * (float) Math.sin(time * (0.40f + i * 0.13f) + phase + i * 2.1f);
            float fh = 2.3f * flick;
            BoxRenderer.drawBoxPx(pose, flameVc, cx - 0.62f, 8.9f + ch, 5.28f, cx + 0.62f, 8.9f + ch + fh, 6.52f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.80f, 0.26f, 1.0f);
            BoxRenderer.drawBoxPx(pose, flameVc, cx - 0.34f, 9.2f + ch, 5.56f, cx + 0.34f, 9.2f + ch + fh * 0.78f, 6.24f,
                    LightTexture.FULL_BRIGHT, packedOverlay, 1.0f, 0.97f, 0.80f, 1.0f);
        }

        pose.popPose();
    }
}
