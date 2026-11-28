async function mineThreeCopperOre(bot) {
  const mcData = require("minecraft-data")(bot.version);

  // Check for a pickaxe that can mine copper (stone or better)
  const goodPickaxes = ["stone_pickaxe", "iron_pickaxe", "diamond_pickaxe", "netherite_pickaxe", "golden_pickaxe"];
  let hasGoodPickaxe = false;
  for (const name of goodPickaxes) {
    if (bot.inventory.count(mcData.itemsByName[name].id, null) > 0) {
      hasGoodPickaxe = true;
      break;
    }
  }

  if (!hasGoodPickaxe) {
    bot.chat("No stone pickaxe, crafting one...");
    // Ensure we have 3 cobblestone
    let cobbleCount = bot.inventory.count(mcData.itemsByName["cobblestone"].id, null);
    if (cobbleCount < 3) {
      bot.chat("Mining cobblestone...");
      await mineBlock(bot, "stone", 3 - cobbleCount);
      cobbleCount = bot.inventory.count(mcData.itemsByName["cobblestone"].id, null);
    }
    // Ensure we have 2 sticks
    let stickCount = bot.inventory.count(mcData.itemsByName["stick"].id, null);
    if (stickCount < 2) {
      // Need planks to craft sticks
      let plankCount = bot.inventory.count(mcData.itemsByName["oak_planks"].id, null);
      if (plankCount < 1) {
        let logCount = bot.inventory.count(mcData.itemsByName["oak_log"].id, null);
        if (logCount < 1) {
          await mineBlock(bot, "oak_log", 1);
        }
        const plankRecipe = bot.recipesFor(mcData.itemsByName["oak_planks"].id, null, 1, null)[0];
        if (plankRecipe) await bot.craft(plankRecipe, 1, null);
      }
      const stickRecipe = bot.recipesFor(mcData.itemsByName["stick"].id, null, 1, null)[0];
      if (stickRecipe) await bot.craft(stickRecipe, 1, null);
    }
    // Place crafting table and craft stone pickaxe
    if (bot.inventory.count(mcData.itemsByName["crafting_table"].id, null) < 1) {
      bot.chat("No crafting table available.");
      return;
    }
    await placeItem(bot, "crafting_table", bot.entity.position.offset(1, 0, 0));
    await craftItem(bot, "stone_pickaxe", 1);
    bot.chat("Crafted stone pickaxe.");
  }

  // Find copper ore
  let copperBlock = bot.findBlock({
    matching: mcData.blocksByName["copper_ore"].id,
    maxDistance: 32,
  });

  if (!copperBlock) {
    bot.chat("No copper ore nearby, exploring...");
    const directions = [
      new Vec3(1, 0, 0),
      new Vec3(-1, 0, 0),
      new Vec3(0, 0, 1),
      new Vec3(0, 0, -1),
      new Vec3(1, 0, 1),
      new Vec3(-1, 0, -1),
    ];
    const dir = directions[Math.floor(Math.random() * directions.length)];
    const result = await exploreUntil(bot, dir, 60, () => {
      const block = bot.findBlock({
        matching: mcData.blocksByName["copper_ore"].id,
        maxDistance: 32,
      });
      return block ? block : null;
    });
    if (!result) {
      bot.chat("Could not find copper ore after exploring.");
      return;
    }
  }

  bot.chat("Mining 3 copper ore...");
  await mineBlock(bot, "copper_ore", 3);

  const rawCopper = bot.inventory.count(mcData.itemsByName["raw_copper"].id, null);
  bot.chat(`Done. Raw copper count: ${rawCopper}`);
}