import fs from "fs";
import path from "path";
import https from "https";
import OpenAI from "openai";

const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
});

const OUTPUT_DIR = "./frontend/mascots";

if (!fs.existsSync(OUTPUT_DIR)) {
  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
}

const themes = [
  { key: "fantasy",           label: "Fantasy",            file: "mascot-fantasy.png" },
  { key: "dark-fantasy",      label: "Dark Fantasy",       file: "mascot-dark-fantasy.png" },
  { key: "mythic-ancient",    label: "Mythic Ancient",     file: "mascot-mythic-ancient.png" },
  
  { key: "horror-gothic",     label: "Gothic Horror",      file: "mascot-horror-gothic.png" },
  { key: "horror-cosmic",     label: "Cosmic Horror",      file: "mascot-horror-cosmic.png" },
  
  { key: "urban-fantasy",     label: "Urban Fantasy",      file: "mascot-urban-fantasy.png" },
  { key: "modern-urban",      label: "Modern Urban",       file: "mascot-modern-urban.png" },
  
  { key: "cyberpunk",         label: "Cyberpunk",          file: "mascot-cyberpunk.png" },
  { key: "scifi-space-opera", label: "Space Opera",        file: "mascot-scifi-space-opera.png" },
  { key: "scifi-frontier",    label: "Sci-Fi Frontier",    file: "mascot-scifi-frontier.png" },
  { key: "scifi-robots-ai",   label: "Robots and AI",      file: "mascot-scifi-robots-ai.png" },
  
  { key: "post-apoc",         label: "Post-Apocalyptic",   file: "mascot-post-apoc.png" },
  { key: "weird-surreal",     label: "Weird Surreal",      file: "mascot-weird-surreal.png" },
  { key: "any",               label: "Generic Any",        file: "mascot-any.png" },
];

const CHARACTER_DESCRIPTION = `
FIXED CHARACTER (must be identical in every image):
- Male human, age 70-75, wise sage appearance
- Face: weathered tan skin, deep-set piercing blue eyes, prominent nose, kind smile lines
- Hair: long silver-white hair reaching shoulders, slightly wavy
- Beard: full flowing silver-white beard reaching mid-chest, well-groomed
- Build: thin but dignified frame, slightly hunched scholarly posture
- Clothing base: dark hooded robe/cloak with subtle arcane symbols
- Pose: seated behind a DM screen, hands resting flat on table (5 fingers each, anatomically correct)
- Expression: knowing half-smile, welcoming but mysterious
- The DM screen in front of him, a glowing amber/gold d20 die visible nearby
`.trim();

function buildPrompt(themeLabel) {
  return `
${CHARACTER_DESCRIPTION}

THEME/SETTING: ${themeLabel}
Adapt ONLY the following to match ${themeLabel}:
- Background environment and atmosphere
- Lighting color and mood
- The DM screen's material/style (but keep same pose)
- Minor costume details (but keep base dark robe)

DO NOT change: face, hair, beard, eye color, body type, age, or hand position.
Professional digital illustration, 3/4 portrait view, no text or words, 1024x1024.
`.trim();
}

function downloadImage(url, filepath) {
  return new Promise((resolve, reject) => {
    const file = fs.createWriteStream(filepath);
    https.get(url, (response) => {
      if (response.statusCode === 301 || response.statusCode === 302) {
        downloadImage(response.headers.location, filepath).then(resolve).catch(reject);
        return;
      }
      response.pipe(file);
      file.on('finish', () => {
        file.close();
        resolve();
      });
    }).on('error', (err) => {
      fs.unlink(filepath, () => {});
      reject(err);
    });
  });
}

async function generateOne(theme) {
  const prompt = buildPrompt(theme.label);
  const outPath = path.join(OUTPUT_DIR, theme.file);

  console.log(`Generating ${theme.label} → ${outPath}`);

  const result = await openai.images.generate({
    model: "gpt-image-1",
    prompt,
    size: "1024x1024",
    n: 1,
  });

  const imageData = result.data?.[0];
  
  if (imageData?.b64_json) {
    const buffer = Buffer.from(imageData.b64_json, "base64");
    fs.writeFileSync(outPath, buffer);
    console.log(`Saved ${theme.label} mascot (base64) to ${outPath}`);
  } else if (imageData?.url) {
    await downloadImage(imageData.url, outPath);
    console.log(`Saved ${theme.label} mascot (downloaded) to ${outPath}`);
  } else {
    console.error("No image data for theme:", theme.label, result);
    return;
  }
}

async function main() {
  if (!process.env.OPENAI_API_KEY) {
    console.error("Set OPENAI_API_KEY in your environment first.");
    process.exit(1);
  }

  console.log("Generating all 14 mascots with consistent character...");
  console.log("Character: 70-75yo male sage, silver-white hair & beard, blue eyes, dark robe");
  console.log("");

  for (const theme of themes) {
    try {
      await generateOne(theme);
      // Minimal delay to avoid rate limits
      await new Promise((res) => setTimeout(res, 500));
    } catch (err) {
      console.error(`Error generating ${theme.label}:`, err?.message || err);
    }
  }

  console.log("");
  console.log("Done generating all mascots.");
}

main().catch((err) => {
  console.error("Fatal error:", err);
});
