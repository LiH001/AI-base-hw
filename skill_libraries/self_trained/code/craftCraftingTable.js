async function craftCraftingTable(bot) {
  const planksCount = bot.inventory.count(mcData.itemsByName.oak_planks.id);
  if (planksCount < 4) {
    await craftOakPlanks(bot);
  }
  await craftItem(bot, "crafting_table", 1);
  bot.chat("Successfully crafted 1 crafting table.");
}