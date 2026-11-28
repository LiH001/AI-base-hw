async function mineOneWoodLog(bot) {
  const logBlock = await exploreUntil(bot, new Vec3(1, 0, 1), 60, () => {
    return bot.findBlock({
      matching: block => block.name.endsWith("_log"),
      maxDistance: 32
    });
  });
  if (!logBlock) {
    bot.chat("No log found nearby.");
    return;
  }
  await mineBlock(bot, logBlock.name, 1);
  bot.chat("Successfully mined 1 wood log.");
}