import re
from javascript import require

code = """
async function mineOneWoodLog(bot) {
  const logNames = ["oak_log", "birch_log", "spruce_log", "jungle_log", "acacia_log", "dark_oak_log", "mangrove_log"];
  const isLog = (block) => block && logNames.includes(block.name);

  // Check for a nearby log first
  let logBlock = bot.findBlock({
    matching: (block) => isLog(block),
    maxDistance: 32,
  });

  if (!logBlock) {
    bot.chat("No log nearby, exploring...");
    const dirs = [
      new Vec3(1, 0, 0),
      new Vec3(-1, 0, 0),
      new Vec3(0, 0, 1),
      new Vec3(0, 0, -1),
      new Vec3(1, 0, 1),
      new Vec3(-1, 0, -1),
      new Vec3(1, 0, -1),
      new Vec3(-1, 0, 1),
    ];
    const direction = dirs[Math.floor(Math.random() * dirs.length)];
    logBlock = await exploreUntil(bot, direction, 60, () => {
      return bot.findBlock({
        matching: (block) => isLog(block),
        maxDistance: 32,
      });
    });
  }

  if (!logBlock) {
    bot.chat("Could not find any log.");
    return;
  }

  bot.chat(`Found ${logBlock.name}, mining it.`);
  await mineBlock(bot, logBlock.name, 1);
  bot.chat("Mined 1 wood log.");
}
"""

try:
    babel = require("@babel/core")
    babel_generator = require("@babel/generator").default

    parse_fn = getattr(babel, "parseSync", None) or babel.parse
    parsed = parse_fn(code)
    functions = []
    assert len(list(parsed.program.body)) > 0, "No functions found"
    for i, node in enumerate(parsed.program.body):
        print(f"Node {i} type: {node.type}")
        if node.type != "FunctionDeclaration":
            continue
        node_type = (
            "AsyncFunctionDeclaration"
            if node["async"]
            else "FunctionDeclaration"
        )
        functions.append(
            {
                "name": node.id.name,
                "type": node_type,
                "body": babel_generator(node).code,
                "params": list(node["params"]),
            }
        )
    print("Found functions:", len(functions))
    for f in functions:
        print(f["name"], f["type"], [p.name for p in f["params"]])
except Exception as e:
    import traceback
    traceback.print_exc()
