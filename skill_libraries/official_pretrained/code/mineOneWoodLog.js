async function mineOneWoodLog(bot) {
  const logNames = ["oak_log", "birch_log", "spruce_log", "jungle_log", "acacia_log", "dark_oak_log", "mangrove_log"];
  const mcData = require("minecraft-data")(bot.version);

  // Check if any log is nearby
  let foundLog = null;
  for (const name of logNames) {
    const block = bot.findBlock({
      matching: mcData.blocksByName[name].id,
      maxDistance: 32,
    });
    if (block) {
      foundLog = name;
      break;
    }
  }

  // If no log found nearby, explore to find one
  if (!foundLog) {
    bot.chat("No log nearby, exploring...");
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
      for (const name of logNames) {
        const block = bot.findBlock({
          matching: mcData.blocksByName[name].id,
          maxDistance: 32,
        });
        if (block) return name;
      }
      return null;
    });
    if (result) {
      foundLog = result;
    }
  }

  if (!foundLog) {
    bot.chat("Could not find any log to mine.");
    return;
  }

  bot.chat(`Mining 1 ${foundLog}...`);
  await mineBlock(bot, foundLog, 1);
  bot.chat("Done mining 1 wood log.");
}