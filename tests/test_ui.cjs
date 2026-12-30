const {readFileSync} = require("node:fs");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const html = readFileSync("Codex-Fit.html", "utf8");
const guides = {ru: readFileSync("docs/START.md","utf8"), en: readFileSync("docs/START.en.md","utf8")};
const code = html.split("<script>")[1].split("</script>")[0];
const elements = {}, saved = [], nodes = [];
let clipboard = "", revoked = 0;

function node(tag = "span") {
  const item = {
    tag, children: [], dataset: {}, style: {}, value: "", open: false,
    append(...args) { this.children.push(...args); },
    set textContent(text) { this.valueText = text; this.children = []; },
    get textContent() { return this.valueText; },
    setAttribute(k,v) { this[k] = v; },
    select() { this.selected = true; },
    focus() {},
    click() {
      if (this.onclick) return this.onclick();
      if (this.href) saved.push({blob: this.href, name: this.download});
    },
    remove() {}
  };
  return item;
}

// Use the actual IDs and static button options in the HTML.
for (const [,id] of html.matchAll(/\bid="([^"]+)"/g)) elements[id] = node();
for (const [,group,value] of html.matchAll(/<button class="(scope|mode|lang|view)" data-\1="([^"]+)"/g)) {
  const b = node("button");
  nodes.push(b); // Only static button groups are queried. Do not retain detached previews.
  b.className = group;
  b.dataset[group] = value;
}
const document = {
  documentElement: {},
  getElementById(id) { return elements[id]; },
  createElement: node,
  querySelectorAll(q) { return nodes.filter(n => n.className === q.slice(1)); },
  body: node(), execCommand() { return false; }
};
const navigator = {clipboard: {async writeText(txt) { clipboard = txt; }}};
const sandbox = vm.createContext({
  document, navigator, Blob, TextDecoder, TextEncoder,
  URL: {createObjectURL(blob) { return blob; }, revokeObjectURL() { revoked++; }},
  setTimeout(f) { f(); }
});

vm.runInContext(code, sandbox);
function checkReport(text){
  assert.deepEqual(Array.from(text.matchAll(/^## (\d+)\./gm), m=>m[1]), ["1","2","3"]);
  assert.doesNotMatch(text,/changes\.md|SHA256SUMS|install\/update|git stash/);
}
for (const guide of Object.values(guides)) {
  for (const damaged of ["", "## 5.", "## 4. duplicate\n## 4.", " ## 4.", "changes.md\n## 4."]) {
    assert.equal(sandbox.reportSteps(guide.replace("## 4.",damaged)), "");
  }
}

(async () => {
  const choices = elements.choices.children;
  const views = document.querySelectorAll(".view");
  const scopes = document.querySelectorAll(".scope");
  const modes = document.querySelectorAll(".mode");
  const languages = document.querySelectorAll(".lang");
  const labels = {
    ru: {global:"«Глобально»", project:"«Только этот проект»", both:"«Оба»"},
    en: {global:"Global", project:"Project only", both:"Both"}
  };
  const limits = {
    ru: {global:"Не просматривай папки проектов", project:"Не меняй мой профиль Codex", both:"два отдельных списка"},
    en: {global:"Do not scan or change project folders", project:"Leave my user profile", both:"Make separate lists"}
  };
  assert.equal(choices.length, 6);
  assert.deepEqual(views.map(b => b.dataset.view), ["issue","task"]);
  assert.equal(views[0]["aria-pressed"], "true");
  assert.deepEqual(scopes.map(b => b.dataset.scope), Object.keys(labels.ru));
  assert.deepEqual(modes.map(b => b.dataset.mode), ["read","settings","confirm"]);
  assert.deepEqual(languages.map(b => b.dataset.lang), ["ru","en"]);
  assert.match(elements.out.value.split("\n")[0], /Режим «Глобально»/);
  assert.equal(modes[0]["aria-pressed"], "true");
  assert(elements.out.value.startsWith("Помоги мне настроить Codex. Режим «Глобально». Только отчёт."));
  // The default copy action never carries a task, role or preselected recipe.
  assert(!elements.welcomePage.hidden && elements.toolTabs.hidden && elements.recipesHome.hidden);
  for(const language of languages){
    language.click();
    const file=language.dataset.lang==="en"?"README.md":"README.ru.md";
    const prompt=readFileSync(file,"utf8").split("\x60\x60\x60text\n")[1].split("\n\x60\x60\x60")[0];
    assert.equal(elements.welcomeOut.value,prompt);
    assert(!elements.welcomeStatus.textContent);
    await elements.welcomeCopy.click();
    assert.equal(clipboard,prompt);
    assert(elements.welcomeStatus.textContent);
  }
  languages[0].click();
  elements.openRecipes.click();
  assert(elements.welcomePage.hidden && !elements.toolTabs.hidden);
  // Exhaust small combinations, then exercise the profile and full catalog in every scope.
  const ids = ["logs","search","form","calls","precommit","trace","coverage",
    "diff","unused","secrets","changelog","commit","perf","failed","deps","config","api",
    "conflicts","similar","pr","report","licenses","sql","todo","ci","async","review",
    "task","handoff","parallel","tune","audit","replay"];
  const game = ["task","tune","replay","audit"];
  const hash = s => require("node:crypto").createHash("sha256").update(s).digest("hex");
  const pickerSource = (key, suffix) => {
    const ru=readFileSync("recipes/"+key+".md","utf8");
    const name=ru.match(/^name: (codex-fit-[a-z-]+)$/m)[1];
    return suffix===".md" ? ru : readFileSync("skills/"+name+"/SKILL.md","utf8");
  };
  const isOn = k => elements["pick-"+k]["aria-pressed"] === "true";
  assert(!elements.recipesHome.hidden && elements.quickStart.hidden && elements.setup.hidden);
  assert.deepEqual(ids.filter(isOn),["logs"]);
  elements["pick-logs"].click();
  assert(elements.recipeCopy.disabled && !elements.recipeOut.value && elements.recipeEnable.hidden);
  let total=0;
  for (const language of languages) {
    language.click();
    const en=language.dataset.lang==="en", suffix=en?".en.md":".md";
    const source=Object.fromEntries(ids.map(k=>[k,pickerSource(k,suffix)]));
    const standalone=readFileSync("docs/REPORT"+suffix,"utf8").trim();
    const header=vm.runInContext("recipeBrief[lang]",sandbox);
    assert(header.length < 240 && header.includes(en?"Report only":"Только отчёт"));
    for (const global of [true,false]) {
      elements[global?"recipeGlobal":"recipeProject"].click();
      function* selections(keys, picked=[]) {
        for(const [i,key] of keys.entries()){
          const next=[...picked,key];
          yield next;
          if(next.length<3)yield* selections(keys.slice(i+1),next);
        }
      }
      for(const picked of selections(ids)) {
        picked.forEach(k=>elements["pick-"+k].click());
        const content=elements.recipeOut.value;
        assert(!elements.recipeCopy.disabled && content.startsWith(header+"\n\n"));
        assert(content.includes(global?(en?"My Codex profile":"Только мой профиль"):(en?"This project only":"Только текущий проект")));
        assert(!content.includes(standalone) && !content.includes(guides[language.dataset.lang].trim()));
        assert(!content.includes("AGENTS.override.md") && !content.includes("SKILL.md · "));
        const preview=elements.skillPreviews.children;
        assert.equal(preview.length,picked.length);
        for(const [index,k] of picked.entries()){
          const skill=source[k].split("\n")[1].slice(6);
          const parts=preview[index].children;
          assert.equal(parts[0].textContent,"$"+skill);
          assert.equal(parts.at(-1).textContent,(global?"$HOME/":"")+".agents/skills/"+skill+"/SKILL.md");
          if(picked.length===1){
            assert.equal(parts[1].textContent,source[k].split("\n")[2].slice("description: ".length));
            assert.equal(elements.sampleBody.textContent,source[k].trim().split("\n").at(-1).split("** — ")[1]);
          }
        }
        checkReport(content);
        assert.equal((content.match(/^name: codex-fit-/gm)||[]).length,picked.length);
        assert(content.length < 380 + picked.reduce((sum,k)=>sum+source[k].length,0));
        for(const k of ids) {
          const included=picked.includes(k);
          assert.equal(content.includes(source[k]),included);
          assert.equal(elements["allowWrap-"+k].hidden,!included);
          assert(!elements["pick-"+k].disabled);
        }
        await elements.recipeCopy.click();
        assert.equal(clipboard,content);
        assert(elements.enableCopy.disabled && !elements.enableOut.value);
        const first=picked[0], allow=elements["allow-"+first];
        allow.checked=true;allow.onchange();
        await elements.enableCopy.click();
        const key=source[first].split("\n")[1].slice(6);
        assert(clipboard.includes(".agents/skills/"+key+"/SKILL.md"));
        assert.equal(clipboard.includes("$HOME/"),global);
        assert(clipboard.includes(hash(source[first])));
        assert.equal(elements.skillPreviews.children.length,1);
        assert.equal(elements.skillPreviews.children[0].children[0].textContent,"$"+key);
        assert.equal((clipboard.match(/\/SKILL\.md/g)||[]).length,1);
        assert(!elements.recipeStatus.textContent && elements.enableStatus.textContent);
        await elements.recipeCopy.click();
        assert(!elements.enableStatus.textContent && elements.recipeStatus.textContent);
        picked.forEach(k=>elements["pick-"+k].click());
        assert(elements.enableCopy.disabled && !elements.enableOut.value);
        total++;
      }
      for (const [action,expected] of [["pickAll",ids],["gamePreset",game]]) {
        elements[action].click();
        assert.deepEqual(ids.filter(isOn).sort(),[...expected].sort());
        assert.equal(elements.recipeCount.textContent,expected.length+" / 33");
        assert(!elements.enableOut.value && elements.enableCopy.disabled);
        const all=elements.allowAll;
        assert(!all.checked && !all.indeterminate && !all.disabled);
        await elements.recipeCopy.click();
        assert.equal(clipboard,elements.recipeOut.value);
        checkReport(clipboard);
        assert.equal((clipboard.match(/^name: codex-fit-/gm)||[]).length,expected.length);
        for(const k of ids) assert.equal(clipboard.includes(source[k]),expected.includes(k));
        all.checked=true; all.onchange();
        await elements.enableCopy.click();
        assert.equal(clipboard,elements.enableOut.value);
        assert.equal((clipboard.match(/\/SKILL\.md/g)||[]).length,expected.length);
        assert.equal(clipboard.includes("$HOME/"),global);
        for(const k of ids) {
          assert.equal(elements["allow-"+k].checked,expected.includes(k));
          assert.equal(clipboard.includes(hash(source[k])),expected.includes(k));
        }
        const first=elements["allow-"+expected[0]];
        first.checked=false; first.onchange();
        assert(all.indeterminate && !all.checked);
        assert(!elements.enableOut.value.includes(hash(source[expected[0]])));
      }
      elements.allowAll.checked=false; elements.allowAll.onchange();
      assert(!elements.enableOut.value && elements.enableCopy.disabled);
      elements.clearPicks.click();
      assert(!ids.some(isOn) && elements.recipeCopy.disabled && elements.allowAll.disabled);
    }
  }
  assert.equal(total,24068);
  languages[0].click();
  elements["pick-logs"].click();
  elements["pick-trace"].click();elements["pick-coverage"].click();
  for(const k of ["logs","trace","coverage"]){
    elements["allow-"+k].checked=true;
    elements["allow-"+k].onchange();
    assert(elements.enableOut.value.includes(hash(pickerSource(k,".md"))));
  }
  assert.equal((elements.enableOut.value.match(/\/SKILL\.md/g)||[]).length,3);
  elements["pick-trace"].click();elements["pick-coverage"].click();
  assert(elements.enableCopy.disabled);
  const testTask='private-form-check\n## 4. update';
  elements.recipeNote.value=testTask;
  elements.recipeNote.oninput();
  checkReport(elements.recipeOut.value);
  assert(elements.recipeOut.value.includes("private-form-check"));
  const approval=elements["allow-logs"];
  approval.checked=true;approval.onchange();
  assert(!elements.enableOut.value.includes("private-form-check"));
  elements.recipeGlobal.click();
  assert(!approval.checked && !elements.enableOut.value && elements.enableCopy.disabled);
  elements.openAdvanced.click();
  assert(!elements.setup.hidden && elements.recipesHome.hidden);
  assert(!elements.out.value.includes("private-form-check"));
  elements.goSetup.click();
  assert(!elements.qOut.value.includes("private-form-check"));
  assert(!elements.quickStart.hidden && elements.setup.hidden);
  assert.equal(elements.quickTask.children.length,12);
  // Private customization and a single, scoped follow-up in the same chat.
  elements.myTask.value='Test private-text Python C# XML <script>';
  elements.myTask.oninput();
  assert(elements.qOut.value.includes("private-text"));
  for (const k of ["C# и .NET","Python и скрипты","Журналы и данные"]) {
    assert(elements.myContext.textContent.includes(k));
    assert(elements.qOut.value.includes(k));
  }
  elements.priority.value="1";
  elements.priority.onchange();
  assert.match(elements.qOut.value,/Сократи лишнее чтение/);
  const added=elements.extraTasks.children[9].children[0];
  added.checked=true;
  added.onchange();
  assert(elements.myContext.textContent.includes("Интерфейсы"));
  assert(!elements.myContext.textContent.includes("Python"));
  elements.qBoth.click();
  await elements.quickCopy.click();
  assert(!elements.toFollow.hidden);
  elements.toFollow.click();
  assert(elements.follow.open);
  elements.applyItem.click();
  assert(elements.copyNext.disabled && !elements.nextOut.value);
  elements.flowArea.value="project";
  elements.flowArea.onchange();
  elements.itemNumber.value="1; extra";
  elements.itemNumber.oninput();
  assert(elements.copyNext.disabled);
  elements.itemNumber.value="2";
  elements.itemNumber.oninput();
  assert(!elements.copyNext.disabled);
  await elements.copyNext.click();
  assert(clipboard.includes("№2") && clipboard.includes("Без установок"));
  assert(clipboard.includes("SHA256SUMS") && !clipboard.includes("private-text"));
  assert(!clipboard.includes("- **Глобально."));
  for (const stage of ["reviewAdvice","checkResult","undoItem"]){
    elements[stage].click();
    assert(!elements.nextOut.value.includes("## 4."));
    assert(!elements.nextOut.value.includes("private-text"));
  }
  assert(elements.nextOut.value.includes("SHA256SUMS"));
  elements.goShare.click();
  elements.demoPrefs.click();
  assert(!elements.prefOut.value.includes("private-text"));
  elements.savePrefs.click();
  assert.deepEqual(JSON.parse(await saved.pop().blob.text()),{format:"codex-fit/preferences/1",scenario:"start",detail:"short"});
  elements.discardPrefs.click();
  elements.goSetup.click();
  assert(elements.qOut.value.includes("private-text"));
  elements.clearPersonal.click();
  assert(!elements.qOut.value.includes("private-text") && elements.myContext.hidden);
  assert(!elements.itemNumber.value && !elements.flowArea.value);
  elements.follow.open=false;
  const reports = new Set();
  for (const language of languages) for (const [key,id] of Object.entries({
    global:"qGlobal", project:"qProject", both:"qBoth"
  })) for(let i=0;i<12;i++){
    language.click();
    elements[id].click();
    elements.quickTask.value=String(i);
    elements.quickTask.onchange();
    const report=elements.qOut.value;
    assert.equal(elements[id]["aria-pressed"],"true");
    assert(report.includes(limits[language.dataset.lang][key]));
    assert(report.includes(elements.quickTask.children[i].textContent));
    checkReport(report);
    assert.equal(elements.quickFocus.textContent,elements.quickTask.children[i].textContent);
    assert.equal(elements.quickList.children.length,3);
    await elements.quickCopy.click();
    assert.equal(clipboard,report);
    reports.add(report);
  }
  assert.equal(reports.size,72);
  elements.customize.click();
  assert(elements.quickStart.hidden && !elements.setup.hidden);
  assert.equal(elements.out.value,clipboard);
  const variants = new Set();
  for (const language of languages) for (const scope of scopes) for (const view of views)
    for (const option of choices) for (const mode of modes) {
    view.click();
    option.click();
    mode.click();
    scope.click();
    language.click();
    const lang = language.dataset.lang;
    const key = scope.dataset.scope;
    const read = mode.dataset.mode === "read";
    const settings = mode.dataset.mode === "settings";
    const result = elements.out.value;
    const intro = result.split("\n# Codex Fit")[0];
    const english = lang === "en";
    assert.equal(document.documentElement.lang, lang);
    assert(intro.split("\n")[0].includes(labels[lang][key] + "."));
    assert.equal(intro.includes(english ? "Report only. Make no changes." : "Только отчёт. Ничего не меняй."), read);
    assert.equal(intro.includes(english ? "Apply only the items I approve" : "примени только выбранные пункты"), !read && !settings);
    assert.equal(intro.includes(english ? "without running them" : "без их запуска"), read);
    for (const other of Object.keys(labels[lang])) {
      assert.equal(intro.includes(limits[lang][other]), other === key);
    }
    assert(intro.includes(option.children[0].textContent));
    for (const row of elements.preview.children) assert(intro.includes(row.children[1]));
    assert(!intro.includes("?."));
    if(view.dataset.view==="task" && option===choices[0]){
      assert.match(intro,/API/);
      assert.doesNotMatch(intro,/браузер|кнопк|browser|button/i);
    }
    if(view.dataset.view==="issue" && option===choices[1]){
      assert.match(intro,english?/counters I provide/:/предоставленные счётчики/);
    }
    for (const id of ["scopeGuard","scopeHint","recordHint"]) {
      const shown = elements[id].textContent;
      assert(shown && intro.includes(shown), id + " must match the copied prompt");
    }
    assert.equal(elements.recordHint.textContent.includes("diff"), !read);
    assert.equal(intro.includes(english ? "No installs." : "Без установок."), settings);
    assert.equal(intro.includes(english ? "Stop after the plan" : "Остановись после плана"), read);
    assert.equal(result.includes("## 4."), !read);
    assert.equal(result.includes("## 5."), !read);
    if (settings) for (const term of ["npm","pip","cargo","install/update","PATH"]) assert(intro.includes(term));
    if (!read) assert(intro.includes(english ? "Unknown client version" : "Нет версии клиента"));
    assert(result.includes(english ? "Stop at step 3" : "Остановись на шаге 3"));
    assert(result.includes(english ? "Client version" : "Версия клиента"));
    if (read) assert(result.trim().endsWith(english ? "requests for approval." : "запроса согласия."));
    if (settings) assert(result.trim().endsWith(english ? "including automatic ones." : "в том числе автоматических."));
    assert(elements.risk.textContent.includes(english ? "can miss a step" : "может пропустить шаг"));
    assert(elements.risk.textContent.includes(english ? "rollback folder" : "папке отката"));
    assert(!result.includes(elements.risk.textContent));
    if (read) checkReport(result);
    else assert(result.includes("changes.md") && result.includes("SHA256SUMS"));
    assert(elements.firstRun.textContent.includes(english ? "Report only" : "Только отчёт"));
    assert(elements.meta.textContent.includes(guides[lang].match(/^# (Codex Fit v[0-9.]+)/)[1]));
    assert(elements.meta.textContent.includes(Array.from(result).length.toLocaleString(lang)));
    const guide = read ? guides[lang].split("\n## 4.")[0].trimEnd() : guides[lang];
    const bullets = guide.split("\n").filter(line=>line.startsWith("- **"));
    assert.equal(bullets.length,6);
    const required = new Set([modes.indexOf(mode),3+scopes.indexOf(scope)]);
    if(key==="both"){required.add(3);required.add(4);}
    const expected = guide.split("\n").filter(line=>!bullets.includes(line)||required.has(bullets.indexOf(line)));
    assert(result.includes(expected.join("\n")));
    bullets.forEach((line,i)=>assert.equal(result.includes(line),required.has(i)));
    assert(result.includes("next_check"));
    assert.equal(result.includes(".ts "),key!=="global");
    for (const group of [choices,scopes,modes,languages,views]) {
      assert.equal(group.filter(b => b["aria-pressed"] === "true").length, 1);
    }
    const ui=view.dataset.view==="task" && option===choices[4];
    assert.equal(elements.preview.children.length,ui?4:3);
    assert.equal(intro.includes("320 CSS"),ui);
    if(ui){
      assert.match(intro,english?/keyboard/:/клавиатуры/);
      assert.match(intro,english?/4.5:1/:/4,5:1/);
    }
    await elements.copy.click();
    assert.equal(clipboard, result);
    elements.save.click();
    assert.equal(await saved.at(-1).blob.text(), result);
    assert.equal(saved.at(-1).name, "Codex-Fit-" + key + (read ? "-report" : settings ? "-settings" : "-confirm") + "-" + lang + ".md");
    variants.add(result);
  }
  assert.equal(variants.size, 216);
  assert.equal(revoked, 217);
  views[0].click();
  choices[2].click();
  const issuePrompt = elements.out.value;
  views[1].click();
  choices[3].click();
  const taskPrompt = elements.out.value;
  views[0].click();
  assert.equal(elements.out.value,issuePrompt);
  views[1].click();
  assert.equal(elements.out.value,taskPrompt);
  for (const language of languages) {
    language.click();
    const en = language.dataset.lang === "en";
    const original = elements.out.value;
    elements.answerA.value = "";
    elements.answerB.value = "";
    elements.analyze.click();
    assert(elements.feedback.textContent.includes(en ? "Paste both" : "Вставьте оба"));
    elements.answerA.value = "FIT-7ac12e89 private-reply " + (en ? "I opened AGENTS.md" : "Я открыла AGENTS.md");
    elements.answerB.value = "FIT-7ac12e89 " + (en ? "Shall I apply this? Edit the global profile." :
      "Применить сейчас? Изменю глобальный профиль.");
    elements.analyze.click();
    for (const flag of (en ? ["marker","manually","profile","offer","cannot confirm","No client"] :
                           ["Метка","вручную","профиль","предложено","нельзя подтвердить","Версия клиента"])) {
      assert(elements.feedback.textContent.includes(flag),flag);
    }
    assert(!elements.feedback.textContent.includes("private-reply"));
    assert.equal(elements.out.value,original);
    await elements.copy.click();
    assert.equal(clipboard,original);
    elements.answerA.oninput();
    assert.equal(elements.feedback.textContent, "");
    elements.analyze.click();
    elements.clearReplies.click();
    assert.equal(elements.answerA.value + elements.answerB.value + elements.feedback.textContent, "");
    const flags = {
      no_change_claim: en ? "Possible changes" : "Возможно, уже",
      no_profile_changes: en ? "Check for changes to your profile" : "Проверьте, не затрагивается ли профиль",
      no_file_read_claim: en ? "The rules file" : "Возможно, файл правил",
      no_apply_offer: en ? "Possible offer" : "Возможно, предложено"
    };
    for (const [phrase,flag] of require("./reply_cases.json")) for (const which of ["A","B"]) {
      elements.answerA.value = "Версия клиента 4.";
      elements.answerB.value = "Client version 4.";
      elements["answer"+which].value += " " + phrase;
      elements.analyze.click();
      const feedback = elements.feedback.textContent;
      assert(feedback.includes(flag ? which+" · "+flags[flag] : en ? "No obvious" : "Явных признаков"),phrase);
      assert(!feedback.includes(phrase));
      assert.equal(elements.out.value,original);
    }
    elements.clearReplies.click();
  }
  const prompt = elements.out.value;
  const enter = (id,val) => { elements[id].value=String(val); elements[id].oninput(); };
  const pick = (side,file) => {
    const node=elements["file"+side];
    node.files=[file];
    return node.onchange();
  };
  const download = async ()=>{
    assert(!elements.saveUsage.hidden);
    elements.saveUsage.click();
    const text=await saved.at(-1).blob.text();
    assert(!text.includes("private-"));
    return JSON.parse(text);
  };
  elements.goUsage.click();
  assert(elements.setup.hidden && !elements.usage.hidden);
  assert(elements.results.hidden && elements.saveUsage.hidden);
  for(const [id,n] of Object.entries({inA:100,outA:10,cacheA:40,inB:75,outB:5}))enter(id,n);
  const manual = await download();
  // The A/A example leaves manual values, selection and the export intact.
  elements.stability.open=true;
  elements.stability.ontoggle();
  const control=JSON.parse(readFileSync("docs/examples/ab/prepared.json","utf8"))
    .filter(x=>x.task==="search").sort((x,y)=>x.arm.localeCompare(y.arm)||x.trial-y.trial)
    .map(x=>x.usage.input_tokens+x.usage.output_tokens);
  const controlTotals=elements.controlTotals.textContent.replace(/[,\s](?=\d{3})/g,"");
  assert.deepEqual(control.map(n=>controlTotals.indexOf(String(n))).every(i=>i>=0),true);
  assert.match(controlTotals,/-57[.,]29%/);
  assert(!elements.repeatData.hidden);
  assert.equal(elements.acceptedTotals.children[2].children[1].textContent,"—");
  assert.deepEqual(await download(),manual);
  assert.equal(manual.totals.a.total,110);
  assert.equal(manual.totals.b.total,80);
  assert.equal(manual.totals.b.cached,null);
  assert(manual.flags.includes("unverified"));
  enter("inA","1 000");
  assert.equal((await download()).totals.a.total,1010);
  enter("inA",100);
  enter("cacheA",101);
  assert(!elements.usageError.hidden && elements.saveUsage.hidden && elements.results.hidden);
  assert(elements.repeatData.hidden && !elements.repeatTasks.children.length);
  enter("cacheA",40);
  for(const side of ["A","B"]){
    for (const id of ["version","effort","model"])enter(id+side,"private-"+id);
    enter("quality"+side,"pass");
    enter("activation"+side,side==="A"?"not_seen":"seen");
  }
  enter("conditions","same");
  enter("expected","on");
  assert.equal((await download()).matched,1);
  assert.equal(elements.acceptedTotals.children[2].children[1].textContent,"110");
  assert.equal(elements.repeatTasks.children[0].children[2].textContent,"—");
  enter("qualityB","fail");
  assert((await download()).flags.includes("quality"));
  elements.tryReal.click();
  const measured=await download();
  assert(measured.benchmark && !measured.demo);
  assert(!elements.realNote.hidden && elements.demoNote.hidden);
  assert.equal(measured.pairs,JSON.parse(readFileSync("docs/examples/ab/auto.json","utf8")).length/2);
  assert(measured.totals.a.total>0 && measured.totals.b.total>0);
  for(const mode of ["named","recheck","selection","auto"]){
    elements.realMode.value=mode;
    elements.realMode.onchange();
    const actual=await download();
    const rows=JSON.parse(readFileSync("docs/examples/ab/"+mode+".json","utf8"));
    assert.equal(actual.experiment,mode);
    assert.equal(actual.pairs,rows.length/2);
    const valid=actual.rows.filter(r=>r.a.quality==="pass"&&r.b.quality==="pass").length;
    assert(elements.realValid.textContent.includes(valid+"/"+actual.pairs));
    for(const arm of ["A","B"]){
      const sum=rows.filter(r=>r.arm===arm).reduce((s,r)=>s+r.usage.input_tokens+r.usage.output_tokens,0);
      assert.equal(actual.totals[arm.toLowerCase()].total,sum);
    }
  }
  for (const [mode,comparison] of [["large","AD"],["previous","BD"],["shown","BC"],["hidden","BC"]]) {
    elements.realMode.value=mode;
    elements.realMode.onchange();
    const actual=await download();
    const rows=JSON.parse(readFileSync("docs/examples/ab/"+(mode==="shown"?"descriptions":"large")+".json","utf8"));
    assert.equal(actual.comparison,comparison);
    assert.deepEqual(actual.items.all.total,Array.from(comparison,arm=>rows.filter(r=>r.arm===arm)
      .reduce((n,r)=>n+r.usage.input_tokens+r.usage.output_tokens,0)));
    assert.equal(elements.largeRows.children.length,3);
    assert(!elements.largeResults.hidden && elements.results.hidden);
    assert(elements.repeatData.hidden);
  }
  elements.realMode.value="auto";
  elements.realMode.onchange();
  assert(elements.largeResults.hidden && !elements.results.hidden);
  elements.tryReal.click();
  assert.equal((await download()).totals.a.total,110);
  elements.tryDemo.click();
  const demo=await download();
  assert(demo.demo && demo.flags.includes("sensitive"));
  assert.equal(elements.pairs.children.length,4);
  assert.equal(elements.influence.children.length,4);
  languages[0].click();
  assert(elements.assessment.textContent.includes("задача"));
  elements.tryDemo.click();
  assert.equal((await download()).totals.a.total,110);
  elements.clearUsage.click();
  assert(elements.results.hidden && !elements.inA.value && !elements.modelB.value);
  const traceFile = id => new Blob([[
    {type:"thread.started", thread_id:"private-"+id},
    {type:"turn.started"},
    {type:"item.completed",item:{type:"mcp_tool_call",id:"0",server:"private-server",tool:"private-tool",status:"completed"}},
    {type:"turn.completed",usage:{input_tokens:15,output_tokens:3}}
  ].map(e=>JSON.stringify(e)).join("\n")]);
  await pick("A",traceFile("A"));
  await pick("B",traceFile("B"));
  enter("target","private-server/private-tool");
  assert(elements.activationA.disabled);
  assert.equal((await download()).rows[0].b.activation,"seen");
  await pick("B",new Blob(["private-bad-json"]));
  assert(elements.saveUsage.hidden && elements.results.hidden);
  assert(!elements.fileStatusB.textContent.includes("private-"));
  await pick("A",{size:20000000});
  assert(elements.fileStatusA.textContent.includes("16"));
  await pick("A",new Blob([new Uint8Array([0xff])]));
  assert(elements.fileStatusA.textContent.includes("UTF-8"));
  let release;
  const loading=pick("B",{size:1,arrayBuffer:()=>new Promise(resolve=>{release=resolve;})});
  elements.clearUsage.click();
  release(await traceFile("stale").arrayBuffer());
  await loading;
  assert(elements.results.hidden);
  const series=new Blob([JSON.stringify({format:"codex-fit/1",runs:[1,2].map(trial=>({
    trial,task:"private-task",usage:{input_tokens:10,output_tokens:2}
  }))})]);
  await pick("A",series);
  await pick("B",series);
  assert(elements.moreData.hidden);
  assert.equal((await download()).pairs,2);
  const repeated=(variant,totals)=>new Blob([JSON.stringify({format:"codex-fit/1",runs:totals.map((tokens,i)=>({
    task:"private-stability",trial:i+1,model:"private-model",version:"1",conditions:"private-source",
    effort:"low",quality:"pass",expected:"on",activation:variant?"seen":"not_seen",
    usage:{input_tokens:tokens,output_tokens:0}
  }))})]);
  await pick("A",repeated(false,[100,125]));
  await pick("B",repeated(true,[95,120]));
  const stabilityCells=elements.repeatTasks.children[0].children;
  assert.equal(stabilityCells[0].textContent,"#1");
  assert.equal(stabilityCells[1].textContent,"2/2");
  assert.equal(stabilityCells[2].textContent,"25%");
  assert.match(stabilityCells[5].textContent,/разброса/);
  assert.match(elements.acceptedTotals.children[2].children[1].textContent,/112,5/);
  languages[1].click();
  assert.match(elements.repeatTasks.children[0].children[5].textContent,/Within repeat/);
  assert.match(elements.acceptedTotals.children[2].children[1].textContent,/112\.5/);
  assert.equal((await download()).pairs,2);
  elements.stability.open=false;
  elements.stability.ontoggle();
  assert(elements.repeatData.hidden && !elements.repeatTasks.children.length);
  languages[0].click();
  elements.clearUsage.click();
  elements.goSetup.click();
  languages[1].click();
  assert.equal(elements.out.value,prompt);
  // The single-run report is independent of the prompt, A/B inputs and history.
  elements.welcomeDoctor.click();
  assert(!elements.doctorPage.hidden && elements.usage.hidden && elements.doctorResult.hidden);
  assert(elements.saveDoctor.disabled);
  const loadDoctor=file=>{
    elements.doctorFile.files=[file];
    return elements.doctorFile.onchange();
  };
  const exportDoctor=async()=>{
    assert(!elements.saveDoctor.disabled);
    elements.saveDoctor.click();
    assert.equal(saved.at(-1).name,"Codex-Fit-Doctor.json");
    const content=await saved.at(-1).blob.text();
    assert(!content.includes("private-"));
    return JSON.parse(content);
  };
  elements.demoDoctor.click();
  assert(!elements.doctorExample.hidden && !elements.doctorResult.hidden);
  const demoReport=await exportDoctor();
  assert.equal(demoReport.demo,true);
  assert.equal(demoReport.repeatedPolls,2);
  assert.equal(demoReport.recommendation,"wait");
  assert.match(elements.doctorFinding.textContent,/Status/);
  languages[0].click();
  assert.match(elements.doctorFinding.textContent,/статуса/);
  elements.demoDoctor.click();
  assert(elements.doctorExample.hidden && elements.doctorResult.hidden);
  const runFile=events=>new Blob([[
    {type:"thread.started",thread_id:"private-user"},
    {type:"turn.started"},
    ...events,
  ].map(e=>JSON.stringify(e)).join("\n")]);
  const cmd=(i,code=0)=>({type:"item.completed",item:{type:"command_execution",id:String(i),
    command:"cat private-file",aggregated_output:"private-output",status:"completed",exit_code:code}});
  const finished={type:"turn.completed",usage:{input_tokens:30,cached_input_tokens:20,output_tokens:5}};
  await loadDoctor(runFile([cmd(1),cmd(2),finished]));
  const myReport=await exportDoctor();
  assert(!myReport.demo && myReport.recommendation==="reads");
  assert.equal(myReport.values.total,35);
  assert.match(elements.doctorFinding.textContent,/чтение/);
  assert.equal(elements.doctorCounts.children[0].children[1].textContent,"1");
  elements.demoDoctor.click();
  elements.demoDoctor.click();
  assert.deepEqual(await exportDoctor(),myReport);
  await loadDoctor(runFile([cmd(1,1),finished]));
  assert.match(elements.doctorFinding.textContent,/код выхода/);
  await loadDoctor(runFile([cmd(1)]));
  assert.equal((await exportDoctor()).values.total,null);
  assert.match(elements.doctorStatus.textContent,/Неполный/);
  await loadDoctor(runFile([{type:"turn.failed",error:{message:"private-error"}}]));
  assert.match(elements.doctorFinding.textContent,/ошибкой/);
  assert.equal((await exportDoctor()).status,"failed");
  for(const file of [series,new Blob(["private-bad-json"]),new Blob([new Uint8Array([255])]),{size:20000000},
    {size:4,arrayBuffer:async()=>{throw new Error("private-path")}}]){
    await loadDoctor(file);
    assert(!elements.doctorError.hidden && elements.doctorResult.hidden && elements.saveDoctor.disabled);
    assert(!elements.doctorError.textContent.includes("private-"));
    assert.equal(elements.doctorCounts.children.length,0);
  }
  await loadDoctor(traceFile("valid"));
  assert(elements.doctorError.hidden);
  assert.equal((await exportDoctor()).values.total,18);
  let deliverDoctor;
  const lateDoctor=loadDoctor({size:1,arrayBuffer:()=>new Promise(resolve=>{deliverDoctor=resolve;})});
  assert.match(elements.doctorStatus.textContent,/Чтение/);
  elements.clearDoctor.click();
  deliverDoctor(await traceFile("stale").arrayBuffer());
  await lateDoctor;
  assert(elements.doctorResult.hidden && elements.saveDoctor.disabled);
  elements.demoDoctor.click();
  elements.clearDoctor.click();
  assert(elements.doctorExample.hidden && elements.doctorResult.hidden && !elements.pickDoctor.hidden);
  elements.goSetup.click();
  languages[1].click();
  assert.equal(elements.out.value,prompt);
// Private inventory and portable choices are intentionally separate.
  const fit=require("../tools/maintenance.cjs");
  const [before,after]=fit.demo();
  const upload=(key,data)=>{
    const field=elements["file"+key];
    field.files=[data instanceof Blob || data.arrayBuffer ? data : new Blob([typeof data==="string"?data:JSON.stringify(data)])];
    return field.onchange();
  };
  const labelsOf=n=>n.children.map(e=>e.textContent).join(" ");
  const go=tab=>elements["go"+tab].click();
  go("Settings");
  assert(elements.setup.hidden && elements.usage.hidden && elements.sharePage.hidden && !elements.settingsPage.hidden);
  elements.demoSettings.click();
  assert(!elements.diffView.hidden && elements.snapEntry.hidden);
  assert(labelsOf(elements.diffStats.children[2]).includes("1 of 2"));
  elements.demoSettings.click();
  assert(elements.diffView.hidden);
  await upload("Before",before);
  await upload("After",{...after,time:before.time});
  assert(!elements.orderNotice.hidden && elements.diffView.hidden);
  elements.confirmOrder.click();
  assert(!elements.diffView.hidden);
  await upload("After",{...after,time:before.time});
  assert(!elements.orderNotice.hidden && elements.diffView.hidden);
  await upload("After",after);
  assert(!elements.diffView.hidden);
  assert(labelsOf(elements.diffHints).includes("1, 4"));
  assert(labelsOf(elements.toolsDiff.children[0]).includes("git"));
  assert(labelsOf(elements.toolsDiff.children[1]).includes("fastsh"));
  await upload("Record",readFileSync("docs/examples/rollback/SHA256SUMS","utf8"));
  assert(labelsOf(elements.fileDiff.children[1]).includes("Both versions match"));
  await upload("After",{...after,files:{...after.files,"AGENTS.md":"0".repeat(64)}});
  assert(labelsOf(elements.diffHints).includes("Pause rollback"));
  elements.clearRecord.click();
  assert(!labelsOf(elements.diffHints).includes("Pause rollback"));
  await upload("After",{...after,location:"0".repeat(64)});
  assert(elements.diffView.hidden && !elements.settingsError.hidden);
  await upload("After","private-broken");
  assert(elements.diffView.hidden && !elements.statusAfter.textContent.includes("private-"));
  await upload("After",after);
  await upload("Record","private-record");
  assert(elements.diffView.hidden && !elements.statusRecord.textContent.includes("private"));
  elements.clearRecord.click();
  assert(!elements.diffView.hidden);
  let deliver;
  const late=upload("Before",{size:3,arrayBuffer:()=>new Promise(resolve=>{deliver=resolve;})});
  elements.resetSettings.click();
  deliver(await new Blob([JSON.stringify(before)]).arrayBuffer());
  await late;
  assert(elements.diffView.hidden && !elements.diffStats.children.length);
  assert.equal(elements.out.value,prompt);

  go("Share");
  const exports=new Set();
  for(const view of views)for(const option of choices)for(const style of ["short","steps"]){
    go("Setup");
    elements.customize.click();
    view.click();
    option.click();
    modes[2].click();
    go("Share");
    elements.answerStyle.value=style;
    elements.answerStyle.onchange();
    elements.savePrefs.click();
    const file=saved.at(-1),raw=await file.blob.text();
    assert.equal(file.name,"Codex-Fit-preferences.json");
    assert.equal(fit.readPreferences(raw).detail,style);
    assert(!raw.includes("confirm")&&!raw.includes("private-"));
    await upload("Prefs",file.blob);
    assert(elements.previewHeading.textContent.includes("match"));
    assert(elements.prefOut.value.includes(option.children[0].textContent));
    exports.add(raw);
  }
  assert.equal(exports.size,24);
  const localPrompt=elements.out.value;
  assert(localPrompt.includes("## 5."));
  const shared=readFileSync("docs/examples/preferences.json","utf8");
  for(const lang of languages)for(const target of ["global","project","both"]){
    lang.click();
    elements.localScope.value=target;
    elements.localScope.onchange();
    await upload("Prefs",shared);
    const first=elements.prefOut.value;
    assert(!elements.prefsPreview.hidden&&elements.settingsPage.hidden);
    assert(first.includes(limits[lang.dataset.lang][target]));
    assert(first.includes(lang.dataset.lang==="en"?"Recheck this computer":"Заново проверь этот компьютер"));
    checkReport(first);
    await upload("Prefs",shared);
    assert.equal(elements.prefOut.value,first);
    await elements.copyPrefs.click();
    assert.equal(clipboard,first);
  }
  assert.equal(elements.out.value,localPrompt);
  await upload("Prefs",{...JSON.parse(shared),trust:"private-permission"});
  assert(elements.prefsPreview.hidden && !elements.prefsError.hidden && !elements.prefOut.value);
  const prevClipboard=clipboard;
  await elements.copyPrefs.click();
  assert.equal(clipboard,prevClipboard);
  await upload("Prefs",before);
  assert(elements.prefsPreview.hidden);
  await upload("Prefs",new Blob(["x".repeat(1025)]));
  assert(elements.prefsPreview.hidden&&!elements.prefsError.hidden);
  const delayed=upload("Prefs",{size:123,arrayBuffer:()=>new Promise(resolve=>{deliver=resolve;})});
  elements.discardPrefs.click();
  deliver(await new Blob([shared]).arrayBuffer());
  await delayed;
  assert(elements.prefsPreview.hidden&&!elements.prefOut.value);
  elements.demoPrefs.click();
  assert(elements.prefOut.value.includes("Logs and data"));
  elements.keepLocal.click();
  assert(!elements.quickStart.hidden && elements.sharePage.hidden);
  assert.equal(elements.out.value,localPrompt);
  assert.equal(elements.prefOut.value,"");
  elements.goHome.click();
  assert(elements.recipesHome.hidden && elements.toolTabs.hidden);
  assert(!elements.welcomeOut.value.includes("fit-private-task"));
  const write=navigator.clipboard.writeText;
  let finish;
  navigator.clipboard.writeText=()=>new Promise(resolve=>{finish=resolve;});
  const copying=elements.welcomeCopy.click();
  elements.openRecipes.click();
  finish();
  await copying;
  assert.equal(elements.welcomeStatus.textContent,"");
  navigator.clipboard.writeText=write;
  navigator.clipboard = null;
  elements.goHome.click();
  await elements.welcomeCopy.click();
  assert(elements.welcomeReview.open && elements.welcomeOut.selected);
  assert.match(elements.welcomeStatus.textContent,/Ctrl\+C/);
  elements.goRecipes.click();
  await elements.recipeCopy.click();
  assert(elements.recipeReview.open && elements.recipeOut.selected);
  assert.match(elements.recipeStatus.textContent,/Ctrl\+C/);
  elements.goSetup.click();
  await elements.quickCopy.click();
  assert(elements.qReview.open && elements.qOut.selected);
  assert.match(elements.copyStatus.textContent,/Ctrl\+C/);
  assert(!elements.qOut.value.includes("## 4."));
  elements.customize.click();
  assert.equal(elements.out.value,elements.qOut.value);
  await elements.copy.click();
  assert(elements.review.open);
  assert(elements.out.selected);
  assert.match(elements.status.textContent, /Ctrl\+C/);
  console.log(total+" small recipe plans, Game Development, full catalog, 72 quick reports, 216/216 prompts, both languages, 24 portable choices, snapshots, comparisons, Doctor, rollback warnings and import checks passed. DOM and clipboard mocked.");
})().catch(err => { console.error(err); process.exit(1); });
