import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

async function render() {
  const workerUrl = new URL("../dist/server/index.js", import.meta.url);
  workerUrl.searchParams.set("test", `${process.pid}-${Date.now()}`);
  const { default: worker } = await import(workerUrl.href);

  return worker.fetch(
    new Request("http://localhost/", {
      headers: { accept: "text/html" },
    }),
    {
      ASSETS: {
        fetch: async () => new Response("Not found", { status: 404 }),
      },
    },
    {
      waitUntil() {},
      passThroughOnException() {},
    },
  );
}

test("server-renders the Lithic grinder lab", async () => {
  const response = await render();
  assert.equal(response.status, 200);
  assert.match(response.headers.get("content-type") ?? "", /^text\/html\b/i);

  const html = await response.text();
  assert.match(html, /<title>Lithic.*Gemstone Grinder Lab<\/title>/i);
  assert.match(html, /V5 geometry live/i);
  assert.match(html, /Faceted Dome/i);
  assert.match(html, /Meteorite/i);
  assert.match(html, /Monolith/i);
  assert.match(html, /Gemstone interior/i);
  assert.match(html, /Embedded 14-gem core/i);
  assert.doesNotMatch(html, /Your site is taking shape|Codex is working|react-loading-skeleton/i);
});

test("keeps the validated models and production metadata wired", async () => {
  const [page, layout, packageJson, manifest, hosting] = await Promise.all([
    readFile(new URL("../app/page.tsx", import.meta.url), "utf8"),
    readFile(new URL("../app/layout.tsx", import.meta.url), "utf8"),
    readFile(new URL("../package.json", import.meta.url), "utf8"),
    readFile(new URL("../public/models/manifest.json", import.meta.url), "utf8"),
    readFile(new URL("../.openai/hosting.json", import.meta.url), "utf8"),
  ]);

  assert.match(page, /import GrinderLab from "\.\/GrinderLab"/);
  assert.match(page, /<GrinderLab \/>/);
  assert.match(layout, /grinder-lab\.css/);
  assert.match(packageJson, /"three":/);
  assert.doesNotMatch(packageJson, /react-loading-skeleton/);

  const modelManifest = JSON.parse(manifest);
  assert.equal(modelManifest.exports.length, 5);
  assert.deepEqual(
    modelManifest.exports.map((entry) => entry.file).sort(),
    ["c-geode.glb", "d-meteorite.glb", "e-monolith.glb", "mechanism-lid.glb", "mechanism-lower.glb"].sort(),
  );

  const hostingConfig = JSON.parse(hosting);
  assert.match(hostingConfig.project_id, /^appgprj_/);
});
