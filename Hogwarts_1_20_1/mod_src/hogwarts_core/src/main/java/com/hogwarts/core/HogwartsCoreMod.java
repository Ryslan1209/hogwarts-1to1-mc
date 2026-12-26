package com.hogwarts.core;

import com.hogwarts.core.block.FatLadyFrameBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.core.registries.Registries;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.ServerChatEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

import java.util.Locale;

@Mod(HogwartsCoreMod.MODID)
public class HogwartsCoreMod {
    public static final String MODID = "hogwarts_core";

    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, MODID);

    public static final RegistryObject<CreativeModeTab> HOGWARTS_TAB = TABS.register("hogwarts_tab",
            () -> CreativeModeTab.builder()
                    .title(Component.literal("Хогвартс 1:1"))
                    .icon(() -> new ItemStack(ModBlocks.FLOATING_CANDLE.get()))
                    .displayItems((params, output) -> {
                        output.accept(ModBlocks.FLOATING_CANDLE.get());
                        output.accept(ModBlocks.HOGWARTS_CHANDELIER.get());
                        output.accept(ModBlocks.GOTHIC_CANDELABRA.get());
                        output.accept(ModBlocks.COURTYARD_BRAZIER.get());
                        output.accept(ModBlocks.HOGWARTS_WALL_SCONCE.get());
                        output.accept(ModBlocks.HOGWARTS_LIMESTONE.get());
                        output.accept(ModBlocks.HOGWARTS_LIMESTONE_CARVED.get());
                        output.accept(ModBlocks.HOGWARTS_WAINSCOT.get());
                        output.accept(ModBlocks.CARPETED_LIMESTONE_STAIR.get());
                        output.accept(ModBlocks.TRICK_STEP.get());
                        output.accept(ModBlocks.FAT_LADY_FRAME.get());
                        output.accept(ModBlocks.GRYFFINDOR_HOURGLASS.get());
                        output.accept(ModBlocks.SLYTHERIN_HOURGLASS.get());
                        output.accept(ModBlocks.RAVENCLAW_HOURGLASS.get());
                        output.accept(ModBlocks.HUFFLEPUFF_HOURGLASS.get());
                        output.accept(ModBlocks.STAIR_CONTROLLER.get());
                        output.accept(ModBlocks.BRASS_STAIR_SWITCH.get());
                        output.accept(ModBlocks.STAIR_SAFETY_GATE.get());
                        output.accept(ModBlocks.HAGRID_LANTERN.get());
                        output.accept(ModBlocks.ENCHANTED_CEILING.get());
                        output.accept(ModBlocks.OWL_LECTERN.get());
                        output.accept(ModBlocks.SORTING_HAT.get());
                        output.accept(ModBlocks.FEAST_PLATTER.get());
                        output.accept(ModBlocks.HOUSE_BANNER_GRYFFINDOR.get());
                        output.accept(ModBlocks.GRYFFINDOR_NOTICE_BOARD.get());
                        output.accept(ModBlocks.HOUSE_BANNER_HUFFLEPUFF.get());
                        output.accept(ModBlocks.HOUSE_BANNER_RAVENCLAW.get());
                        output.accept(ModBlocks.HOUSE_BANNER_SLYTHERIN.get());
                    })
                    .build());

    public HogwartsCoreMod() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();
        ModBlocks.BLOCKS.register(modBus);
        ModBlocks.ITEMS.register(modBus);
        ModBlocks.BLOCK_ENTITIES.register(modBus);
        ModPaintings.PAINTING_VARIANTS.register(modBus);
        TABS.register(modBus);
        MinecraftForge.EVENT_BUS.register(this);
    }

    @SubscribeEvent
    public void onServerChat(ServerChatEvent event) {
        String norm = event.getRawText()
                .toLowerCase(Locale.ROOT)
                .replaceAll("[^a-zа-яё0-9\\s]", " ")
                .replaceAll("\\s+", " ")
                .trim();
        boolean validPassword = norm.equals("капут драконис")
                || norm.equals("caput draconis")
                || norm.equals("фортуна майор")
                || norm.equals("fortuna major")
                || norm.equals("свиной пятачок")
                || norm.equals("pig snout");
        if (!validPassword) {
            return;
        }
        ServerPlayer player = event.getPlayer();
        ServerLevel level = player.serverLevel();
        BlockPos center = player.blockPosition();
        for (BlockPos p : BlockPos.betweenClosed(center.offset(-7, -3, -7), center.offset(7, 4, 7))) {
            if (level.getBlockState(p).getBlock() instanceof FatLadyFrameBlock fatLady) {
                fatLady.openDoorGroup(level, p.immutable(), player);
                return;
            }
        }
    }
}
