package com.hogwarts.core.client;

import com.hogwarts.core.HogwartsCoreMod;
import com.hogwarts.core.block.EnchantedCeilingBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

import java.util.Random;

public class EnchantedCeilingRenderer implements BlockEntityRenderer<EnchantedCeilingBlockEntity> {
    private static final ResourceLocation SKY_FLAT_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/enchanted_sky_flat.png");
    private static final ResourceLocation CLOUD_TEX =
            new ResourceLocation(HogwartsCoreMod.MODID, "textures/block/enchanted_cloud.png");

    // Full flat Great Hall ceiling span relative to center block (0, 93, +78)
    // Tucks 0.5 blocks into stone perimeter walls so ZERO edge sliver gaps exist!
    private static final float X0 = -15.5f;
    private static final float X1 = 16.5f;
    private static final float Z0 = -33.5f;
    private static final float Z1 = 34.5f;
    private static final float CX = 0.5f;
    private static final float CZ = 0.5f;
    private static final float HALF_W = (X1 - X0) * 0.5f;
    private static final float HALF_L = (Z1 - Z0) * 0.5f;

    // 160 deterministic twinkling stars across the flat ceiling
    private static final int STAR_COUNT = 160;
    private static final float[] STAR_X = new float[STAR_COUNT];
    private static final float[] STAR_Z = new float[STAR_COUNT];
    private static final float[] STAR_SIZE = new float[STAR_COUNT];
    private static final float[] STAR_SPEED = new float[STAR_COUNT];
    private static final float[] STAR_PHASE = new float[STAR_COUNT];
    private static final float[] STAR_R = new float[STAR_COUNT];
    private static final float[] STAR_G = new float[STAR_COUNT];
    private static final float[] STAR_B = new float[STAR_COUNT];

    // 26 soft multi-layer drifting cloud puffs
    private static final int CLOUD_COUNT = 26;
    private static final float[] CLD_X = new float[CLOUD_COUNT];
    private static final float[] CLD_Z0 = new float[CLOUD_COUNT];
    private static final float[] CLD_W = new float[CLOUD_COUNT];
    private static final float[] CLD_L = new float[CLOUD_COUNT];
    private static final float[] CLD_SPD = new float[CLOUD_COUNT];
    private static final float[] CLD_LAYER = new float[CLOUD_COUNT];
    private static final float[] CLD_OPAC = new float[CLOUD_COUNT];

    static {
        Random rng = new Random(19910901L);
        for (int i = 0; i < STAR_COUNT; i++) {
            STAR_X[i] = X0 + 0.8f + rng.nextFloat() * (X1 - X0 - 1.6f);
            STAR_Z[i] = Z0 + 0.8f + rng.nextFloat() * (Z1 - Z0 - 1.6f);
            STAR_SIZE[i] = 0.08f + rng.nextFloat() * 0.14f;
            STAR_SPEED[i] = 0.03f + rng.nextFloat() * 0.07f;
            STAR_PHASE[i] = rng.nextFloat() * (float) (Math.PI * 2.0);
            int tint = rng.nextInt(5);
            if (tint == 0) {
                STAR_R[i] = 0.80f; STAR_G[i] = 0.89f; STAR_B[i] = 1.00f; // pale sapphire
            } else if (tint == 1) {
                STAR_R[i] = 1.00f; STAR_G[i] = 0.93f; STAR_B[i] = 0.72f; // antique gold
            } else {
                STAR_R[i] = 0.96f; STAR_G[i] = 0.97f; STAR_B[i] = 1.00f; // crisp white
            }
        }
        for (int i = 0; i < CLOUD_COUNT; i++) {
            CLD_W[i] = 6.5f + rng.nextFloat() * 8.5f;
            CLD_L[i] = 8.5f + rng.nextFloat() * 10.5f;
            CLD_X[i] = X0 + 2.0f + rng.nextFloat() * (X1 - X0 - 4.0f);
            CLD_Z0[i] = rng.nextFloat();
            boolean lower = i % 2 == 0;
            CLD_LAYER[i] = lower ? -0.095f : -0.075f;
            CLD_SPD[i] = lower ? (0.018f + rng.nextFloat() * 0.012f) : (0.009f + rng.nextFloat() * 0.007f);
            CLD_OPAC[i] = lower ? (0.58f + rng.nextFloat() * 0.25f) : (0.36f + rng.nextFloat() * 0.22f);
        }
    }

    public EnchantedCeilingRenderer(BlockEntityRendererProvider.Context ctx) {}

    @Override
    public int getViewDistance() {
        return 256;
    }

    @Override
    public boolean shouldRenderOffScreen(EnchantedCeilingBlockEntity be) {
        return true;
    }

    @Override
    public boolean shouldRender(EnchantedCeilingBlockEntity be, Vec3 camPos) {
        double dx = (be.getBlockPos().getX() + 0.5) - camPos.x;
        double dy = (be.getBlockPos().getY() + 0.5) - camPos.y;
        double dz = (be.getBlockPos().getZ() + 0.5) - camPos.z;
        return (dx * dx + dy * dy + dz * dz) < (256.0 * 256.0);
    }

    @Override
    public void render(EnchantedCeilingBlockEntity be, float partialTick, PoseStack pose,
                       MultiBufferSource buffer, int packedLight, int packedOverlay) {
        Level level = be.getLevel();
        float tod = level != null ? level.getTimeOfDay(partialTick) : 0.55f;
        float rain = level != null ? level.getRainLevel(partialTick) : 0.0f;
        float thunder = level != null ? level.getThunderLevel(partialTick) : 0.0f;
        float time = (level != null ? level.getGameTime() : 0L) + partialTick;

        // Smooth continuous day / sunset / night / storm weights from live world time!
        float sunCos = (float) Math.cos(tod * Math.PI * 2.0);
        float dayF = Mth.clamp(sunCos * 1.55f + 0.35f, 0.0f, 1.0f);
        float nightF = 1.0f - dayF;
        float twilF = Mth.clamp(1.0f - Math.abs(sunCos) * 3.0f, 0.0f, 1.0f) * (1.0f - rain * 0.7f);
        float lightning = (thunder > 0.25f && Math.sin(time * 0.73f) * Math.sin(time * 2.19f) > 0.96f) ? 0.55f : 0.0f;

        // Zenith & horizon-edge sky colors
        float zR = 0.032f * nightF + 0.32f * dayF;
        float zG = 0.045f * nightF + 0.58f * dayF;
        float zB = 0.135f * nightF + 0.94f * dayF;

        float eR = 0.065f * nightF + 0.54f * dayF;
        float eG = 0.082f * nightF + 0.76f * dayF;
        float eB = 0.195f * nightF + 0.98f * dayF;

        // Sunset / dawn rose-amber-violet tint
        zR = Mth.lerp(twilF * 0.65f, zR, 0.18f);
        zG = Mth.lerp(twilF * 0.65f, zG, 0.16f);
        zB = Mth.lerp(twilF * 0.65f, zB, 0.38f);
        eR = Mth.lerp(twilF * 0.85f, eR, 0.68f);
        eG = Mth.lerp(twilF * 0.85f, eG, 0.32f);
        eB = Mth.lerp(twilF * 0.85f, eB, 0.36f);

        // Scottish rain / storm slate-gray lerp
        float storm = Mth.clamp(rain * 0.78f + thunder * 0.18f, 0.0f, 0.92f);
        zR = Mth.lerp(storm, zR, 0.13f);
        zG = Mth.lerp(storm, zG, 0.16f);
        zB = Mth.lerp(storm, zB, 0.22f);
        eR = Mth.lerp(storm, eR, 0.20f);
        eG = Mth.lerp(storm, eG, 0.23f);
        eB = Mth.lerp(storm, eB, 0.30f);

        if (lightning > 0.0f) {
            zR = Mth.clamp(zR + lightning, 0.0f, 1.0f);
            zG = Mth.clamp(zG + lightning, 0.0f, 1.0f);
            zB = Mth.clamp(zB + lightning * 1.15f, 0.0f, 1.0f);
            eR = Mth.clamp(eR + lightning * 0.8f, 0.0f, 1.0f);
            eG = Mth.clamp(eG + lightning * 0.85f, 0.0f, 1.0f);
            eB = Mth.clamp(eB + lightning, 0.0f, 1.0f);
        }

        PoseStack.Pose last = pose.last();
        Matrix4f m = last.pose();
        Matrix3f n = last.normal();

        // ---- LAYER 1: SEAMLESS GRADIENT SKY BACKDROP (6x12 mesh, y = -0.02) ----
        VertexConsumer skyVc = buffer.getBuffer(RenderType.entityCutoutNoCull(SKY_FLAT_TEX));
        int nx = 6, nz = 12;
        float ySky = -0.02f;
        for (int ix = 0; ix < nx; ix++) {
            float xa = Mth.lerp(ix / (float) nx, X0, X1);
            float xb = Mth.lerp((ix + 1) / (float) nx, X0, X1);
            for (int iz = 0; iz < nz; iz++) {
                float za = Mth.lerp(iz / (float) nz, Z0, Z1);
                float zb = Mth.lerp((iz + 1) / (float) nz, Z0, Z1);
                float c0 = edgeFactor(xa, zb);
                float c1 = edgeFactor(xa, za);
                float c2 = edgeFactor(xb, za);
                float c3 = edgeFactor(xb, zb);
                skyVc.vertex(m, xa, ySky, zb).color(Mth.lerp(c0, zR, eR), Mth.lerp(c0, zG, eG), Mth.lerp(c0, zB, eB), 1f)
                        .uv(0f, 1f).overlayCoords(packedOverlay).uv2(LightTexture.FULL_BRIGHT).normal(n, 0f, -1f, 0f).endVertex();
                skyVc.vertex(m, xa, ySky, za).color(Mth.lerp(c1, zR, eR), Mth.lerp(c1, zG, eG), Mth.lerp(c1, zB, eB), 1f)
                        .uv(0f, 0f).overlayCoords(packedOverlay).uv2(LightTexture.FULL_BRIGHT).normal(n, 0f, -1f, 0f).endVertex();
                skyVc.vertex(m, xb, ySky, za).color(Mth.lerp(c2, zR, eR), Mth.lerp(c2, zG, eG), Mth.lerp(c2, zB, eB), 1f)
                        .uv(1f, 0f).overlayCoords(packedOverlay).uv2(LightTexture.FULL_BRIGHT).normal(n, 0f, -1f, 0f).endVertex();
                skyVc.vertex(m, xb, ySky, zb).color(Mth.lerp(c3, zR, eR), Mth.lerp(c3, zG, eG), Mth.lerp(c3, zB, eB), 1f)
                        .uv(1f, 1f).overlayCoords(packedOverlay).uv2(LightTexture.FULL_BRIGHT).normal(n, 0f, -1f, 0f).endVertex();
            }
        }

        // ---- LAYER 2: TWINKLING STARS (160 individual stars, visible at night & clear skies) ----
        float starBaseAlpha = nightF * (1.0f - rain * 0.85f);
        if (starBaseAlpha > 0.03f) {
            VertexConsumer starVc = buffer.getBuffer(RenderType.entityTranslucent(SKY_FLAT_TEX));
            float yStar = -0.048f;
            for (int i = 0; i < STAR_COUNT; i++) {
                float tw = 0.45f + 0.55f * (float) Math.sin(time * STAR_SPEED[i] + STAR_PHASE[i]);
                float a = Mth.clamp(starBaseAlpha * tw, 0.0f, 1.0f);
                float hs = STAR_SIZE[i];
                drawDownQuad(starVc, m, n,
                        STAR_X[i] - hs, STAR_Z[i] - hs, STAR_X[i] + hs, STAR_Z[i] + hs,
                        yStar, STAR_R[i], STAR_G[i], STAR_B[i], a, packedOverlay);
            }
        }

        // ---- LAYER 3: MOVING SUN & MOON (cross smoothly east-west across the Great Hall!) ----
        float clearF = 1.0f - rain * 0.78f;
        if (dayF > 0.08f && clearF > 0.08f) {
            float sx = CX + (float) Math.sin(tod * Math.PI * 2.0) * 10.5f;
            float sz = CZ - 8.0f + (float) Math.sin(tod * Math.PI * 2.0) * 10.0f;
            VertexConsumer haloVc = buffer.getBuffer(RenderType.entityTranslucent(CLOUD_TEX));
            drawDownQuad(haloVc, m, n, sx - 6.0f, sz - 6.0f, sx + 6.0f, sz + 6.0f,
                    -0.042f, 1.0f, 0.90f, 0.58f, 0.42f * dayF * clearF, packedOverlay);
            VertexConsumer diskVc = buffer.getBuffer(RenderType.entityTranslucent(SKY_FLAT_TEX));
            drawDownQuad(diskVc, m, n, sx - 1.35f, sz - 1.35f, sx + 1.35f, sz + 1.35f,
                    -0.056f, 1.0f, 0.97f, 0.80f, Mth.clamp(dayF * clearF, 0f, 1f), packedOverlay);
        }
        if (nightF > 0.12f && clearF > 0.10f) {
            float mtod = (tod + 0.5f) % 1.0f;
            float mx = CX + (float) Math.sin(mtod * Math.PI * 2.0) * 9.5f;
            float mz = CZ + 6.0f - (float) Math.sin(mtod * Math.PI * 2.0) * 9.0f;
            VertexConsumer haloVc = buffer.getBuffer(RenderType.entityTranslucent(CLOUD_TEX));
            drawDownQuad(haloVc, m, n, mx - 5.2f, mz - 5.2f, mx + 5.2f, mz + 5.2f,
                    -0.042f, 0.72f, 0.84f, 1.0f, 0.34f * nightF * clearF, packedOverlay);
            VertexConsumer diskVc = buffer.getBuffer(RenderType.entityTranslucent(SKY_FLAT_TEX));
            drawDownQuad(diskVc, m, n, mx - 1.15f, mz - 1.15f, mx + 1.15f, mz + 1.15f,
                    -0.056f, 0.92f, 0.95f, 1.0f, Mth.clamp(nightF * clearF, 0f, 1f), packedOverlay);
        }

        // ---- LAYER 4: DRIFTING SOFT MULTI-LAYER CLOUDS (smooth wrap + edge fade!) ----
        float cR = 0.28f * nightF + 0.96f * dayF;
        float cG = 0.33f * nightF + 0.97f * dayF;
        float cB = 0.46f * nightF + 1.00f * dayF;
        cR = Mth.lerp(twilF * 0.75f, cR, 0.95f);
        cG = Mth.lerp(twilF * 0.75f, cG, 0.66f);
        cB = Mth.lerp(twilF * 0.75f, cB, 0.54f);
        cR = Mth.lerp(storm, cR, 0.30f);
        cG = Mth.lerp(storm, cG, 0.33f);
        cB = Mth.lerp(storm, cB, 0.39f);
        if (lightning > 0.0f) {
            cR = Mth.clamp(cR + lightning * 0.9f, 0.0f, 1.0f);
            cG = Mth.clamp(cG + lightning * 0.95f, 0.0f, 1.0f);
            cB = Mth.clamp(cB + lightning, 0.0f, 1.0f);
        }

        float cloudAlphaBoost = 0.52f + rain * 0.45f + dayF * 0.16f;
        VertexConsumer cloudVc = buffer.getBuffer(RenderType.entityTranslucent(CLOUD_TEX));
        float totalZ = Z1 - Z0;
        for (int i = 0; i < CLOUD_COUNT; i++) {
            float progress = (CLD_Z0[i] + time * CLD_SPD[i] * 0.01f) % 1.0f;
            float cz = Z0 + progress * totalZ;
            float driftX = CLD_X[i] + (float) Math.sin(time * 0.004f + i * 1.3f) * 2.2f;
            float hw = CLD_W[i] * 0.5f;
            float hl = CLD_L[i] * 0.5f;
            // Clamp quads inside ceiling footprint & softly fade near N/S edges so clouds never pop!
            float qx0 = Math.max(X0 + 0.1f, driftX - hw);
            float qx1 = Math.min(X1 - 0.1f, driftX + hw);
            float qz0 = Math.max(Z0 + 0.1f, cz - hl);
            float qz1 = Math.min(Z1 - 0.1f, cz + hl);
            if (qx1 <= qx0 || qz1 <= qz0) {
                continue;
            }
            float edgeFade = Mth.clamp(Math.min(progress, 1.0f - progress) * 5.0f, 0.0f, 1.0f);
            float alpha = Mth.clamp(CLD_OPAC[i] * cloudAlphaBoost * edgeFade, 0.0f, 0.92f);
            if (alpha <= 0.02f) {
                continue;
            }
            // Sub-UVs so clamped edge clouds crop naturally instead of squishing!
            float u0 = (qx0 - (driftX - hw)) / CLD_W[i];
            float u1 = (qx1 - (driftX - hw)) / CLD_W[i];
            float v0 = (qz0 - (cz - hl)) / CLD_L[i];
            float v1 = (qz1 - (cz - hl)) / CLD_L[i];
            drawDownQuadUV(cloudVc, m, n, qx0, qz0, qx1, qz1, CLD_LAYER[i], u0, v0, u1, v1,
                    cR, cG, cB, alpha, packedOverlay);
        }
    }

    private static float edgeFactor(float x, float z) {
        float dx = Math.abs(x - CX) / HALF_W;
        float dz = Math.abs(z - CZ) / HALF_L;
        return Mth.clamp((dx * dx * 0.65f + dz * dz * 0.35f), 0.0f, 1.0f);
    }

    private static void drawDownQuad(VertexConsumer vc, Matrix4f m, Matrix3f n,
                                     float x0, float z0, float x1, float z1, float y,
                                     float r, float g, float b, float a, int overlay) {
        drawDownQuadUV(vc, m, n, x0, z0, x1, z1, y, 0f, 0f, 1f, 1f, r, g, b, a, overlay);
    }

    private static void drawDownQuadUV(VertexConsumer vc, Matrix4f m, Matrix3f n,
                                       float x0, float z0, float x1, float z1, float y,
                                       float u0, float v0, float u1, float v1,
                                       float r, float g, float b, float a, int overlay) {
        vc.vertex(m, x0, y, z1).color(r, g, b, a).uv(u0, v1).overlayCoords(overlay).uv2(LightTexture.FULL_BRIGHT).normal(n, 0f, -1f, 0f).endVertex();
        vc.vertex(m, x0, y, z0).color(r, g, b, a).uv(u0, v0).overlayCoords(overlay).uv2(LightTexture.FULL_BRIGHT).normal(n, 0f, -1f, 0f).endVertex();
        vc.vertex(m, x1, y, z0).color(r, g, b, a).uv(u1, v0).overlayCoords(overlay).uv2(LightTexture.FULL_BRIGHT).normal(n, 0f, -1f, 0f).endVertex();
        vc.vertex(m, x1, y, z1).color(r, g, b, a).uv(u1, v1).overlayCoords(overlay).uv2(LightTexture.FULL_BRIGHT).normal(n, 0f, -1f, 0f).endVertex();
    }
}
