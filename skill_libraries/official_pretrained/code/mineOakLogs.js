async function mineOakLogs(bot) {
  const mcData = require("minecraft-data")(bot.version);
  const logItem = mcData.itemsByName["oak_log"];

  let have = bot.inventory.count(logItem.id, null);
  if (have >= 3) {
    bot.chat(`Already have ${have} oak logs.`);
    return;
  }

  let needed = 3 - have;
  bot.chat(`Need ${needed} more oak logs.`);

  // Try to find oak logs nearby
  let found = bot.findBlock({
    matching: mcData.blocksByName["oak_log"].id,
    maxDistance: 32,
  });

  if (!found) {
    bot.chat("No oak log nearby, exploring...");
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
        matching: mcData.blocksByName["oak_log"].id,
        maxDistance: 32,
      });
      return block ? block : null;
    });
    if (!result) {
      bot.chat("Could not find any oak log after exploring.");
      return;
    }
  }

  bot.chat(`Mining ${needed} oak logs...`);
  await mineBlock(bot, "oak_log", needed);

  have = bot.inventory.count(logItem.id, null);
  bot.chat(`Now have ${have} oak logs.`);
}