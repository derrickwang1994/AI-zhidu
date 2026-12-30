const fs=require('fs');
const html=fs.readFileSync('E:/PMwork-wjh/svn/项目原型新版html文件/契约锁制度AI演示demo/index.html','utf8');
const m=html.match(/icons=(\{.*?\})\n/s);
// safer: find start and eval balanced via new Function on prefix
const start=html.indexOf('icons={');
let depth=0,end=-1,str=false,esc=false;
for(let i=start+6;i<html.length;i++){const c=html[i];if(str){if(esc)esc=false;else if(c==='\\')esc=true;else if(c==='"')str=false;continue;}if(c==='"'){str=true;continue;}if(c==='{')depth++;else if(c==='}'){depth--;if(depth===0){end=i;break;}}}
const code=html.slice(start,end+1);
const obj=new Function(code+';return icons;')();
console.log(Object.keys(obj).join(', '));
