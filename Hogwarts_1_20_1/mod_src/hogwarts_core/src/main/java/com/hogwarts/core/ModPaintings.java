package com.hogwarts.core;

import net.minecraft.world.entity.decoration.PaintingVariant;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public class ModPaintings {
    public static final DeferredRegister<PaintingVariant> PAINTING_VARIANTS =
            DeferredRegister.create(ForgeRegistries.PAINTING_VARIANTS, HogwartsCoreMod.MODID);

    private static RegistryObject<PaintingVariant> p(String name, int wBlocks, int hBlocks) {
        return PAINTING_VARIANTS.register(name, () -> new PaintingVariant(wBlocks * 16, hBlocks * 16));
    }

    // Iconic Hogwarts Portraits (32 unique animated portraits!)
    public static final RegistryObject<PaintingVariant> FAT_LADY = p("fat_lady", 3, 4);
    public static final RegistryObject<PaintingVariant> FOUNDER_GRYFFINDOR = p("founder_gryffindor", 2, 3);
    public static final RegistryObject<PaintingVariant> FOUNDER_SLYTHERIN = p("founder_slytherin", 2, 3);
    public static final RegistryObject<PaintingVariant> FOUNDER_RAVENCLAW = p("founder_ravenclaw", 2, 3);
    public static final RegistryObject<PaintingVariant> FOUNDER_HUFFLEPUFF = p("founder_hufflepuff", 2, 3);

    public static final RegistryObject<PaintingVariant> HEADMASTER_ALBUS = p("headmaster_albus", 2, 3);
    public static final RegistryObject<PaintingVariant> FAWKES_PHOENIX = p("fawkes_phoenix", 2, 3);
    public static final RegistryObject<PaintingVariant> GLOWING_POTIONS = p("glowing_potions", 2, 3);
    public static final RegistryObject<PaintingVariant> CANDLELIT_ARCH = p("candlelit_arch", 2, 3);
    public static final RegistryObject<PaintingVariant> SIR_CADOGAN = p("sir_cadogan", 2, 2);

    public static final RegistryObject<PaintingVariant> GRIMOIRE_SPELLS = p("grimoire_spells", 1, 2);
    public static final RegistryObject<PaintingVariant> CANDLE_GALLERY = p("candle_gallery", 1, 2);
    public static final RegistryObject<PaintingVariant> WIZARD_SCHOLAR_3 = p("wizard_scholar_3", 2, 3);
    public static final RegistryObject<PaintingVariant> HOGWARTS_CREST = p("hogwarts_crest", 2, 2);
    public static final RegistryObject<PaintingVariant> GOLDEN_PHOENIX = p("golden_phoenix", 2, 3);
    public static final RegistryObject<PaintingVariant> ALCHEMY_VIALS = p("alchemy_vials", 1, 2);

    public static final RegistryObject<PaintingVariant> WITCH_PORTRAIT_1 = p("witch_portrait_1", 1, 2);
    public static final RegistryObject<PaintingVariant> BLACK_LAKE_BOATS = p("black_lake_boats", 2, 3);
    public static final RegistryObject<PaintingVariant> MAGICAL_ORRERY = p("magical_orrery", 2, 2);
    public static final RegistryObject<PaintingVariant> PHOENIX_FLAME = p("phoenix_flame", 1, 2);
    public static final RegistryObject<PaintingVariant> WITCH_PORTRAIT_5 = p("witch_portrait_5", 2, 3);
    public static final RegistryObject<PaintingVariant> RUNES_TOME = p("runes_tome", 2, 2);

    public static final RegistryObject<PaintingVariant> HERALDIC_SHIELD = p("heraldic_shield", 2, 2);
    public static final RegistryObject<PaintingVariant> GOLDEN_SNITCH = p("golden_snitch", 2, 2);
    public static final RegistryObject<PaintingVariant> MEDIEVAL_NOBLE_3 = p("medieval_noble_3", 1, 2);
    public static final RegistryObject<PaintingVariant> MEDIEVAL_NOBLE_4 = p("medieval_noble_4", 1, 2);

    public static final RegistryObject<PaintingVariant> HOGWARTS_CASTLE_DUSK = p("hogwarts_castle_dusk", 4, 3);
    public static final RegistryObject<PaintingVariant> FORBIDDEN_FOREST_MOON = p("forbidden_forest_moon", 3, 2);
    public static final RegistryObject<PaintingVariant> QUIDDITCH_SKIES = p("quidditch_skies", 3, 2);
    public static final RegistryObject<PaintingVariant> ASTRONOMICAL_CHART = p("astronomical_chart", 2, 2);
    public static final RegistryObject<PaintingVariant> ANCIENT_LIBRARY = p("ancient_library", 3, 2);
    public static final RegistryObject<PaintingVariant> MOONLIT_BLACK_LAKE = p("moonlit_black_lake", 2, 3);
}
