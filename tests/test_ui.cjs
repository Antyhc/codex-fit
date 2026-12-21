const {readFileSync}=require("fs"), assert=require("node:assert/strict"),vm=require("node:vm");
const code=readFileSync("Codex-Fit.html","utf8").split("<script>")[1].split("</script>")[0];
const elements={}, modes=[],buttons=[], saved=[], nodes=[];
let clipboard='',revoked=0;
function node(tag='span'){
 const object={tag,children:[],dataset:{},open:false,append(...args){this.children.push(...args)},replaceChildren(...args){this.children=[...args]},setAttribute(k,v){this[k]=v},select(){this.selected=true},focus(){},click(){if(this.onclick)return this.onclick();if(this.href)saved.push(this.href)},remove(){}};
 nodes.push(object);return object;
}
for(const mode of ['confirm','read']){const o=node();o.dataset.mode=mode;o.className='mode';modes.push(o)}
const document={getElementById(id){return elements[id]??=node()},createElement:node,querySelectorAll(q){return nodes.filter(n=>n.className==q.slice(1))},body:node(),execCommand(){return false}};
const navigator={clipboard:{async writeText(txt){clipboard=txt}}};
const context={document,navigator,Blob,URL:{createObjectURL(blob){return blob},revokeObjectURL(){revoked++}},setTimeout(f){f()}};
vm.runInNewContext(code,context);
(async()=>{
 assert.equal(elements.choices.children.length,6);
 const choices=elements.choices.children;
 for(let option of choices)for(let mode of modes){
 option.click();mode.click();
 const result=elements.out.value;
 assert.equal(result.includes('только отчёт') && result.split('\n')[0].includes('только отчёт'),mode.dataset.mode==='read');
 assert(result.includes(option.children[0].textContent));assert(result.endsWith(readFileSync('START.md','utf8')));
 assert.equal(choices.filter(b=>b['aria-pressed']==='true').length,1);
 assert.equal(elements.preview.children.length,3);
 await elements.copy.click();assert.equal(clipboard,result);
 elements.save.click();assert.equal(await saved.at(-1).text(),result);
 }
 assert.equal(revoked,12);navigator.clipboard=null;await elements.copy.click();
 assert(elements.review.open);assert(elements.out.selected);
 console.log('12/12 prompt variants + export + copy + fallback passed. DOM and clipboard mocked.');
})().catch(err=>{console.error(err);process.exit(1)});
