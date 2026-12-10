// Client version of the retail page as one image, with no commission. Serve site/ on port 8765 first, then: node marketing/tools/sierra_retail_client_shot.js "<out.jpg>"
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1280,height:900},deviceScaleFactor:2,colorScheme:'light'});
await p.goto('http://localhost:8765/sam-jabr-retail/');await p.waitForTimeout(1500);
await p.evaluate(()=>{const bv=document.querySelector('#bandv');bv.textContent=bv.textContent.replace(' · 7% commission','');
 const t=document.querySelector('.tile.hot');t.querySelector('b').textContent='AED 250–350';t.querySelector('span').textContent='Rent per sq ft a year';
 document.querySelector('.hint').textContent='All on the ground floor, facing the main road, with parking at the front.';
 if(document.body.innerText.match(/commission/i))throw new Error('commission still shown')});
await p.screenshot({path:process.argv[2],fullPage:true,type:'jpeg',quality:92});await b.close()})();
