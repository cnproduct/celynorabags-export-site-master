(async () => {
  const fs = await import("node:fs/promises");
  const path = await import("node:path");

  const RAW_DIR = "./raw_crawl";
  const OUT_FILE = path.join(RAW_DIR, "celynora_offers.json");
  await fs.mkdir(RAW_DIR, { recursive: true });

  const space = await taskSpace("celynora-1688-crawl");
  const page = space.page("p1");

  const SHOP_HOME_URL = "https://shop56798389r7900.1688.com/";

  async function checkPunish() {
    return await page.evaluate(() => {
      const body = document.body?.innerText || "";
      const url = location.href;
      const title = document.title || "";
      return {
        url,
        title,
        punish:
          url.includes("punish") ||
          url.includes("_____tmd_____") ||
          title.includes("验证") ||
          body.includes("请拖动滑块") ||
          body.includes("请按住滑块"),
      };
    });
  }

  async function scrollThoroughly() {
    await page.evaluate(async () => {
      const h = Math.max(document.body.scrollHeight, 3500);
      for (let y = 0; y <= h; y += 450) {
        window.scrollTo(0, y);
        await new Promise((r) => setTimeout(r, 180));
      }
      window.scrollTo(0, document.body.scrollHeight);
    });
    await page.waitForTimeout(1800);
  }

  async function extractCards(sourceTag, pageIdx) {
    return await page.evaluate(
      ({ srcTag, pIdx }) => {
        const skipRe =
          /^(已售|48小时|72小时|24小时|本店收藏|回头率|服务分|\d+人评价|款式上新|工艺上新|功能上新|混批|券后价|新人价|一件代发|1688严选|支持混批|有成交|接受定制|先采后付|包邮|成交|买家|收藏|立即|查看)/;
        const results = [];
        const seenPage = new Set();

        const imgs = Array.from(document.querySelectorAll("img")).filter((img) => {
          const src =
            img.src ||
            img.getAttribute("data-src") ||
            img.getAttribute("data-lazyload-src") ||
            "";
          return (
            src.includes("alicdn.com/img/ibank") &&
            img.naturalWidth >= 100 &&
            img.naturalHeight >= 100
          );
        });

        for (const img of imgs) {
          const rawSrc =
            img.src ||
            img.getAttribute("data-src") ||
            img.getAttribute("data-lazyload-src") ||
            "";
          if (img.naturalWidth > 700 && img.naturalHeight < 250) continue;

          let card = img.parentElement;
          let matchedCard = null;
          for (let up = 0; up < 7 && card; up++) {
            const txt = (card.innerText || "").trim();
            const cardImgs = card.querySelectorAll(
              'img[src*="alicdn.com/img/ibank"]'
            ).length;
            if (
              cardImgs <= 2 &&
              (txt.includes("¥") || txt.includes("￥")) &&
              txt.length >= 12 &&
              txt.length <= 500
            ) {
              matchedCard = card;
              break;
            }
            card = card.parentElement;
          }
          if (!matchedCard) continue;

          const txt = (matchedCard.innerText || "").trim();
          const lines = txt
            .split(/\r?\n/)
            .map((s) => s.trim())
            .filter(Boolean);
          let title = "";
          for (const line of lines) {
            if (line.length <= 6) continue;
            if (line.startsWith("¥") || line.startsWith("￥")) continue;
            if (/^\d+(\.\d+)?$/.test(line)) continue;
            if (skipRe.test(line)) continue;
            if (line.includes("评价") && line.length < 20) continue;
            title = line;
            break;
          }
          if (!title) continue;

          const key = title + "::" + rawSrc.split("?")[0];
          if (seenPage.has(key)) continue;
          seenPage.add(key);

          // Construct price string cleanly even when split across lines ("¥", "26", ".8")
          let priceLine = "";
          const yIdx = lines.findIndex((l) => l === "¥" || l === "￥");
          if (yIdx !== -1 && yIdx + 1 < lines.length) {
            priceLine = "¥" + lines[yIdx + 1];
            if (yIdx + 2 < lines.length && /^\.\d+$/.test(lines[yIdx + 2])) {
              priceLine += lines[yIdx + 2];
            }
          } else {
            priceLine =
              lines.find((l) => l.startsWith("¥") || l.startsWith("￥")) || "";
          }

          const salesLine = lines.find((l) => l.includes("已售")) || "";
          let offerUrl = "";
          const anchor =
            matchedCard.querySelector('a[href*="offer/"], a[href*="offerId="]') ||
            matchedCard.closest("a");
          if (anchor && anchor.href) {
            offerUrl = anchor.href;
          }

          const hdImg = rawSrc.replace(
            /\.(?:310x310|220x220|400x400|230x230|sum)(?=\.(?:jpg|jpeg|png|webp))/i,
            ""
          );

          results.push({
            title,
            price: priceLine,
            sales: salesLine,
            thumb_img: rawSrc,
            hd_img: hdImg,
            offer_url: offerUrl,
            source: srcTag,
            page: pIdx,
            lines,
          });
        }

        const btns = Array.from(document.querySelectorAll("button, a")).filter(
          (el) => {
            const t = (el.innerText || "").trim();
            return (
              (t.includes("下一页") || t === ">") &&
              t.length < 12 &&
              el.offsetWidth > 0 &&
              el.offsetHeight > 0
            );
          }
        );
        const nextBtn =
          btns.find((el) => (el.innerText || "").trim().includes("下一页")) ||
          null;
        const hasNext =
          !!nextBtn &&
          !nextBtn.disabled &&
          !nextBtn.className.includes("disabled") &&
          nextBtn.getAttribute("aria-disabled") !== "true";

        return { results, hasNext, totalIbankImgs: imgs.length };
      },
      { srcTag: sourceTag, pIdx: pageIdx }
    );
  }

  const allOffers = [];
  const globalSeen = new Set();

  function addOffers(items) {
    let added = 0;
    for (const item of items) {
      const k = item.title + "::" + item.thumb_img.split("?")[0];
      if (!globalSeen.has(k)) {
        globalSeen.add(k);
        allOffers.push(item);
        added++;
      }
    }
    return added;
  }

  // Phase A: Open shop homepage
  console.log("[HOME] Navigating to:", SHOP_HOME_URL);
  await page.goto(SHOP_HOME_URL, { waitUntil: "domcontentloaded", timeout: 25000 }).catch(() => {});
  await page.waitForTimeout(3500);

  let status = await checkPunish();
  if (status.punish) {
    console.log("[CAPTCHA_BLOCKED] Homepage hit punish:", status.url);
    await fs.writeFile(
      OUT_FILE,
      JSON.stringify({ shop: "celynora", url: SHOP_HOME_URL, blocked: true, stage: "home", total: 0, offers: [] }, null, 2),
      "utf-8"
    );
    await task.handOff();
    return;
  }

  await scrollThoroughly();
  const homeExtracted = await extractCards("home", 1);
  const homeAdded = addOffers(homeExtracted.results);
  console.log(`[HOME] extracted=${homeExtracted.results.length}, added=${homeAdded}, total=${allOffers.length}`);

  // Save checkpoint immediately after homepage
  await fs.writeFile(
    OUT_FILE,
    JSON.stringify({ shop: "celynora", url: SHOP_HOME_URL, blocked: false, stage: "home_done", total: allOffers.length, offers: allOffers }, null, 2),
    "utf-8"
  );

  // Phase B: Click 全部商品 navigation link naturally
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(1800);

  const clickedAll = await page.evaluate(() => {
    const links = Array.from(document.querySelectorAll("a, span, li")).filter((el) => {
      const t = (el.innerText || "").trim();
      return t === "全部商品" && el.offsetWidth > 0 && el.offsetHeight > 0;
    });
    if (!links.length) return false;
    const target = links[0].closest("a") || links[0];
    target.click();
    return true;
  });

  if (clickedAll) {
    console.log("[NAV] Clicked 全部商品, waiting...");
    await page.waitForTimeout(4000);

    for (let pageIdx = 1; pageIdx <= 12; pageIdx++) {
      status = await checkPunish();
      if (status.punish) {
        console.log(`[CAPTCHA_BLOCKED] offerlist hit punish on page ${pageIdx}: ${status.url}`);
        await fs.writeFile(
          OUT_FILE,
          JSON.stringify({ shop: "celynora", url: status.url, blocked: true, stage: `offerlist_p${pageIdx}`, total: allOffers.length, offers: allOffers }, null, 2),
          "utf-8"
        );
        await task.handOff();
        return;
      }

      await scrollThoroughly();
      const extracted = await extractCards("offerlist", pageIdx);
      const added = addOffers(extracted.results);
      console.log(`[OFFERLIST] Page ${pageIdx}: found=${extracted.results.length}, added=${added}, total=${allOffers.length}, hasNext=${extracted.hasNext}`);

      await fs.writeFile(
        OUT_FILE,
        JSON.stringify({ shop: "celynora", url: SHOP_HOME_URL, blocked: false, stage: `offerlist_p${pageIdx}`, total: allOffers.length, offers: allOffers }, null, 2),
        "utf-8"
      );

      if (!extracted.hasNext || pageIdx === 12) break;

      const clickedNext = await page.evaluate(() => {
        const btns = Array.from(document.querySelectorAll("button, a")).filter((el) => {
          const t = (el.innerText || "").trim();
          return t.includes("下一页") && t.length < 12 && el.offsetWidth > 0 && el.offsetHeight > 0;
        });
        const btn = btns[0];
        if (!btn || btn.disabled || btn.className.includes("disabled")) return false;
        btn.scrollIntoView({ block: "center" });
        btn.click();
        return true;
      });
      if (!clickedNext) break;
      await page.waitForTimeout(3500);
    }
  } else {
    console.log("[NAV] Could not find 全部商品 link on homepage.");
  }

  await fs.writeFile(
    OUT_FILE,
    JSON.stringify({ shop: "celynora", url: SHOP_HOME_URL, blocked: false, stage: "complete", total: allOffers.length, offers: allOffers }, null, 2),
    "utf-8"
  );
  console.log(`[DONE] Saved ${allOffers.length} unique offers to ${OUT_FILE}`);
  await task.finish({ keep: [] });
})();
