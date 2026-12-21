const {readFileSync} = require("node:fs");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const html = readFileSync("Codex-Fit.html", "utf8");
const guide = readFileSync("START.md", "utf8");
const code = html.split("<script>")[1].split("</script>")[0];
const elements = {}, saved = [], nodes = [];
let clipboard = "", revoked = 0;

function node(tag = "span") {
  const item = {
    tag, children: [], dataset: {}, open: false,
    append(...args) { this.children.push(...args); },
    replaceChildren(...args) { this.children = [...args]; },
    setAttribute(k,v) { this[k] = v; },
    select() { this.selected = true; },
    focus() {},
    click() {
      if (this.onclick) return this.onclick();
      if (this.href) saved.push({blob: this.href, name: this.download});
    },
    remove() {}
  };
  nodes.push(item);
  return item;
}

// Use the actual IDs and static button options in the HTML.
for (const [,id] of html.matchAll(/\bid="([^"]+)"/g)) elements[id] = node();
for (const [,group,value] of html.matchAll(/<button class="(scope|mode)" data-\1="([^"]+)"/g)) {
  const b = node("button");
  b.className = group;
  b.dataset[group] = value;
}
const document = {
  getElementById(id) { return elements[id]; },
  createElement: node,
  querySelectorAll(q) { return nodes.filter(n => n.className === q.slice(1)); },
  body: node(), execCommand() { return false; }
};
const navigator = {clipboard: {async writeText(txt) { clipboard = txt; }}};
vm.runInNewContext(code, {
  document, navigator, Blob,
  URL: {createObjectURL(blob) { return blob; }, revokeObjectURL() { revoked++; }},
  setTimeout(f) { f(); }
});

(async () => {
  const choices = elements.choices.children;
  const scopes = document.querySelectorAll(".scope");
  const modes = document.querySelectorAll(".mode");
  const labels = {global:"Глобально", project:"Только этот проект", both:"Оба"};
  const limits = {global:"Не просматривай папки проектов", project:"Не меняй мой профиль Codex",
                  both:"два отдельных списка"};
  assert.equal(choices.length, 6);
  assert.deepEqual(scopes.map(b => b.dataset.scope), Object.keys(labels));
  assert.deepEqual(modes.map(b => b.dataset.mode), ["confirm","read"]);
  assert.match(elements.out.value.split("\n")[0], /Режим «Глобально»/);
  const variants = new Set();
  for (const scope of scopes) for (const option of choices) for (const mode of modes) {
    option.click();
    mode.click();
    scope.click();
    const key = scope.dataset.scope;
    const read = mode.dataset.mode === "read";
    const result = elements.out.value;
    const intro = result.split("\n# Codex Fit")[0];
    assert(intro.startsWith("Помоги мне настроить Codex. Режим «" + labels[key] + "»."));
    assert.equal(intro.includes("Только отчёт. Ничего не меняй."), read);
    assert.equal(intro.includes("примени только выбранные пункты"), !read);
    assert.equal(intro.includes("без их запуска"), read);
    assert(intro.includes(limits[key]));
    for (const other of Object.keys(labels)) {
      if (other !== key) assert(!intro.includes(limits[other]));
    }
    assert(intro.includes(option.children[0].textContent));
    assert(result.endsWith(guide));
    for (const group of [choices,scopes,modes]) {
      assert.equal(group.filter(b => b["aria-pressed"] === "true").length, 1);
    }
    assert.equal(elements.preview.children.length, 3);
    await elements.copy.click();
    assert.equal(clipboard, result);
    elements.save.click();
    assert.equal(await saved.at(-1).blob.text(), result);
    assert.equal(saved.at(-1).name, "Codex-Fit-" + key + (read ? "-report" : "") + ".md");
    variants.add(result);
  }
  assert.equal(variants.size, 36);
  assert.equal(revoked, 36);
  navigator.clipboard = null;
  await elements.copy.click();
  assert(elements.review.open);
  assert(elements.out.selected);
  console.log("36/36 distinct prompts. Export, copy and fallback passed. DOM and clipboard mocked.");
})().catch(err => { console.error(err); process.exit(1); });
