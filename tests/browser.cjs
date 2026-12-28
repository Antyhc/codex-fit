// Run from the repository with Playwright and a local Chrome/Chromium installation.
// CHROME_PATH may point to a specific browser executable. No browser downloads.
"use strict";
const assert = require("node:assert/strict");
const { existsSync } = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

const pageURL = pathToFileURL(path.resolve(__dirname, "../Codex-Fit.html")).href;
const executablePath = process.env.CHROME_PATH || [
  chromium.executablePath(), "/usr/bin/google-chrome", "/usr/bin/chromium"
].find(file => existsSync(file));

async function checkPage(browser, width, language) {
  const page = await browser.newPage({
    viewport: { width, height: 900 },
    isMobile: width < 600,
    hasTouch: width < 600,
    reducedMotion: "reduce",
    serviceWorkers: "block"
  });
  const errors = [];
  page.setDefaultTimeout(5000);
  page.on("pageerror", e => errors.push(e.message));
  await page.route(/^(https?|wss?):/, route => {
    errors.push("Unexpected network request");
    return route.abort();
  });
  await page.addInitScript(() => {
    window.fitViolations = [];
    document.addEventListener("securitypolicyviolation", e => window.fitViolations.push(e.violatedDirective));
  });

  async function visible(selector) {
    await page.locator(selector).waitFor({ state: "visible" });
    const extraWidth = await page.evaluate(() =>
      document.documentElement.scrollWidth - document.documentElement.clientWidth);
    assert(extraWidth <= 1, selector + " overflows by " + extraWidth + "px");
  }
  async function action(id) {
    const button = page.locator("#" + id);
    assert((await button.innerText()).trim(), id + " is missing its label");
    await button.click();
  }

  try {
    await page.goto(pageURL + "#" + language);
    assert.equal(await page.locator("html").getAttribute("lang"), language);
    await page.locator('[data-lang="' + language + '"]').click();
    assert.equal(await page.locator("html").getAttribute("lang"), language);
    await visible("#quickStart");
    await visible("#quickCopy");
    const box = await page.locator("#quickCopy").boundingBox();
    assert(box && box.width >= 44 && box.height >= 44, "Copy target must be at least 44 × 44 CSS pixels");

    // Traverse the actual keyboard order from navigation into the task.
    await page.locator("#goSetup").focus();
    for (let i = 0; i < 40; i++) {
      await page.keyboard.press("Tab");
      if (await page.locator("#quickCopy").evaluate(b => b === document.activeElement)) break;
    }
    assert(await page.locator("#quickCopy").evaluate(b => b.matches(":focus-visible")),
      "Main copy button cannot be reached with Tab");
    const report = page.locator("#qOut");
    await action("qProject");
    await page.selectOption("#quickTask", {label:language === "ru" ? "Интерфейсы" : "User interfaces"});
    await action("qText");
    await visible("#qOut");
    const text = await report.inputValue();
    assert(text.includes("320 CSS") && !text.includes("## 4."));
    assert(text.includes(language === "ru" ? "Только этот проект" : "Project only"));
    await page.locator("#quickCopy").press("Enter");
    await visible("#copyStatus");
    assert((await page.locator("#copyStatus").innerText()).trim());
    await page.locator("#qText").press("Enter");
    await page.evaluate(() => {document.documentElement.style.fontSize = "200%";});
    await visible("#quickCopy");
    await page.evaluate(() => {document.documentElement.style.fontSize = "";});
    await page.locator("#customize").press("Enter");
    await visible("#setup");
    await visible("#copy");
    assert.equal(await page.locator("#out").inputValue(), text);
    assert(text.includes("## 3."), "Missing plan");

    await action("goUsage");
    await visible("#usage");
    await action("tryDemo");
    await visible("#overall");
    assert.match(await page.locator("#overall").innerText(), /16[.,]67/);
    await action("goSettings");
    await visible("#settingsPage");
    await action("demoSettings");
    await visible("#diffView");
    assert((await page.locator("#fileDiff").innerText()).includes("AGENTS.md"));
    await action("goShare");
    await visible("#sharePage");
    await action("demoPrefs");
    await visible("#prefsPreview");
    const prompt = await page.locator("#prefOut").inputValue();
    assert(prompt.includes(language === "ru" ? "Только отчёт" : "Report only"));
    assert(!prompt.includes("## 4."), "Shared choices must stop at a plan");
    await action("goSetup");
    await visible("#quickStart");
    assert.deepEqual(await page.evaluate(() => window.fitViolations), []);
    assert.deepEqual(errors, []);
    console.log("OK", width, language);
  } finally {
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({ executablePath });
  try {
    console.log("Chromium", browser.version());
    for (const width of [320, 390, 768, 1280]) {
      for (const language of ["ru", "en"]) await checkPage(browser, width, language);
    }
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
