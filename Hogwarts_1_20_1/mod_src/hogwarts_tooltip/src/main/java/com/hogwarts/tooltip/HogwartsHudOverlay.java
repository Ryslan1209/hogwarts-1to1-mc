package com.hogwarts.tooltip;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.decoration.Painting;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.HashMap;
import java.util.Map;

@Mod.EventBusSubscriber(modid = HogwartsTooltipMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public class HogwartsHudOverlay {

    private record TooltipInfo(String title, String subtitle, int titleColor) {}

    private static final Map<String, TooltipInfo> BLOCK_INFO = new HashMap<>();
    private static final Map<String, String> PAINTING_NAMES = new HashMap<>();

    static {
        // Interactive & Landmark Hogwarts custom blocks (plain stone/wainscot intentionally omitted so HUD stays clean!)
        BLOCK_INFO.put("hogwarts_core:sorting_hat",
                new TooltipInfo("Распределяющая шляпа", "ПКМ — пройти распределение на факультет", 0xF5CF6B));
        BLOCK_INFO.put("hogwarts_core:owl_lectern",
                new TooltipInfo("Золотая трибуна-сова Дамблдора", "ПКМ — услышать речь директора Хогвартса", 0xF5CF6B));
        BLOCK_INFO.put("hogwarts_core:feast_platter",
                new TooltipInfo("Золотое пиршественное блюдо", "ПКМ — попробовать пир Большого зала", 0xF2C25E));
        BLOCK_INFO.put("hogwarts_core:enchanted_ceiling",
                new TooltipInfo("Зачарованный потолок Большого зала", "Отражает звёздное небо над Хогвартсом", 0x9CC2FF));
        BLOCK_INFO.put("hogwarts_core:floating_candle",
                new TooltipInfo("Парящие свечи Хогвартса", "Левитируют под сводами благодаря древним чарам", 0xFFE394));
        BLOCK_INFO.put("hogwarts_core:hogwarts_chandelier",
                new TooltipInfo("Готическая люстра Хогвартса", "ПКМ — разжечь золотое сияние свечей", 0xFFDF85));
        BLOCK_INFO.put("hogwarts_core:gothic_candelabra",
                new TooltipInfo("Золотой готический канделябр", "Освещает парадные залы и галереи замка", 0xF5CF6B));
        BLOCK_INFO.put("hogwarts_core:courtyard_brazier",
                new TooltipInfo("Огненная жаровня Хогвартса", "Вечное пламя, встречающее гостей у ворот", 0xFF9F4A));
        BLOCK_INFO.put("hogwarts_core:hogwarts_wall_sconce",
                new TooltipInfo("Настенный факел-бра Хогвартса", "Кованый светильник из тёмного железа и золота", 0xFFD27D));
        BLOCK_INFO.put("hogwarts_core:fat_lady_frame",
                new TooltipInfo("Портрет Полной Дамы", "Вход в Гриффиндор · ПКМ или «Капут Драконис»", 0xFF96AE));
        BLOCK_INFO.put("hogwarts_core:trick_step",
                new TooltipInfo("Исчезающая ступенька-ловушка", "Осторожно! В Хогвартсе её нужно перепрыгивать", 0xFFAE5E));
        BLOCK_INFO.put("hogwarts_core:brass_stair_switch",
                new TooltipInfo("Латунный переключатель лестницы", "ПКМ — вызвать или повернуть эту лестницу", 0xEBC462));
        BLOCK_INFO.put("hogwarts_core:stair_safety_gate",
                new TooltipInfo("Магический барьер площадки", "Откроется автоматически, когда пристыкуется лестница", 0xF0A850));
        BLOCK_INFO.put("hogwarts_core:hagrid_lantern",
                new TooltipInfo("Фонарь Хагрида у Лодочного причала", "ПКМ — услышать приветствие Хагрида первокурсникам", 0xFFCE66));

        // 4 House Point Hourglasses
        BLOCK_INFO.put("hogwarts_core:gryffindor_hourglass",
                new TooltipInfo("Песочные часы Гриффиндора", "ПКМ — узнать очки факультета", 0xFF6464));
        BLOCK_INFO.put("hogwarts_core:slytherin_hourglass",
                new TooltipInfo("Песочные часы Слизерина", "ПКМ — узнать очки факультета", 0x5AD682));
        BLOCK_INFO.put("hogwarts_core:ravenclaw_hourglass",
                new TooltipInfo("Песочные часы Когтеврана", "ПКМ — узнать очки факультета", 0x6EA4FF));
        BLOCK_INFO.put("hogwarts_core:hufflepuff_hourglass",
                new TooltipInfo("Песочные часы Пуффендуя", "ПКМ — узнать очки факультета", 0xFFE066));

        // 4 House Crest Banners
        BLOCK_INFO.put("hogwarts_core:house_banner_gryffindor",
                new TooltipInfo("Знамя факультета Гриффиндор", "Отвага, храбрость и благородство", 0xFF6464));
        BLOCK_INFO.put("hogwarts_core:gryffindor_notice_board",
                new TooltipInfo("Доска объявлений Гриффиндора", "ПКМ — прочитать свежие объявления факультета", 0xFF7D6B));
        BLOCK_INFO.put("hogwarts_core:house_banner_slytherin",
                new TooltipInfo("Знамя факультета Слизерин", "Амбиции, хитрость и стремление к величию", 0x5AD682));
        BLOCK_INFO.put("hogwarts_core:house_banner_ravenclaw",
                new TooltipInfo("Знамя факультета Когтевран", "Мудрость, остроумие и тяга к знаниям", 0x6EA4FF));
        BLOCK_INFO.put("hogwarts_core:house_banner_hufflepuff",
                new TooltipInfo("Знамя факультета Пуффендуй", "Верность, честность и упорный труд", 0xFFE066));

        // ALL 31 Curated Museum Portraits — 100% matched ID = filename = artwork = Russian title!
        PAINTING_NAMES.put("hogwarts_core:founder_gryffindor", "Годрик Гриффиндор");
        PAINTING_NAMES.put("hogwarts_core:founder_slytherin", "Салазар Слизерин");
        PAINTING_NAMES.put("hogwarts_core:founder_ravenclaw", "Ровена Когтевран");
        PAINTING_NAMES.put("hogwarts_core:founder_hufflepuff", "Хельга Пуффендуй");
        PAINTING_NAMES.put("hogwarts_core:headmaster_albus", "Профессор Альбус Дамблдор");
        PAINTING_NAMES.put("hogwarts_core:fawkes_phoenix", "Феникс Фоукс в пламени");
        PAINTING_NAMES.put("hogwarts_core:glowing_potions", "Полка светящихся зелий");
        PAINTING_NAMES.put("hogwarts_core:candlelit_arch", "Готическая арка со свечами");
        PAINTING_NAMES.put("hogwarts_core:sir_cadogan", "Сэр Кэдоган на толстом сером пони");
        PAINTING_NAMES.put("hogwarts_core:grimoire_spells", "Древний гримуар заклинаний");
        PAINTING_NAMES.put("hogwarts_core:candle_gallery", "Сводчатая галерея в свечах");
        PAINTING_NAMES.put("hogwarts_core:wizard_scholar_3", "Портрет старого директора");
        PAINTING_NAMES.put("hogwarts_core:hogwarts_crest", "Герб школы чародейства Хогвартс");
        PAINTING_NAMES.put("hogwarts_core:golden_phoenix", "Восстающий золотой феникс");
        PAINTING_NAMES.put("hogwarts_core:alchemy_vials", "Алхимические склянки подземелий");
        PAINTING_NAMES.put("hogwarts_core:witch_portrait_1", "Портрет учёной волшебницы Когтеврана");
        PAINTING_NAMES.put("hogwarts_core:black_lake_boats", "Лодки первокурсников на Чёрном озере");
        PAINTING_NAMES.put("hogwarts_core:magical_orrery", "Магическая астролябия и планеты");
        PAINTING_NAMES.put("hogwarts_core:phoenix_flame", "Огненное перо феникса");
        PAINTING_NAMES.put("hogwarts_core:witch_portrait_5", "Портрет наставницы Пуффендуя");
        PAINTING_NAMES.put("hogwarts_core:runes_tome", "Раскрытая книга древних рун");
        PAINTING_NAMES.put("hogwarts_core:heraldic_shield", "Геральдический щит Хогвартса");
        PAINTING_NAMES.put("hogwarts_core:golden_snitch", "Крылатый Золотой снитч");
        PAINTING_NAMES.put("hogwarts_core:medieval_noble_3", "Рыцарь-выпускник Гриффиндора");
        PAINTING_NAMES.put("hogwarts_core:medieval_noble_4", "Магистр-выпускник Слизерина");
        PAINTING_NAMES.put("hogwarts_core:hogwarts_castle_dusk", "Замок Хогвартс на закате");
        PAINTING_NAMES.put("hogwarts_core:forbidden_forest_moon", "Запретный лес и Патронус-олень");
        PAINTING_NAMES.put("hogwarts_core:quidditch_skies", "Квиддич и Золотой снитч");
        PAINTING_NAMES.put("hogwarts_core:astronomical_chart", "Астрономическая карта звёзд");
        PAINTING_NAMES.put("hogwarts_core:ancient_library", "Древний фолиант библиотеки");
        PAINTING_NAMES.put("hogwarts_core:moonlit_black_lake", "Лунная ночь над Чёрным озером");
    }

    private static TooltipInfo lastInfo = null;
    private static float fadeAlpha = 0.0f;
    private static long lastFrameNs = 0L;

    @SubscribeEvent
    public static void onRenderOverlay(RenderGuiOverlayEvent.Post event) {
        if (event.getOverlay() != VanillaGuiOverlay.CROSSHAIR.type()) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen != null || mc.options.hideGui || mc.player == null || mc.level == null) {
            fadeAlpha = 0.0f;
            return;
        }

        long now = System.nanoTime();
        float dt = lastFrameNs == 0L ? 0.016f : Math.min(0.1f, (now - lastFrameNs) / 1_000_000_000.0f);
        lastFrameNs = now;

        TooltipInfo current = findLookedAtInfo(mc, event.getPartialTick());
        if (current != null) {
            lastInfo = current;
            fadeAlpha = Math.min(1.0f, fadeAlpha + dt * 7.5f);
        } else {
            fadeAlpha = Math.max(0.0f, fadeAlpha - dt * 5.5f);
            if (fadeAlpha <= 0.01f) {
                lastInfo = null;
                return;
            }
        }

        if (lastInfo == null || fadeAlpha <= 0.02f) {
            return;
        }

        renderHogwartsPlaque(event.getGuiGraphics(), mc.font, lastInfo, fadeAlpha);
    }

    private static TooltipInfo findLookedAtInfo(Minecraft mc, float partialTick) {
        Entity cam = mc.getCameraEntity();
        if (cam == null || mc.level == null) {
            return null;
        }

        double maxBlockDist = 18.0;
        double maxEntityDist = 11.0;

        HitResult blockHit = cam.pick(maxBlockDist, partialTick, false);
        Vec3 eye = cam.getEyePosition(partialTick);
        Vec3 look = cam.getViewVector(1.0f);

        double blockDistSq = blockHit.getType() != HitResult.Type.MISS
                ? blockHit.getLocation().distanceToSqr(eye)
                : maxBlockDist * maxBlockDist;

        // Check entity raycast (paintings & armored knights) up to min(maxEntityDist, blockDist)
        double eReach = Math.min(maxEntityDist, Math.sqrt(blockDistSq));
        Vec3 end = eye.add(look.scale(eReach));
        AABB searchBox = cam.getBoundingBox().expandTowards(look.scale(eReach)).inflate(1.0);
        EntityHitResult entHit = ProjectileUtil.getEntityHitResult(
                cam, eye, end, searchBox,
                e -> !e.isSpectator() && (e instanceof Painting || e instanceof ArmorStand || e instanceof Boat),
                eReach * eReach);

        if (entHit != null) {
            Entity target = entHit.getEntity();
            if (target instanceof Painting painting) {
                ResourceLocation varKey = ForgeRegistries.PAINTING_VARIANTS.getKey(painting.getVariant().value());
                if (varKey != null && "hogwarts_core".equals(varKey.getNamespace())) {
                    String title = PAINTING_NAMES.getOrDefault(varKey.toString(), "Живой портрет Хогвартса");
                    return new TooltipInfo(title, "Магический оживший портрет", 0xF5CF6B);
                }
            } else if (target instanceof ArmorStand) {
                return new TooltipInfo("Рыцарские доспехи Хогвартса", "Заколдованный страж коридоров замка", 0xD8DCE8);
            } else if (target instanceof Boat) {
                return new TooltipInfo("Лодка первокурсников Хогвартса", "ПКМ — сесть в лодку и поплыть по Чёрному озеру", 0xD8B480);
            }
        }

        if (blockHit instanceof BlockHitResult bhr && blockHit.getType() == HitResult.Type.BLOCK) {
            BlockPos pos = bhr.getBlockPos();
            BlockState state = mc.level.getBlockState(pos);
            ResourceLocation key = ForgeRegistries.BLOCKS.getKey(state.getBlock());
            if (key != null) {
                return BLOCK_INFO.get(key.toString());
            }
        }
        return null;
    }

    private static void renderHogwartsPlaque(GuiGraphics gg, Font font, TooltipInfo info, float alpha) {
        int sw = gg.guiWidth();
        String title = "◆  " + info.title() + "  ◆";
        String sub = info.subtitle();

        int titleW = font.width(title);
        int subW = (sub != null && !sub.isEmpty()) ? font.width(sub) : 0;
        int padX = 14;
        int padY = 6;
        int boxW = Math.max(titleW, subW) + padX * 2;
        int boxH = (subW > 0 ? 22 : 11) + padY * 2;

        int x0 = (sw - boxW) / 2;
        int y0 = 12;
        int x1 = x0 + boxW;
        int y1 = y0 + boxH;

        int bgAlpha = Math.max(4, Math.min(255, (int) (alpha * 198)));
        int borderAlpha = Math.max(4, Math.min(255, (int) (alpha * 225)));
        int innerAlpha = Math.max(4, Math.min(255, (int) (alpha * 110)));
        int textAlpha = Math.max(8, Math.min(255, (int) (alpha * 255)));

        int bgCol = (bgAlpha << 24) | 0x120E1D;
        int goldBorder = (borderAlpha << 24) | 0xCCA349;
        int innerRule = (innerAlpha << 24) | 0x7A5E26;

        // Soft outer shadow + translucent velvet backdrop
        gg.fill(x0 + 2, y0 + 2, x1 + 2, y1 + 2, ((bgAlpha / 2) << 24));
        gg.fill(x0, y0, x1, y1, bgCol);

        // Burnished antique-gold outer frame (1px)
        gg.fill(x0, y0, x1, y0 + 1, goldBorder);
        gg.fill(x0, y1 - 1, x1, y1, goldBorder);
        gg.fill(x0, y0, x0 + 1, y1, goldBorder);
        gg.fill(x1 - 1, y0, x1, y1, goldBorder);

        // Delicate recessed inner frame hairline
        gg.fill(x0 + 2, y0 + 2, x1 - 2, y0 + 3, innerRule);
        gg.fill(x0 + 2, y1 - 3, x1 - 2, y1 - 2, innerRule);

        // Crisp centered Russian title & subtle lore subtitle
        int titleCol = (textAlpha << 24) | (info.titleColor() & 0xFFFFFF);
        int subCol = (textAlpha << 24) | 0xD6CEBD;

        int tx = (sw - titleW) / 2;
        gg.drawString(font, title, tx, y0 + padY, titleCol, true);
        if (subW > 0) {
            int sx = (sw - subW) / 2;
            gg.drawString(font, sub, sx, y0 + padY + 12, subCol, true);
        }
    }
}
