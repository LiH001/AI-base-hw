async function craftWoodenPickaxe(bot) {
  const table = bot.inventory.findInventoryItem(mcData.itemsByName.crafting_table.id);
  if (!table) {
    await craftCraftingTable(bot);
  }
  const pos = bot.entity.position.offset(1, 0, 0);
  await placeItem(bot, "crafting_table", pos);
  await craftItem(bot, "wooden_pickaxe", 1);
  bot.chat("Successfully crafted 1 wooden pickaxe.");
}