async function craftOakPlanks(bot) {
  const mcData = require("minecraft-data")(bot.version);
  const item = mcData.itemsByName["oak_planks"];

  // Check if we already have enough oak planks
  const existing = bot.inventory.count(item.id, null);
  if (existing >= 4) {
    bot.chat("Already have 4 oak planks.");
    return;
  }

  // Ensure we have at least one oak_log
  const logItem = mcData.itemsByName["oak_log"];
  let logCount = bot.inventory.count(logItem.id, null);
  if (logCount < 1) {
    bot.chat("No oak_log, mining one...");
    await mineBlock(bot, "oak_log", 1);
    logCount = bot.inventory.count(logItem.id, null);
    if (logCount < 1) {
      bot.chat("Failed to obtain oak_log.");
      return;
    }
  }

  // Craft oak_planks using the 2x2 inventory crafting grid (no table needed)
  bot.chat("Crafting oak planks...");
  const recipe = bot.recipesFor(item.id, null, 1, null)[0];
  if (!recipe) {
    bot.chat("No recipe found for oak_planks.");
    return;
  }
  await bot.craft(recipe, 1, null);
  bot.chat(`Crafted oak planks. Now have ${bot.inventory.count(item.id, null)} oak planks.`);
}