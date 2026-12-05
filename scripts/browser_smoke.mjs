import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { resolve, extname, sep } from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root=resolve('_site');
const mime={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.mjs':'application/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.wasm':'application/wasm','.gz':'application/gzip'};
const server=createServer(async(req,res)=>{try{const path=decodeURIComponent(new URL(req.url,'http://localhost').pathname).replace(/^\/seafarer-ai\//,'');const file=resolve(root,path||'index.html');if(!file.startsWith(root+sep))throw Error('path');const body=await readFile(file);res.writeHead(200,{'Content-Type':mime[extname(file)]||'application/octet-stream','Cache-Control':'no-store'});res.end(body)}catch{res.writeHead(404);res.end('Not found')}});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
let browser;
try{
 browser=await chromium.launch({headless:true});
 const context=await browser.newContext({viewport:{width:390,height:844},locale:'ru-RU',acceptDownloads:true});
 const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
 const url='http://127.0.0.1:'+server.address().port+'/seafarer-ai/';
 await page.goto(url);await page.locator('#tiles button').first().waitFor();
 const sections=['search','cv','crewing','docs','cab','english','ai','translator','safety','calc','library','exams','help'];
 assert.equal(await page.locator('#tiles button').count(),sections.length);
 for(const id of sections){await page.locator('#tiles [data-destination="'+id+'"]').click();assert.equal(await page.locator('#'+id).isVisible(),true,id);await page.locator('#'+id+' > .back').click();assert.equal(await page.locator('#home').isVisible(),true);}
 await page.locator('#lang').click();assert.equal(await page.locator('html').getAttribute('lang'),'en');assert.equal(await page.locator('#tiles button').count(),13);await page.locator('#lang').click();
 await page.locator('#font').click();assert.equal(await page.locator('#font').getAttribute('aria-pressed'),'true');await page.locator('#font').click();
 await page.locator('#theme').click();assert.equal(await page.locator('body').evaluate(x=>x.classList.contains('dark')),true);await page.locator('#theme').click();
 await page.locator('#tiles [data-destination="cab"]').click();
 await page.locator('#calPersist').check();await page.locator('#calEditor summary').click();await page.locator('#calName').fill('Offline smoke test');
 const date=await page.locator('#calStart').inputValue();assert.match(date,/^\d{4}-\d{2}-\d{2}$/);
 await page.locator('#calForm button[type=submit]').click();assert.match(await page.locator('#calDayEvents').innerText(),/Offline smoke test/);
 await page.waitForFunction(()=>!!navigator.serviceWorker.controller,{},{timeout:90000});
 await context.setOffline(true);await page.reload({waitUntil:'domcontentloaded'});await page.locator('#tiles button').first().waitFor();await page.locator('#tiles [data-destination="cab"]').click();assert.match(await page.locator('#calDayEvents').innerText(),/Offline smoke test/);
 await page.locator('#cab > .back').click();await page.locator('#tiles [data-destination="search"]').click();assert.equal(await page.locator('#results article').count(),0);
 assert.deepEqual(errors,[],'uncaught browser errors');
 console.log('Browser smoke: 13 sections, RU/EN, font, theme, calendar persistence, offline reload and vacancy suppression passed');
 await context.close();
}finally{if(browser)await browser.close();await new Promise(r=>server.close(r))}
