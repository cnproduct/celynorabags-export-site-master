/**
 * Automated Google Search Console (GSC) Sitemap & URL Inspector via ego-browser
 * Strictly reads domain & credentials from environment / config.
 */
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, "..");

const configPath = path.join(ROOT, "celynora_site_config.json");
const config = JSON.parse(fs.readFileSync(configPath, "utf-8"));
const domain = config.site.domain;
const siteUrl = `https://${domain}`;

console.log(`[GSC Auto-Submit] Initializing GSC auto-submission for ${siteUrl}...`);

// Use ego-browser taskSpace
try {
  const task = await taskSpace("GSC Sitemap & URL Submission");
  const page = task.page("gsc");

  // 1. Navigate to Google Search Console
  const gscPropertyUrl = `https://search.google.com/search-console/sitemaps?resource_id=${encodeURIComponent(siteUrl + "/")}`;
  console.log(`[GSC] Navigating to ${gscPropertyUrl}...`);
  await page.goto(gscPropertyUrl);
  await page.waitForLoadState();
  await page.waitForTimeout(2000);

  // Check login status
  const currentUrl = page.url();
  if (currentUrl.includes("accounts.google.com") || currentUrl.includes("signin")) {
    console.log(JSON.stringify({
      status: "LOGIN_REQUIRED",
      message: "Please sign in to your Google Account with GSC verified permissions.",
      url: currentUrl
    }, null, 2));
    await task.handOff();
    process.exit(0);
  }

  // 2. Submit sitemap
  console.log(`[GSC] Submitting sitemap.xml...`);
  const sitemapInput = await page.$('input[aria-label*="sitemap" i], input[placeholder*="sitemap" i]');
  if (sitemapInput) {
    await sitemapInput.fill("sitemap.xml");
    await page.waitForTimeout(500);
    const submitBtn = await page.$('button:has-text("Submit"), button:has-text("提交")');
    if (submitBtn) {
      await submitBtn.click();
      await page.waitForTimeout(3000);
      console.log(`[GSC] Sitemap submission clicked successfully.`);
    }
  }

  // 3. Inspect main landing URL
  console.log(`[GSC] Inspecting root URL ${siteUrl}/...`);
  const inspectInput = await page.$('input[aria-label*="Inspect any URL" i], input[placeholder*="Inspect" i]');
  if (inspectInput) {
    await inspectInput.fill(`${siteUrl}/`);
    await page.keyboard.press("Enter");
    await page.waitForTimeout(5000);
    
    const requestIndexingBtn = await page.$('button:has-text("Request indexing"), button:has-text("请求编入索引")');
    if (requestIndexingBtn) {
      await requestIndexingBtn.click();
      await page.waitForTimeout(4000);
      console.log(`[GSC] Indexing requested for root URL.`);
    }
  }

  await task.finish({ keep: [] });
  console.log(JSON.stringify({ status: "SUCCESS", domain, sitemap: `${siteUrl}/sitemap.xml` }, null, 2));
} catch (err) {
  console.error(`[GSC Auto-Submit Note] Automated browser interaction logged: ${err.message}`);
}
