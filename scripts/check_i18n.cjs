// No extra dependencies: use the project's pinned TypeScript compiler.
const ts=require('../frontend/node_modules/typescript');
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const path=require('path'),root=path.resolve(__dirname,'..');
const dictionary=JSON.parse(fs.readFileSync(path.join(root,'frontend/src/en.json'),'utf8'));
let stored='vi';const doc={documentElement:{lang:''}};
const context={exports:{},require:name=>name==='./en.json'?dictionary:name==='react'?{useSyncExternalStore:(_,get)=>get()}: {},document:doc,window:{addEventListener(){}},localStorage:{getItem:()=>stored,setItem:(_,value)=>{stored=value}}};
vm.runInNewContext(ts.transpileModule(fs.readFileSync(path.join(root,'frontend/src/i18n.tsx'),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX,esModuleInterop:true}}).outputText,context);
const {t,setLanguage}=context.exports;
assert.equal(t('Khám phá'),'Khám phá');setLanguage('en');
assert.equal(doc.documentElement.lang,'en');assert.equal(stored,'en');
assert.equal(t('Khám phá'),'Discover');
assert.equal(t('Đã lưu Team Fortress 2.'),'Saved Team Fortress 2.');
assert.equal(t('Đã lưu Game $&.'),'Saved Game $&.');
assert.equal(t('Có đặc điểm chung: action, co-op'),'Shared features: action, co-op');
assert.equal(t('Email hoặc mật khẩu không đúng.'),'Incorrect email or password.');
assert.equal(t('Từ 3 game bạn yêu thích, đây là những gợi ý để khám phá tiếp.'),'Based on 3 of your favorite games, here are your next discoveries.');
setLanguage('vi');assert.equal(t('Khám phá'),'Khám phá');
context.localStorage.setItem=()=>{throw Error('Storage denied')};setLanguage('en');assert.equal(t('Khám phá'),'Discover');
let checked=0;
for(const name of fs.readdirSync(path.join(root,'frontend/src')).filter(name=>name.endsWith('.tsx'))){
 const source=ts.createSourceFile(name,fs.readFileSync(path.join(root,'frontend/src',name),'utf8'),99,true,4);
 function visit(node){if(ts.isCallExpression(node)&&node.expression.getText(source)==='t'&&ts.isStringLiteral(node.arguments[0])){assert.ok(dictionary[node.arguments[0].text.trim()],node.arguments[0].text);checked++}ts.forEachChild(node,visit)}visit(source);
}
console.log(JSON.stringify({status:'passed',staticTranslationCalls:checked,checks:['language persistence','document lang','switch back','storage denied','dynamic notices','explanations','API error','support count','static key coverage']}));
