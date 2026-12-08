// html-frame-kit · capture_blob_audio.js — سحب ملف صوت تولّد في موقع TTS (زي أدوات الفويس العربي في المتصفح)
// لما الموقع بيشغّل الصوت من blob ومفيش زرار تحميل. شغّله في الصفحة بـ javascript_tool:
// 1) قبل التوليد: ركّب الهوك
window.__blobs=window.__blobs||[];if(!window.__hook){window.__hook=1;const o=URL.createObjectURL;URL.createObjectURL=function(b){try{window.__blobs.push(b)}catch(e){}return o.apply(this,arguments)}}
// 2) بعد التوليد: حوّل آخر blob لـ base64 واحفظه في الصفحة
// const b=window.__blobs.at(-1);const u=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=0x8000)s+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000));window.__b64=btoa(s);window.__b64.length
// 3) اسحبه على أجزاء 240000 حرف ('CHUNK00:'+window.__b64.slice(0,240000) ...) وجمّعها بالترتيب وفك الـ base64 في الشيل.
// ملحوظة: جرّب الأول زرار تحميل الموقع نفسه لو فولدر التحميل متوصل؛ ده البديل بس.
