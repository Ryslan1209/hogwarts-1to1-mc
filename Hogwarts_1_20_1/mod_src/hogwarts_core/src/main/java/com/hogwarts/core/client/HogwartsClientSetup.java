package com.hogwarts.core.client;

import com.hogwarts.core.HogwartsCoreMod;
import com.hogwarts.core.ModBlocks;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = HogwartsCoreMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class HogwartsClientSetup {
    @SubscribeEvent
    public static void onRegisterRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(ModBlocks.FLOATING_CANDLE_BE.get(), FloatingCandleRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.SORTING_HAT_BE.get(), SortingHatRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.OWL_LECTERN_BE.get(), OwlLecternRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.HOGWARTS_CHANDELIER_BE.get(), HogwartsChandelierRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.GOTHIC_CANDELABRA_BE.get(), GothicCandelabraRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.COURTYARD_BRAZIER_BE.get(), CourtyardBrazierRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.HOGWARTS_WALL_SCONCE_BE.get(), HogwartsWallSconceRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.ENCHANTED_CEILING_BE.get(), EnchantedCeilingRenderer::new);
    }
}
