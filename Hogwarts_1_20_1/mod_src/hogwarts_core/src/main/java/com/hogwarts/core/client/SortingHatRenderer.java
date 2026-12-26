package com.hogwarts.core.client;

import com.hogwarts.core.HogwartsCoreMod;
import com.hogwarts.core.block.SortingHatBlock;
import com.hogwarts.core.block.SortingHatBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;

public class SortingHatRenderer implements BlockEntityRenderer<SortingHatBlockEntity> {
    private static final ResourceLocation LEATHER_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/sorting_hat_leather.png");

    public SortingHatRenderer(BlockEntityRendererProvider.Context ctx) {}

    @Override
    public int getViewDistance() {
        return 128;
    }

    @Override
    public void render(SortingHatBlockEntity be, float partialTick, PoseStack pose,
                       MultiBufferSource buffer, int packedLight, int packedOverlay) {
        float time = (be.getLevel() != null ? be.getLevel().getGameTime() : 0L) + partialTick;
        boolean speaking = be.getLevel() != null && be.getLevel().getGameTime() < be.getSpeakUntil();

        Direction facing = be.getBlockState().getValue(SortingHatBlock.FACING);
        float yRot = switch (facing) {
            case SOUTH -> 0f;
            case WEST -> 270f;
            case NORTH -> 180f;
            case EAST -> 90f;
            default -> 0f;
        };

        // Alive idle breathing + thinking sway + dramatic animated mouth & tip nodding when speaking!
        float idleSway = (float) Math.sin(time * 0.06f) * 4.5f;
        float idleBreath = (float) Math.sin(time * 0.09f) * 0.25f;
        float talkOpen = speaking
                ? (0.5f + 0.5f * (float) Math.sin(time * 0.65f)) * 18.0f
                : (Math.max(0f, (float) Math.sin(time * 0.045f) - 0.72f) * 14.0f);
        float tipNod = speaking
                ? (float) Math.sin(time * 0.48f) * 16.0f
                : (float) Math.sin(time * 0.055f + 1.1f) * 7.5f;
        float browTilt = speaking
                ? (float) Math.sin(time * 0.35f) * 8.0f
                : (float) Math.sin(time * 0.04f) * 4.0f;

        VertexConsumer vc = buffer.getBuffer(RenderType.entityCutoutNoCull(LEATHER_TEX));

        pose.pushPose();
        // Rotate around center of block so facing=south looks toward +Z
        pose.translate(0.5f, 0.0f, 0.5f);
        pose.mulPose(Axis.YP.rotationDegrees(yRot));
        // Gentle living twist side-to-side like the hat is glancing around the Great Hall!
        pose.mulPose(Axis.YP.rotationDegrees((float) Math.sin(time * 0.038f) * (speaking ? 14.0f : 6.0f)));
        pose.translate(-0.5f, 0.0f, -0.5f);

        // 1. Wide Crumpled Leather Wizard Brim (full 15px wide resting solidly on stool top!)
        BoxRenderer.drawBoxPx(pose, vc, 0.5f, 0.0f, 0.5f, 15.5f, 1.8f, 15.5f,
                packedLight, packedOverlay, 0.85f, 0.78f, 0.70f, 1.0f);
        // Slightly curled outer brim rim pieces for organic hand-worn shape
        BoxRenderer.drawBoxPx(pose, vc, 0.0f, 0.8f, 3.0f, 2.0f, 2.3f, 13.0f,
                packedLight, packedOverlay, 0.78f, 0.70f, 0.62f, 1.0f);
        BoxRenderer.drawBoxPx(pose, vc, 14.0f, 0.8f, 3.0f, 16.0f, 2.3f, 13.0f,
                packedLight, packedOverlay, 0.78f, 0.70f, 0.62f, 1.0f);

        // 2. Lower Jaw / Chin Fold of the Sorting Hat
        BoxRenderer.drawBoxPx(pose, vc, 2.6f, 1.6f, 2.6f, 13.4f, 4.6f, 13.4f,
                packedLight, packedOverlay, 0.88f, 0.80f, 0.72f, 1.0f);
        // Dark cavernous mouth interior visible when upper crown hinges open!
        BoxRenderer.drawBoxPx(pose, vc, 4.2f, 3.8f, 8.5f, 11.8f, 6.2f, 13.6f,
                packedLight, packedOverlay, 0.16f, 0.10f, 0.08f, 1.0f);

        // 3. Articulated Upper Head + Expressive Eyes/Brow + Crooked Pointed Tip!
        // Pivots from the back hinge of the mouth fold so the front jaw opens & talks!
        pose.pushPose();
        pose.translate(0.5f, (4.4f + idleBreath) / 16f, 4.5f / 16f);
        pose.mulPose(Axis.XP.rotationDegrees(-talkOpen));
        pose.mulPose(Axis.ZP.rotationDegrees(idleSway));
        pose.translate(-0.5f, -4.4f / 16f, -4.5f / 16f);

        // Main expressive hat face crown
        BoxRenderer.drawBoxPx(pose, vc, 3.0f, 4.4f, 3.0f, 13.0f, 9.6f, 13.4f,
                packedLight, packedOverlay, 0.94f, 0.86f, 0.76f, 1.0f);
        // Sculpted stitched upper lip fold overhanging the mouth
        BoxRenderer.drawBoxPx(pose, vc, 3.4f, 4.0f, 12.6f, 12.6f, 5.5f, 14.2f,
                packedLight, packedOverlay, 0.80f, 0.72f, 0.64f, 1.0f);

        // Furrowed Expressive Eyebrow Creases (left & right angled shadows forming the iconic Sorting Hat face!)
        pose.pushPose();
        pose.translate(5.5f / 16f, 8.2f / 16f, 13.4f / 16f);
        pose.mulPose(Axis.ZP.rotationDegrees(-16.0f - browTilt));
        BoxRenderer.drawBoxPx(pose, vc, -2.0f, -0.7f, -0.5f, 2.0f, 0.8f, 0.9f,
                packedLight, packedOverlay, 0.62f, 0.52f, 0.44f, 1.0f);
        // Deep shadowed eye hollow beneath brow
        BoxRenderer.drawBoxPx(pose, vc, -1.5f, -1.6f, -0.3f, 1.5f, -0.6f, 0.4f,
                packedLight, packedOverlay, 0.22f, 0.15f, 0.11f, 1.0f);
        pose.popPose();

        pose.pushPose();
        pose.translate(10.5f / 16f, 8.2f / 16f, 13.4f / 16f);
        pose.mulPose(Axis.ZP.rotationDegrees(16.0f + browTilt));
        BoxRenderer.drawBoxPx(pose, vc, -2.0f, -0.7f, -0.5f, 2.0f, 0.8f, 0.9f,
                packedLight, packedOverlay, 0.62f, 0.52f, 0.44f, 1.0f);
        BoxRenderer.drawBoxPx(pose, vc, -1.5f, -1.6f, -0.3f, 1.5f, -0.6f, 0.4f,
                packedLight, packedOverlay, 0.22f, 0.15f, 0.11f, 1.0f);
        pose.popPose();

        // 4. Crooked Mid-Cone Segment (tilted playfully to the side!)
        pose.pushPose();
        pose.translate(0.5f, 9.2f / 16f, 0.5f);
        pose.mulPose(Axis.ZP.rotationDegrees(14.0f + idleSway * 0.8f));
        pose.mulPose(Axis.XP.rotationDegrees(-10.0f + tipNod * 0.4f));
        pose.translate(-0.5f, -9.2f / 16f, -0.5f);

        BoxRenderer.drawBoxPx(pose, vc, 4.4f, 9.0f, 4.4f, 11.6f, 14.0f, 11.6f,
                packedLight, packedOverlay, 0.92f, 0.84f, 0.74f, 1.0f);

        // 5. Drooping Pointed Wizard Tip (nods expressively!)
        pose.pushPose();
        pose.translate(0.5f, 13.6f / 16f, 0.5f);
        pose.mulPose(Axis.XP.rotationDegrees(-26.0f + tipNod));
        pose.mulPose(Axis.ZP.rotationDegrees(18.0f + idleSway));
        pose.translate(-0.5f, -13.6f / 16f, -0.5f);

        BoxRenderer.drawBoxPx(pose, vc, 5.6f, 13.4f, 5.6f, 10.4f, 17.6f, 10.4f,
                packedLight, packedOverlay, 0.88f, 0.80f, 0.70f, 1.0f);
        BoxRenderer.drawBoxPx(pose, vc, 6.7f, 17.2f, 6.7f, 9.3f, 20.4f, 9.3f,
                packedLight, packedOverlay, 0.82f, 0.74f, 0.64f, 1.0f);

        pose.popPose();
        pose.popPose();
        pose.popPose();
        pose.popPose();
    }
}
