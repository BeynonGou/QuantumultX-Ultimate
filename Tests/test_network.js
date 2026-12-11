// Run only synthetic requests; no real internet or QX runtime access.
const vm = require('node:vm');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const script = fs.readFileSync('Scripts/NetworkCheck.js','utf8');
async function test(fails) {
  let calls=0, notice, completed=0;
  await new Promise((resolve,reject) => {
    const timer=setTimeout(()=>reject(Error('timeout')),1500);
    vm.runInNewContext(script,{
      $task:{fetch(req){calls++; assert.equal(req.opts['auto-cookie'],false); return fails?Promise.reject(Error('mock network')):Promise.resolve({statusCode:204});}},
      $notify(...a){notice=a;},
      $done(){completed++;clearTimeout(timer);resolve();}
    });
  });
  assert.equal(calls,2);assert.equal(completed,1);
  assert.ok(notice[2].includes(fails?'request failed':'HTTP 204'));
}
(async()=>{await test(false);await test(true);console.log('PASS: 2 synthetic task scenarios');})().catch(e=>{console.error(e);process.exitCode=1;});
