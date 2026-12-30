// Run from the repository with Playwright and a local Chrome/Chromium installation.
// CHROME_PATH may point to a specific browser executable. No browser downloads.
"use strict";
const assert = require("node:assert/strict");
const { existsSync, readFileSync } = require("node:fs");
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
  const marker = "fit-private-task-583";
  const otherLanguage = language === "ru" ? "en" : "ru";
  const reportOnly = lang => lang === "ru" ? "Только отчёт" : "Report only";
  const project = language === "ru" ? "Только этот проект" : "Project only";
  page.setDefaultTimeout(5000);
  page.on("pageerror", e => errors.push(e.message));
  page.on("framenavigated", frame => {
    if (frame === page.mainFrame() && (new URL(frame.url()).search || frame.url().includes(marker))) {
      errors.push("The builder put data into the URL");
    }
  });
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
  async function switchTo(lang) {
    await page.locator('[data-lang="' + lang + '"]').click();
    assert.equal(await page.locator("html").getAttribute("lang"), lang);
  }
  async function assertNoLeaks() {
    assert.equal(new URL(page.url()).search, "");
    assert(!page.url().includes(marker));
    assert(!await page.evaluate(token =>
      [localStorage, sessionStorage].some(storage => JSON.stringify(storage).includes(token)), marker));
    assert.deepEqual(await page.evaluate(() => window.fitViolations), []);
    assert.deepEqual(errors, []);
  }

  try {
    await page.goto(pageURL + "#" + language);
    assert.equal(await page.locator("html").getAttribute("lang"), language);
    await switchTo(language);
    await visible("#welcomePage");
    assert(await page.locator("#toolTabs").isHidden());
    assert(await page.locator("#recipesHome").isHidden());
    const readme = language === "ru" ? "README.ru.md" : "README.md";
    const universal=readFileSync(path.resolve(__dirname,"..",readme),"utf8").split("\x60\x60\x60text\n")[1].split("\n\x60\x60\x60")[0];
    const startCopy=page.locator("#welcomeCopy");
    assert.equal(await page.locator("#welcomeOut").inputValue(),universal);
    assert((await startCopy.boundingBox()).height >= 44);
    await startCopy.press("Enter");
    await visible("#welcomeStatus");
    await switchTo(otherLanguage);
    assert.notEqual(await page.locator("#welcomeOut").inputValue(),universal);
    await switchTo(language);
    assert.equal(await page.locator("#welcomeOut").inputValue(),universal);
    await page.locator("html").evaluate(n=>n.style.fontSize="200%");
    await visible("#welcomePage");
    if (await page.locator("#welcomeOut").isHidden()) await page.locator("#welcomeReview > summary").press("Enter");
    await visible("#welcomeOut");
    await page.locator("html").evaluate(n=>n.style.fontSize="");
    await page.locator("#welcomeDoctor").press("Enter");
    await visible("#doctorPage");
    assert.equal(await page.evaluate(()=>document.activeElement.id),"doctorTitle");
    await action("demoDoctor");
    await visible("#doctorExample");
    await visible("#doctorFinding");
    const exampleTitle=await page.locator("#doctorFinding").innerText();
    await switchTo(otherLanguage);
    assert.notEqual(await page.locator("#doctorFinding").innerText(),exampleTitle);
    await switchTo(language);
    await page.locator("html").evaluate(n=>n.style.fontSize="200%");
    await visible("#doctorResult");
    await page.locator("#desktopGuide > summary").press("Enter");
    await visible("#desktopZip");
    assert.match(await page.locator("#desktopGuide code").innerText(), new RegExp("--lang "+language+"$"));
    // Exercise the same explicit download as the settings panel, without a network request.
    await page.evaluate(()=>document.getElementById("sourceZip").addEventListener("click", e=>{
      e.preventDefault();
      window.fitZip=e.currentTarget.href;
    },{once:true}));
    await action("desktopZip");
    assert.equal(await page.evaluate(()=>window.fitZip),"https://github.com/Antyhc/codex-fit/archive/refs/heads/main.zip");
    await page.locator("#desktopGuide > summary").press("Enter");
    await page.locator("html").evaluate(n=>n.style.fontSize="");
    await action("demoDoctor");
    const openDoctor=body=>page.locator("#doctorFile").setInputFiles({
      name:marker+".jsonl",mimeType:"application/x-ndjson",buffer:Buffer.from(body)
    });
    await openDoctor(marker);
    await visible("#doctorError");
    assert(await page.locator("#doctorResult").isHidden());
    await openDoctor([
      {type:"thread.started",thread_id:marker},
      {type:"turn.started"},
      {type:"item.completed",item:{type:"command_execution",id:"0",command:marker,
        status:"completed",exit_code:0,aggregated_output:marker.repeat(1024)}},
      {type:"turn.completed",usage:{input_tokens:200,cached_input_tokens:125,output_tokens:8}}
    ].map(row=>JSON.stringify(row)).join("\n"));
    await visible("#doctorResult");
    assert.match(await page.locator("#doctorFinding").innerText(),/16/);
    assert(!(await page.locator("#doctorPage").innerText()).includes(marker));
    assert.equal(await page.locator("#doctorFile").inputValue(),"");
    await action("clearDoctor");
    assert(await page.locator("#doctorResult").isHidden());
    await assertNoLeaks();
    await action("goHome");
    assert.equal(await page.locator("#welcomeOut").inputValue(),universal);
    await action("openRecipes");
    await visible("#recipesHome");
    assert(await page.locator("#quickStart").isHidden());
    const pick = page.locator("#recipeOut"), follow = page.locator("#enableOut");
    const recipeText = await pick.inputValue();
    assert(recipeText.includes("codex-fit-analyze-logs") && recipeText.includes(reportOnly(language)));
    assert(!recipeText.includes("## 4.") && !recipeText.includes("codex-fit-test-form"));
    await visible("#skillPreviews");
    const installBox=page.locator("#skillPreviews");
    assert((await installBox.innerText()).includes("$HOME/.agents/skills/codex-fit-analyze-logs/SKILL.md"));
    assert((await installBox.innerText()).includes("$codex-fit-analyze-logs"));
    assert(recipeText.includes(await installBox.locator("p").innerText()));
    assert(recipeText.includes(await page.locator("#sampleBody").innerText()));
    assert.equal(await page.locator(".skillGroup .recipePick").count(),33);
    assert.equal(await page.locator(".skillGroup").count(),8);
    const filter=page.locator("#recipeFilter");
    await filter.fill("ci");
    await visible("#pick-ci");
    assert(await page.locator("#pick-trace").isHidden());
    await filter.fill("EXPLAIN");
    await visible("#pick-sql");
    assert(await page.locator("#pick-logs").isHidden());
    await action("pick-sql");
    assert((await pick.inputValue()).includes("codex-fit-read-query-plan"));
    await action("pick-sql");
    await filter.fill("zz-missing-skill-99");
    assert.equal(await page.locator(".skillGroup:visible").count(),0);
    assert((await page.locator("#recipeMatches").innerText()).includes(await page.locator("#name-logs").textContent()));
    assert.equal(await pick.inputValue(),recipeText);
    await filter.fill("");
    await visible("#pick-logs");
    for (const group of await page.locator(".skillGroup").all()) {
      if (!await group.evaluate(n=>n.open)) await group.locator("summary").press("Enter");
    }
    // Check the visible catalog against both sets of source headings, including collapsed groups.
    const cards = page.locator(".skillGroup .recipePick");
    const rendered = await cards.evaluateAll(buttons => buttons.map(button => ({
      id: button.id.slice("pick-".length),
      title: button.querySelector("strong").innerText,
      hint: button.querySelector("small").textContent,
      visible: button.getClientRects().length > 0 && button.scrollWidth <= button.clientWidth + 1
    })));
    assert.equal(new Set(rendered.map(card => card.id)).size,33);
    for(const card of rendered){
      const ru = readFileSync(path.resolve(__dirname,"..","recipes",card.id+".md"),"utf8");
      const name = ru.match(/^name: (codex-fit-[a-z-]+)$/m)[1];
      const file = language === "en" ? "skills/"+name+"/SKILL.md" : "recipes/"+card.id+".md";
      const source = readFileSync(path.resolve(__dirname,"..",file),"utf8");
      assert.equal(card.title,source.match(/^# (.+)$/m)[1]);
      assert(card.hint.trim() && card.visible, file + " has a missing hint or clipped button");
    }
    await action("pick-diff");
    assert((await pick.inputValue()).includes("codex-fit-explain-diff"));
    await page.locator("#group-git > summary").press("Enter");
    await visible("#group-git summary small");
    await page.locator("#group-git > summary").press("Enter");
    await action("pick-diff");
    assert.equal(await pick.inputValue(),recipeText);
    await action("pick-logs");
    assert(await page.locator("#skillPanel").isHidden());
    assert(await page.locator("#recipeCopy").isDisabled());
    await action("pick-logs");
    await action("pick-search");
    await action("pick-form");
    await action("pick-calls");
    assert.equal(await installBox.locator("code").count(),4);
    await action("pick-calls");
    await action("recipeProject");
    assert.equal(await installBox.locator("code").count(),3);
    assert(!(await installBox.innerText()).includes("$HOME/"));
    await page.locator("#recipeNote").fill(marker);
    await action("recipeCopy");
    await visible("#recipeStatus");
    assert((await pick.inputValue()).includes(marker));
    await page.locator("#recipeEnable > summary").click();
    await visible("#enableCopy");
    assert(await page.locator("#enableCopy").isDisabled());
    await page.locator("#allow-form").check();
    assert.equal(await installBox.locator("code").count(),1);
    assert((await installBox.innerText()).includes("$codex-fit-test-form"));
    await action("enableCopy");
    await visible("#enableStatus");
    assert((await follow.inputValue()).includes("codex-fit-test-form/SKILL.md"));
    assert(!/analyze-logs|\$HOME|fit-private-task/.test(await follow.inputValue()));
    await switchTo(otherLanguage);
    assert.equal(await follow.inputValue(),"");
    await switchTo(language);
    await action("recipeGlobal");
    await action("pick-search");
    await action("pick-form");
    await page.locator("#recipeNote").fill("");
    assert.equal(await pick.inputValue(),recipeText);
    await page.locator("html").evaluate(n=>n.style.fontSize="200%");
    await visible("#recipesHome");
    await action("pick-trace");
    await action("pick-coverage");
    await visible("#skillPreviews");
    assert((await installBox.innerText()).includes("$codex-fit-debug-stacktrace"));
    assert((await installBox.innerText()).includes("$codex-fit-check-test-coverage"));
    await page.locator("#recipeEnable > summary").press("Enter");
    await visible("#allow-coverage");
    await action("goHome");
    await visible("#openGame");
    await page.locator("#openGame").press("Enter");
    const gameKeys=["task","tune","replay","audit"];
    const gamePlan=await pick.inputValue();
    assert.equal(await page.locator("#recipeCount").innerText(),"4 / 33");
    for(const key of gameKeys) await visible("#pick-"+key+'[aria-pressed="true"]');
    assert.equal(await installBox.locator("code").count(),4);
    await filter.fill("zz-missing-skill-99");
    await action("pickAll");
    assert.equal(await filter.inputValue(),"");
    assert.equal(await page.locator("#recipeCount").innerText(),"33 / 33");
    await visible("#planSize");
    const size = (await pick.inputValue()).length;
    assert((await page.locator("#planSize").innerText()).replace(/[^0-9]/g, "").includes(String(size)));
    assert.equal(await installBox.locator("code").count(),33);
    await page.locator("#recipeEnable > summary").press("Enter");
    await visible("#allowAll");
    await page.locator("#allowAll").press("Space");
    assert.equal((await follow.inputValue()).match(/\/SKILL\.md/g).length,33);
    const allApproved = await follow.inputValue();
    await filter.fill("handoff");
    await visible("#pick-handoff");
    assert.equal(await follow.inputValue(),allApproved);
    await action("gamePreset");
    assert.equal(await filter.inputValue(),"");
    assert.equal(await pick.inputValue(),gamePlan);
    assert(await page.locator("#planSize").isHidden());
    assert.equal(await follow.inputValue(),"");
    await page.locator("#recipeEnable > summary").press("Enter");
    await page.locator("#allowAll").check();
    assert.equal((await follow.inputValue()).match(/\/SKILL\.md/g).length,4);
    await page.locator("#recipeNote").fill(marker);
    assert.equal(await follow.inputValue(),"");
    await page.locator("#recipeNote").fill("");
    await action("clearPicks");
    assert.equal(await pick.inputValue(),"");
    assert(await page.locator("#skillPanel").isHidden());
    await page.locator("html").evaluate(n=>n.style.fontSize="");
    await assertNoLeaks();
    await action("openAdvanced");
    await visible("#setup");
    await action("goSetup");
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
    const options = page.locator("#editChoices");
    for (const id of ["qProject", "qBoth", "quickTask", "myTask", "priority", "applyItem"]) {
      assert(await page.locator("#" + id).isHidden(), id + " must start collapsed");
    }
    assert.equal(await page.locator("#quickPlan").innerText(), language === "ru" ? "Мой профиль" : "My profile");
    assert.equal(await page.locator("#quickFocus").innerText(), language === "ru" ? "Подберите за меня" : "Choose for me");
    await visible("#quickWarning");
    await page.locator("#quickCopy").press("Enter");
    await visible("#copyStatus");
    await options.press("Enter");
    await visible("#qProject");
    await action("qProject");
    await action("reviewChoices");
    assert(await page.locator("#qBoth").isHidden());
    assert(await page.locator("#quickCopy").evaluate(b => b === document.activeElement));
    await options.press("Enter");
    await page.selectOption("#quickTask", {label:language === "ru" ? "Интерфейсы" : "User interfaces"});
    await action("qText");
    await visible("#qOut");
    const text = await report.inputValue();
    assert(text.includes("320 CSS") && !text.includes("## 4."));
    assert(text.includes(project));
    await page.locator("#quickCopy").press("Enter");
    await visible("#copyStatus");
    assert((await page.locator("#copyStatus").innerText()).trim());
    await page.locator("#qText").press("Enter");
    await page.evaluate(() => {document.documentElement.style.fontSize = "200%";});
    await visible("#quickCopy");
    await page.evaluate(() => {document.documentElement.style.fontSize = "";});
    await page.locator("#myTask").fill(marker);
    await page.locator("#moreLabel").press("Enter");
    const python = page.locator("#extraTasks").getByRole("checkbox", { name: /Python/ });
    await python.check();
    await page.selectOption("#priority", "5");
    await visible("#myContext");
    const custom = await report.inputValue();
    assert(custom.includes(marker) && custom.includes("Python") && custom.includes(reportOnly(language)));
    assert(!custom.includes("## 4."));
    await switchTo(otherLanguage);
    assert.equal(await page.locator("#myTask").inputValue(), marker);
    assert.equal(await page.locator("#priority").inputValue(), "5");
    assert(await python.isChecked());
    const translated = await report.inputValue();
    assert(translated.includes(marker) && translated.includes(reportOnly(otherLanguage)));
    await switchTo(language);
    assert.equal(await report.inputValue(), custom);
    await assertNoLeaks();
    await page.locator("#customize").press("Enter");
    await visible("#setup");
    await visible("#copy");
    assert.equal(await page.locator("#out").inputValue(), custom);
    assert(text.includes("## 3."), "Missing plan");

    // Both plans require an explicit choice before preparing one follow-up.
    await action("toQuick");
    await action("qBoth");
    await page.locator("#follow > summary").press("Enter");
    await visible("#flowArea");
    const next = page.locator("#nextOut");
    const copyNext = page.locator("#copyNext");
    assert(await copyNext.isDisabled());
    await page.selectOption("#flowArea", "project");
    await action("reviewAdvice");
    assert((await next.inputValue()).includes(reportOnly(language)));
    await action("applyItem");
    await page.locator("#itemNumber").fill("0");
    assert(await copyNext.isDisabled());
    assert.equal(await next.inputValue(), "");
    await page.locator("#itemNumber").fill("17");
    assert(await copyNext.isEnabled());
    const item = await next.inputValue();
    assert(item.includes(project) && item.includes("17"));
    assert(item.includes(language === "ru" ? "Без установок" : "No installs"));
    assert(!item.includes(marker));
    await copyNext.press("Enter");
    await visible("#nextStatus");
    await action("checkResult");
    assert((await next.inputValue()).includes(reportOnly(language)));
    await action("undoItem");
    assert((await next.inputValue()).includes("SHA256SUMS"));
    await page.selectOption("#flowArea", "");
    assert(await copyNext.isDisabled());
    assert.equal(await next.inputValue(), "");

    await action("goUsage");
    await visible("#usage");
    await visible("#entry");
    assert(await page.locator("#results").isHidden());
    await page.locator("#stability > summary").press("Enter");
    await visible("#controlTotals");
    assert.match(await page.locator("#controlTotals").innerText(),/-57[.,]29%/);
    await action("tryReal");
    await visible("#repeatTasks");
    await page.locator("html").evaluate(n=>n.style.fontSize="200%");
    await visible("#acceptedTotals");
    await page.locator("html").evaluate(n=>n.style.fontSize="");
    await page.locator("#stability > summary").press("Enter");
    await visible("#realNote");
    for (const mode of ["large","previous","shown","hidden"]) {
      await page.selectOption("#realMode",mode);
      await visible("#largeResults");
      assert.equal(await page.locator("#largeRows tr").count(),3);
      assert((await page.locator("#realValid").innerText()).includes("6/6"));
    }
    for (const [mode, count] of [["auto",12],["recheck",2],["selection",8],["named",6]]) {
      await page.selectOption("#realMode",mode);
      assert.equal(await page.locator("#pairs tr").count(),count);
      assert((await page.locator("#realValid").innerText()).includes("/"+count));
    }
    await visible("#overall");
    assert(await page.locator("#entry").isHidden());
    assert.match(await page.locator("#realOutcome").innerText(),/A \d+\/\d+/);
    await switchTo(otherLanguage);
    // The local file deliberately leaves browser history alone.
    assert.equal(page.url(), pageURL + "#" + language);
    await visible("#realNote");
    assert((await page.locator("#realOutcome").innerText()).includes("6/6"));
    assert.equal(await page.locator("#realMode").inputValue(),"named");
    await switchTo(language);
    await action("tryReal");
    await visible("#entry");
    await action("tryDemo");
    await visible("#overall");
    assert.match(await page.locator("#overall").innerText(), /16[.,]67/);
    await action("goSettings");
    await visible("#settingsPage");
    await page.locator("#localHelpers > summary").press("Enter");
    await page.selectOption("#helperTask","search");
    assert((await page.locator("#helperWin").innerText()).includes("plan --lang "+language+" --global --with-tools search"));
    await page.locator("#localHelpers > summary").press("Enter");
    await page.locator("#checkSkills > summary").press("Enter");
    await visible("#checkSkills code:first-of-type");
    assert((await page.locator("#checkSkills").innerText()).includes("updates --lang "+language+" --global"));
    await action("demoSettings");
    await visible("#diffView");
    assert((await page.locator("#fileDiff").innerText()).includes("AGENTS.md"));
    await action("goShare");
    await visible("#sharePage");
    await visible("#sharePrimary");
    const pending = page.waitForEvent("download");
    await action("savePrefs");
    const download = await pending;
    const chunks = [];
    for await (const chunk of await download.createReadStream()) chunks.push(chunk);
    const file = Buffer.concat(chunks);
    assert.deepEqual(JSON.parse(file.toString("utf8")),
      {format:"codex-fit/preferences/1", scenario:"ui", detail:"short"});
    await page.locator("#filePrefs").setInputFiles({
      name: download.suggestedFilename(), mimeType: "application/json", buffer: file
    });
    await visible("#prefsPreview");
    assert(!(await page.locator("#prefOut").inputValue()).includes(marker));
    await action("demoPrefs");
    await visible("#prefsPreview");
    const prompt = await page.locator("#prefOut").inputValue();
    assert(prompt.includes(reportOnly(language)) && !prompt.includes(marker));
    assert(!prompt.includes("## 4."), "Shared choices must stop at a plan");
    await action("goSetup");
    await visible("#quickStart");
    assert((await report.inputValue()).includes(marker));
    await action("clearPersonal");
    assert.equal(await page.locator("#myTask").inputValue(), "");
    assert.equal(await page.locator("#priority").inputValue(), "0");
    assert(!await python.isChecked());
    await action("qProject");
    assert.equal(await report.inputValue(), text);

    await page.selectOption("#theme", "dark");
    await action("goHelp");
    await visible("#helpPage");
    assert.equal(await page.locator("html").getAttribute("data-theme"), "dark");
    await page.locator("#helpPage details:has(#helpUsage) > summary").press("Enter");
    await action("helpUsage");
    await visible("#demoNote");
    await visible("#assessment");
    assert.match(await page.locator("#findings").innerText(), /4[.,]55/);
    await action("goHelp");
    await page.locator("#helpPage details:has(#helpChanges) > summary").press("Enter");
    await action("helpChanges");
    await visible("#settingsExample");
    await visible("#diffView");
    await action("goHelp");
    await action("helpStart");
    await visible("#quickStart");
    await page.selectOption("#theme", "light");
    assert.equal(await page.locator("html").getAttribute("data-theme"), "light");
    await assertNoLeaks();

    await page.goto("about:blank");
    await page.goto(pageURL + "#" + language + "-recipes");
    await visible("#recipesHome");
    assert(await page.locator("#welcomePage").isHidden());
    await action("goHome");
    await visible("#welcomePage");
    await page.locator("#moreFeatures > summary").press("Enter");
    await action("welcomeSetup");
    await visible("#quickStart");
    await page.goto("about:blank");
    await page.goto(pageURL + "#" + language + "-usage-real");
    await visible("#realNote");
    assert.equal(await page.locator("#pairs tr").count(),12);
    await page.goto(pageURL + "#" + language + "-usage");
    await visible("#entry");
    assert(await page.locator("#realNote").isHidden());
    // Open each public demo cold, then check its ordinary route in the same tab.
    for (const [section,demo,empty,result] of [
      ["doctor","#doctorExample","#pickDoctor","#doctorResult"],
      ["usage","#demoNote","#entry","#overall"],
      ["settings","#settingsExample","#snapEntry","#diffView"]
    ]) {
      await page.goto("about:blank");
      const address = pageURL + "#" + language + "-" + section;
      await page.goto(address + "-demo");
      await visible(demo);
      await visible(result);
      assert(await page.locator(empty).isHidden());
      assert.equal(await page.locator("html").getAttribute("lang"), language);
      await page.goto(address);
      await visible(empty);
      assert(await page.locator(demo).isHidden());
      assert(await page.locator(result).isHidden());
      await assertNoLeaks();
    }
    console.log("OK", width, language);
  } finally {
    await page.close();
  }
}

// Emulate the published origin in memory. All other requests stay blocked.
async function checkHostedHistory(browser) {
  const page = await browser.newPage({serviceWorkers:"block"});
  const address = "https://codex-fit.test/";
  const body = readFileSync(path.resolve(__dirname, "../Codex-Fit.html"), "utf8");
  const requests = [];
  try {
    page.setDefaultTimeout(5000);
    await page.route("**/*", route => {
      const url = route.request().url().split("#")[0];
      if (url === address && route.request().isNavigationRequest()) {
        return route.fulfill({status:200, contentType:"text/html; charset=utf-8", body});
      }
      requests.push(url);
      return route.abort();
    });
    await page.goto(address + "#ru-usage-real");
    await page.selectOption("#realMode","named");
    for (const language of ["en","ru"]) {
      await page.locator('[data-lang="' + language + '"]').click();
      await page.waitForURL(address + "#" + language + "-usage-real");
      assert.equal(await page.locator("html").getAttribute("lang"), language);
      assert.equal(await page.locator("#realMode").inputValue(), "named");
      assert(await page.locator("#realNote").isVisible());
    }
    await page.locator("#tryReal").click();
    await page.waitForURL(address + "#ru-usage");
    await page.goBack();
    await page.locator("#realNote").waitFor({state:"visible"});
    assert.equal(page.url(), address + "#ru-usage-real");
    await page.goto(address + "#ru-doctor-demo");
    await page.locator("#doctorExample").waitFor({state:"visible"});
    await page.locator('[data-lang="en"]').click();
    await page.waitForURL(address + "#en-doctor-demo");
    await page.locator("#clearDoctor").click();
    await page.waitForURL(address + "#en-doctor");
    assert(await page.locator("#doctorResult").isHidden());
    assert.deepEqual(requests, []);
    console.log("OK hosted benchmark history");
  } finally {
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({ executablePath });
  try {
    console.log("Chromium", browser.version());
    await checkHostedHistory(browser);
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
