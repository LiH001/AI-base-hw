async function mineThreeStone(bot) {
  const mcData = require("minecraft-data")(bot.version);

  // Ensure we have a pickaxe
  const pickaxeNames = ["wooden_pickaxe", "stone_pickaxe", "iron_pickaxe", "diamond_pickaxe", "netherite_pickaxe", "golden_pickaxe"];
  let hasPickaxe = false;
  for (const name of pickaxeNames) {
    if (bot.inventory.count(mcData.itemsByName[name].id, null) > 0) {
      hasPickaxe = true;
      break;
    }
  }
  if (!hasPickaxe) {
    bot.chat("No pickaxe found, crafting a wooden pickaxe...");
    // Need planks and sticks
    const plankItem = mcData.itemsByName["oak_planks"];
    const stickItem = mcData.itemsByName["stick"];
    let plankCount = bot.inventory.count(plankItem.id, null);
    if (plankCount < 3) {
      const logItem = mcData.itemsByName["oak_log"];
      let logCount = bot.inventory.count(logItem.id, null);
      if (logCount < 1) {
        await mineBlock(bot, "oak_log", 1);
        logCount = bot.inventory.count(logItem.id, null);
      }
      if (logCount >= 1) {
        const recipe = bot.recipesFor(plankItem.id, null, 1, null)[0];
        if (recipe) await bot.craft(recipe, 1, null);
      }
    }
    let stickCount = bot.inventory.count(stickItem.id, null);
    if (stickCount < 2) {
      const recipe = bot.recipesFor(stickItem.id, null, 1, null)[0];
      if (recipe) await bot.craft(recipe, 1, null);
    }
    // Place crafting table
    if (bot.inventory.count(mcData.itemsByName["crafting_table"].id, null) < 1) {
      bot.chat("No crafting table, cannot craft pickaxe.");
      return;
    }
    await placeItem(bot, "crafting_table", bot.entity.position.offset(1, 0, 0));
    await craftItem(bot, "wooden_pickaxe", 1);
  }

  // Find stone nearby
  let stoneBlock = bot.findBlock({
    matching: mcData.blocksByName["stone"].id,
    maxDistance: 32,
  });

  if (!stoneBlock) {
    bot.chat("No stone nearby, exploring downward...");
    const result = await exploreUntil(bot, new Vec3(0, -1, 0), 60, () => {
      const block = bot.findBlock({
        matching: mcData.blocksByName["stone"].id,
        maxDistance: 32,
      });
      return block ? block : null;
    });
    if (!result) {
      bot.chat("Could not find stone after exploring.");
      return;
    }
  }

  bot.chat("Mining 3 stone...");
  await mineBlock(bot, "stone", 3);

  const cobbleCount = bot.inventory.count(mcData.itemsByName["cobblestone"].id, null);
  bot.chat(`Done. Cobblestone count: ${cobbleCount}`);
}