import fs from "node:fs";
import path from "node:path";
import { render } from "./vendor/pele/dist/pele.js";

const [input, destination = input?.replace(/\.mmd$/i, ".svg"), ...rest] = process.argv.slice(2);
const theme = fs.readFileSync(new URL("./chart.css", import.meta.url), "utf8");

try {
  if (!input || !destination || rest.length || path.resolve(input) === path.resolve(destination))
    throw new Error("Usage: node render.mjs CHART.mmd [OUTPUT.svg]");
  const { svg } = render(fs.readFileSync(input, "utf8"), {
    limit: 1_000_000,
    outputLimit: 8_000_000,
    maxEdges: 10_000,
  });
  const rendered = svg.replace(/^(<svg\b[^>]*>)/, (_, tag) => `${tag}<style>\n${theme}</style>`);
  if (rendered === svg) throw new Error("Renderer did not return an SVG root");
  fs.writeFileSync(destination, rendered, { flag: "wx" });
  console.log(destination);
} catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
}
