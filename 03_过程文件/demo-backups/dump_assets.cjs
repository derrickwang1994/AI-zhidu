const fs=require('fs');
const html=fs.readFileSync('E:/PMwork-wjh/svn/项目原型新版html文件/契约锁制度AI演示demo/index.html','utf8');
const line=html.split('\n').find(l=>l.startsWith('const [oldStyle,monitorMarkup,modalMarkup]='));
const arr=new Function(line+';return [oldStyle,monitorMarkup,modalMarkup];')();
fs.writeFileSync('ref_oldStyle.css',arr[0]);
fs.writeFileSync('ref_monitorMarkup.html',arr[1]);
fs.writeFileSync('ref_modalMarkup.html',arr[2]);
console.log(arr.map(x=>x.length));
