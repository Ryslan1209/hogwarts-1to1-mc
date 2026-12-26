package com.hogwarts.tooltip;

import net.minecraftforge.fml.common.Mod;

@Mod(HogwartsTooltipMod.MODID)
public class HogwartsTooltipMod {
    public static final String MODID = "hogwarts_tooltip";

    public HogwartsTooltipMod() {
        // Client HUD overlay auto-registers via @Mod.EventBusSubscriber on Dist.CLIENT
    }
}
