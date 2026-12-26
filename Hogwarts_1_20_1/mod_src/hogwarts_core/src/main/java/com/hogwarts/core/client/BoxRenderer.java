package com.hogwarts.core.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

public final class BoxRenderer {
    private BoxRenderer() {}

    /**
     * Draw a properly shaded, textured 3D cuboid in pixel coordinates (0..16 = 1 block).
     * Vertex format matches DefaultVertexFormat.NEW_ENTITY (entityCutoutNoCull / entitySolid).
     */
    public static void drawBoxPx(PoseStack pose, VertexConsumer vc,
                                 float x0p, float y0p, float z0p,
                                 float x1p, float y1p, float z1p,
                                 int light, int overlay,
                                 float r, float g, float b, float a) {
        drawBox(pose, vc,
                x0p / 16f, y0p / 16f, z0p / 16f,
                x1p / 16f, y1p / 16f, z1p / 16f,
                light, overlay, r, g, b, a);
    }

    public static void drawBox(PoseStack pose, VertexConsumer vc,
                               float x0, float y0, float z0,
                               float x1, float y1, float z1,
                               int light, int overlay,
                               float r, float g, float b, float a) {
        PoseStack.Pose last = pose.last();
        Matrix4f m = last.pose();
        Matrix3f n = last.normal();

        // UP (+Y)
        quad(vc, m, n, x0, y1, z0, x0, y1, z1, x1, y1, z1, x1, y1, z0, 0, 1, 0, light, overlay, r, g, b, a);
        // DOWN (-Y)
        quad(vc, m, n, x0, y0, z1, x0, y0, z0, x1, y0, z0, x1, y0, z1, 0, -1, 0, light, overlay, r * 0.72f, g * 0.72f, b * 0.72f, a);
        // NORTH (-Z)
        quad(vc, m, n, x1, y1, z0, x1, y0, z0, x0, y0, z0, x0, y1, z0, 0, 0, -1, light, overlay, r * 0.88f, g * 0.88f, b * 0.88f, a);
        // SOUTH (+Z)
        quad(vc, m, n, x0, y1, z1, x0, y0, z1, x1, y0, z1, x1, y1, z1, 0, 0, 1, light, overlay, r * 0.94f, g * 0.94f, b * 0.94f, a);
        // WEST (-X)
        quad(vc, m, n, x0, y1, z0, x0, y0, z0, x0, y0, z1, x0, y1, z1, -1, 0, 0, light, overlay, r * 0.82f, g * 0.82f, b * 0.82f, a);
        // EAST (+X)
        quad(vc, m, n, x1, y1, z1, x1, y0, z1, x1, y0, z0, x1, y1, z0, 1, 0, 0, light, overlay, r * 0.86f, g * 0.86f, b * 0.86f, a);
    }

    private static void quad(VertexConsumer vc, Matrix4f m, Matrix3f n,
                             float x0, float y0, float z0,
                             float x1, float y1, float z1,
                             float x2, float y2, float z2,
                             float x3, float y3, float z3,
                             float nx, float ny, float nz,
                             int light, int overlay,
                             float r, float g, float b, float a) {
        vc.vertex(m, x0, y0, z0).color(r, g, b, a).uv(0f, 0f).overlayCoords(overlay).uv2(light).normal(n, nx, ny, nz).endVertex();
        vc.vertex(m, x1, y1, z1).color(r, g, b, a).uv(0f, 1f).overlayCoords(overlay).uv2(light).normal(n, nx, ny, nz).endVertex();
        vc.vertex(m, x2, y2, z2).color(r, g, b, a).uv(1f, 1f).overlayCoords(overlay).uv2(light).normal(n, nx, ny, nz).endVertex();
        vc.vertex(m, x3, y3, z3).color(r, g, b, a).uv(1f, 0f).overlayCoords(overlay).uv2(light).normal(n, nx, ny, nz).endVertex();
    }
}
