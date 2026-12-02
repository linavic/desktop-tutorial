const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1950}});
await p.goto('file://'+process.cwd()+'/carousel.html');await p.waitForTimeout(1500);
for(let i=1;i<=5;i++){await (await p.$('#s'+i)).screenshot({path:`s916-${i}.png`})}
await b.close()})()
