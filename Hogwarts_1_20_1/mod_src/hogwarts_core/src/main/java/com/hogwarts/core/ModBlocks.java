package com.hogwarts.core;

import com.hogwarts.core.block.BrassStairSwitchBlock;
import com.hogwarts.core.block.BrassStairSwitchBlockEntity;
import com.hogwarts.core.block.CourtyardBrazierBlock;
import com.hogwarts.core.block.CourtyardBrazierBlockEntity;
import com.hogwarts.core.block.EnchantedCeilingBlock;
import com.hogwarts.core.block.EnchantedCeilingBlockEntity;
import com.hogwarts.core.block.FatLadyFrameBlock;
import com.hogwarts.core.block.FeastPlatterBlock;
import com.hogwarts.core.block.FloatingCandleBlock;
import com.hogwarts.core.block.FloatingCandleBlockEntity;
import com.hogwarts.core.block.GothicCandelabraBlock;
import com.hogwarts.core.block.GothicCandelabraBlockEntity;
import com.hogwarts.core.block.GryffindorNoticeBoardBlock;
import com.hogwarts.core.block.HagridLanternBlock;
import com.hogwarts.core.block.HagridLanternBlockEntity;
import com.hogwarts.core.block.HogwartsChandelierBlock;
import com.hogwarts.core.block.HogwartsChandelierBlockEntity;
import com.hogwarts.core.block.HogwartsWallSconceBlock;
import com.hogwarts.core.block.HogwartsWallSconceBlockEntity;
import com.hogwarts.core.block.HouseBannerBlock;
import com.hogwarts.core.block.HouseHourglassBlock;
import com.hogwarts.core.block.OwlLecternBlock;
import com.hogwarts.core.block.OwlLecternBlockEntity;
import com.hogwarts.core.block.SortingHatBlock;
import com.hogwarts.core.block.SortingHatBlockEntity;
import com.hogwarts.core.block.StairControllerBlock;
import com.hogwarts.core.block.StairControllerBlockEntity;
import com.hogwarts.core.block.StairSafetyGateBlock;
import com.hogwarts.core.block.TrickStepBlock;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.function.Supplier;

public class ModBlocks {
    public static final DeferredRegister<Block> BLOCKS =
            DeferredRegister.create(ForgeRegistries.BLOCKS, HogwartsCoreMod.MODID);
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, HogwartsCoreMod.MODID);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(ForgeRegistries.BLOCK_ENTITY_TYPES, HogwartsCoreMod.MODID);

    private static <T extends Block> RegistryObject<T> reg(String name, Supplier<T> sup) {
        RegistryObject<T> b = BLOCKS.register(name, sup);
        ITEMS.register(name, () -> new BlockItem(b.get(), new Item.Properties()));
        return b;
    }

    public static final RegistryObject<Block> HOGWARTS_LIMESTONE = reg("hogwarts_limestone",
            () -> new Block(BlockBehaviour.Properties.copy(Blocks.STONE_BRICKS).strength(2.5f, 8.0f)));

    public static final RegistryObject<Block> HOGWARTS_LIMESTONE_CARVED = reg("hogwarts_limestone_carved",
            () -> new Block(BlockBehaviour.Properties.copy(Blocks.CHISELED_STONE_BRICKS).strength(2.5f, 8.0f)));

    public static final RegistryObject<Block> HOGWARTS_WAINSCOT = reg("hogwarts_wainscot",
            () -> new Block(BlockBehaviour.Properties.copy(Blocks.DARK_OAK_PLANKS).strength(2.0f, 5.0f)));

    public static final RegistryObject<StairBlock> CARPETED_LIMESTONE_STAIR = reg("carpeted_limestone_stair",
            () -> new StairBlock(() -> HOGWARTS_LIMESTONE.get().defaultBlockState(),
                    BlockBehaviour.Properties.copy(Blocks.STONE_BRICK_STAIRS).strength(2.5f, 8.0f)));

    public static final RegistryObject<TrickStepBlock> TRICK_STEP = reg("trick_step",
            () -> new TrickStepBlock(() -> HOGWARTS_LIMESTONE.get().defaultBlockState(),
                    BlockBehaviour.Properties.copy(Blocks.STONE_BRICK_STAIRS).strength(2.5f, 8.0f)));

    public static final RegistryObject<FloatingCandleBlock> FLOATING_CANDLE = reg("floating_candle",
            () -> new FloatingCandleBlock(BlockBehaviour.Properties.of()
                    .noCollission()
                    .noOcclusion()
                    .instabreak()
                    .sound(SoundType.CANDLE)
                    .lightLevel(s -> 15)));

    public static final RegistryObject<FatLadyFrameBlock> FAT_LADY_FRAME = reg("fat_lady_frame",
            () -> new FatLadyFrameBlock(BlockBehaviour.Properties.copy(Blocks.DARK_OAK_PLANKS)
                    .noOcclusion()
                    .strength(3.0f, 9.0f)));

    public static final RegistryObject<HouseHourglassBlock> GRYFFINDOR_HOURGLASS = reg("gryffindor_hourglass",
            () -> new HouseHourglassBlock("house.hogwarts_core.gryffindor", "§c", 482));
    public static final RegistryObject<HouseHourglassBlock> SLYTHERIN_HOURGLASS = reg("slytherin_hourglass",
            () -> new HouseHourglassBlock("house.hogwarts_core.slytherin", "§2", 472));
    public static final RegistryObject<HouseHourglassBlock> RAVENCLAW_HOURGLASS = reg("ravenclaw_hourglass",
            () -> new HouseHourglassBlock("house.hogwarts_core.ravenclaw", "§9", 426));
    public static final RegistryObject<HouseHourglassBlock> HUFFLEPUFF_HOURGLASS = reg("hufflepuff_hourglass",
            () -> new HouseHourglassBlock("house.hogwarts_core.hufflepuff", "§f", 352));

    public static final RegistryObject<StairControllerBlock> STAIR_CONTROLLER = reg("stair_controller",
            () -> new StairControllerBlock(BlockBehaviour.Properties.copy(Blocks.DEEPSLATE_BRICKS).strength(3.0f, 10.0f)));

    public static final RegistryObject<BrassStairSwitchBlock> BRASS_STAIR_SWITCH = reg("brass_stair_switch",
            () -> new BrassStairSwitchBlock(BlockBehaviour.Properties.of()
                    .noCollission()
                    .noOcclusion()
                    .sound(SoundType.METAL)
                    .strength(1.5f)
                    .lightLevel(s -> 6)));

    public static final RegistryObject<EnchantedCeilingBlock> ENCHANTED_CEILING = reg("enchanted_ceiling",
            () -> new EnchantedCeilingBlock(BlockBehaviour.Properties.of()
                    .sound(SoundType.AMETHYST)
                    .strength(3.0f, 12.0f)
                    .lightLevel(s -> 9)));

    public static final RegistryObject<OwlLecternBlock> OWL_LECTERN = reg("owl_lectern",
            () -> new OwlLecternBlock(BlockBehaviour.Properties.copy(Blocks.DARK_OAK_PLANKS)
                    .noOcclusion()
                    .strength(2.5f, 8.0f)
                    .lightLevel(s -> 6)));

    public static final RegistryObject<SortingHatBlock> SORTING_HAT = reg("sorting_hat",
            () -> new SortingHatBlock(BlockBehaviour.Properties.of()
                    .noOcclusion()
                    .sound(SoundType.WOOL)
                    .strength(1.5f, 6.0f)
                    .lightLevel(s -> 4)));

    public static final RegistryObject<FeastPlatterBlock> FEAST_PLATTER = reg("feast_platter",
            () -> new FeastPlatterBlock(BlockBehaviour.Properties.of()
                    .noOcclusion()
                    .sound(SoundType.METAL)
                    .strength(1.0f, 4.0f)
                    .lightLevel(s -> 3)));

    private static BlockBehaviour.Properties bannerProps() {
        return BlockBehaviour.Properties.of()
                .noCollission()
                .noOcclusion()
                .sound(SoundType.WOOL)
                .strength(1.0f, 4.0f)
                .lightLevel(s -> 5);
    }

    public static final RegistryObject<HouseBannerBlock> HOUSE_BANNER_GRYFFINDOR = reg("house_banner_gryffindor",
            () -> new HouseBannerBlock(bannerProps()));
    public static final RegistryObject<HouseBannerBlock> HOUSE_BANNER_HUFFLEPUFF = reg("house_banner_hufflepuff",
            () -> new HouseBannerBlock(bannerProps()));
    public static final RegistryObject<HouseBannerBlock> HOUSE_BANNER_RAVENCLAW = reg("house_banner_ravenclaw",
            () -> new HouseBannerBlock(bannerProps()));
    public static final RegistryObject<HouseBannerBlock> HOUSE_BANNER_SLYTHERIN = reg("house_banner_slytherin",
            () -> new HouseBannerBlock(bannerProps()));

    public static final RegistryObject<StairSafetyGateBlock> STAIR_SAFETY_GATE = reg("stair_safety_gate",
            () -> new StairSafetyGateBlock(BlockBehaviour.Properties.of()
                    .noOcclusion()
                    .sound(SoundType.METAL)
                    .strength(3.0f, 10.0f)
                    .lightLevel(s -> s.getValue(StairSafetyGateBlock.OPEN) ? 2 : 7)));

    public static final RegistryObject<HagridLanternBlock> HAGRID_LANTERN = reg("hagrid_lantern",
            () -> new HagridLanternBlock(BlockBehaviour.Properties.of()
                    .noOcclusion()
                    .sound(SoundType.LANTERN)
                    .strength(2.0f, 6.0f)
                    .lightLevel(s -> 15)));

    public static final RegistryObject<HogwartsChandelierBlock> HOGWARTS_CHANDELIER = reg("hogwarts_chandelier",
            () -> new HogwartsChandelierBlock(BlockBehaviour.Properties.of()
                    .noCollission()
                    .noOcclusion()
                    .sound(SoundType.METAL)
                    .strength(2.5f, 8.0f)
                    .lightLevel(s -> 15)));

    public static final RegistryObject<GothicCandelabraBlock> GOTHIC_CANDELABRA = reg("gothic_candelabra",
            () -> new GothicCandelabraBlock(BlockBehaviour.Properties.of()
                    .noOcclusion()
                    .sound(SoundType.METAL)
                    .strength(2.0f, 6.0f)
                    .lightLevel(s -> 15)));

    public static final RegistryObject<CourtyardBrazierBlock> COURTYARD_BRAZIER = reg("courtyard_brazier",
            () -> new CourtyardBrazierBlock(BlockBehaviour.Properties.of()
                    .noOcclusion()
                    .sound(SoundType.METAL)
                    .strength(3.0f, 9.0f)
                    .lightLevel(s -> 15)));

    public static final RegistryObject<HogwartsWallSconceBlock> HOGWARTS_WALL_SCONCE = reg("hogwarts_wall_sconce",
            () -> new HogwartsWallSconceBlock(BlockBehaviour.Properties.of()
                    .noCollission()
                    .noOcclusion()
                    .sound(SoundType.METAL)
                    .strength(1.5f, 5.0f)
                    .lightLevel(s -> 15)));

    public static final RegistryObject<GryffindorNoticeBoardBlock> GRYFFINDOR_NOTICE_BOARD = reg("gryffindor_notice_board",
            () -> new GryffindorNoticeBoardBlock(BlockBehaviour.Properties.copy(Blocks.DARK_OAK_PLANKS)
                    .noOcclusion()
                    .strength(1.5f, 5.0f)
                    .lightLevel(s -> 5)));

    public static final RegistryObject<BlockEntityType<StairControllerBlockEntity>> STAIR_CONTROLLER_BE =
            BLOCK_ENTITIES.register("stair_controller",
                    () -> BlockEntityType.Builder.of(StairControllerBlockEntity::new, STAIR_CONTROLLER.get()).build(null));

    public static final RegistryObject<BlockEntityType<BrassStairSwitchBlockEntity>> BRASS_STAIR_SWITCH_BE =
            BLOCK_ENTITIES.register("brass_stair_switch",
                    () -> BlockEntityType.Builder.of(BrassStairSwitchBlockEntity::new, BRASS_STAIR_SWITCH.get()).build(null));

    public static final RegistryObject<BlockEntityType<FloatingCandleBlockEntity>> FLOATING_CANDLE_BE =
            BLOCK_ENTITIES.register("floating_candle",
                    () -> BlockEntityType.Builder.of(FloatingCandleBlockEntity::new, FLOATING_CANDLE.get()).build(null));

    public static final RegistryObject<BlockEntityType<SortingHatBlockEntity>> SORTING_HAT_BE =
            BLOCK_ENTITIES.register("sorting_hat",
                    () -> BlockEntityType.Builder.of(SortingHatBlockEntity::new, SORTING_HAT.get()).build(null));

    public static final RegistryObject<BlockEntityType<OwlLecternBlockEntity>> OWL_LECTERN_BE =
            BLOCK_ENTITIES.register("owl_lectern",
                    () -> BlockEntityType.Builder.of(OwlLecternBlockEntity::new, OWL_LECTERN.get()).build(null));

    public static final RegistryObject<BlockEntityType<HagridLanternBlockEntity>> HAGRID_LANTERN_BE =
            BLOCK_ENTITIES.register("hagrid_lantern",
                    () -> BlockEntityType.Builder.of(HagridLanternBlockEntity::new, HAGRID_LANTERN.get()).build(null));

    public static final RegistryObject<BlockEntityType<HogwartsChandelierBlockEntity>> HOGWARTS_CHANDELIER_BE =
            BLOCK_ENTITIES.register("hogwarts_chandelier",
                    () -> BlockEntityType.Builder.of(HogwartsChandelierBlockEntity::new, HOGWARTS_CHANDELIER.get()).build(null));

    public static final RegistryObject<BlockEntityType<GothicCandelabraBlockEntity>> GOTHIC_CANDELABRA_BE =
            BLOCK_ENTITIES.register("gothic_candelabra",
                    () -> BlockEntityType.Builder.of(GothicCandelabraBlockEntity::new, GOTHIC_CANDELABRA.get()).build(null));

    public static final RegistryObject<BlockEntityType<CourtyardBrazierBlockEntity>> COURTYARD_BRAZIER_BE =
            BLOCK_ENTITIES.register("courtyard_brazier",
                    () -> BlockEntityType.Builder.of(CourtyardBrazierBlockEntity::new, COURTYARD_BRAZIER.get()).build(null));

    public static final RegistryObject<BlockEntityType<HogwartsWallSconceBlockEntity>> HOGWARTS_WALL_SCONCE_BE =
            BLOCK_ENTITIES.register("hogwarts_wall_sconce",
                    () -> BlockEntityType.Builder.of(HogwartsWallSconceBlockEntity::new, HOGWARTS_WALL_SCONCE.get()).build(null));

    public static final RegistryObject<BlockEntityType<EnchantedCeilingBlockEntity>> ENCHANTED_CEILING_BE =
            BLOCK_ENTITIES.register("enchanted_ceiling",
                    () -> BlockEntityType.Builder.of(EnchantedCeilingBlockEntity::new, ENCHANTED_CEILING.get()).build(null));
}
