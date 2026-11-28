async function craftOakPlanks(bot) {
  const logCount = bot.inventory.count(mcData.itemsByName.oak_log.id);
  if (logCount < 1) {
    bot.chat("Need at least 1 oak log to craft planks.");
    return;
  }
  await craftItem(bot, "oak_planks", 1);
  bot.chat("Successfully crafted 4 oak planks.");
}