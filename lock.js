#!/usr/bin/env node
// Lock a Stitchy project file with a passphrase so it can sit on the public site.
// usage: node lock.js in.stitchy.json out.enc "passphrase"
// format: base64( salt[16] + iv[12] + AES-GCM ciphertext ), key = PBKDF2-SHA256(passphrase, salt, 200000)
const fs=require('fs');const {webcrypto:wc}=require('crypto');
(async()=>{const [inp,out,pass]=process.argv.slice(2);if(!inp||!out||!pass){console.error('usage: node lock.js in.json out.enc passphrase');process.exit(1)}
  const data=new TextEncoder().encode(fs.readFileSync(inp,'utf8'));const salt=wc.getRandomValues(new Uint8Array(16)),iv=wc.getRandomValues(new Uint8Array(12));
  const km=await wc.subtle.importKey('raw',new TextEncoder().encode(pass),'PBKDF2',false,['deriveKey']);
  const key=await wc.subtle.deriveKey({name:'PBKDF2',salt,iterations:200000,hash:'SHA-256'},km,{name:'AES-GCM',length:256},false,['encrypt']);
  const ct=new Uint8Array(await wc.subtle.encrypt({name:'AES-GCM',iv},key,data));
  const all=new Uint8Array(28+ct.length);all.set(salt,0);all.set(iv,16);all.set(ct,28);
  fs.writeFileSync(out,Buffer.from(all).toString('base64'));console.log('wrote',out,Math.round(all.length/1024)+' KB')})();
