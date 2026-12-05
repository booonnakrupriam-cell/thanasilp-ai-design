// Deploy as Apps Script web app, execute as owner. Private Drive folder.
// Script properties: BRIDGE_SECRET (random >=32 chars), BRIDGE_FOLDER_ID (private folder).
const LIMIT=8*1024*1024, TTL=30*60*1000;
function out(x){return ContentService.createTextOutput(JSON.stringify(x)).setMimeType(ContentService.MimeType.JSON);}
function cleanup(){
  const p=PropertiesService.getScriptProperties(), now=Date.now(), all=p.getProperties();
  Object.keys(all).filter(k=>k.startsWith('job_')).forEach(k=>{
    try {const j=JSON.parse(all[k]);if(j.exp<=now){if(j.file)DriveApp.getFileById(j.file).setTrashed(true);p.deleteProperty(k);}}catch(e){}
  });
}
function doPost(e){
  try{
    const p=PropertiesService.getScriptProperties(), secret=p.getProperty('BRIDGE_SECRET'), folder=p.getProperty('BRIDGE_FOLDER_ID');
    if(!secret || secret.length<32 || !folder)return out({ok:false,error:'not_configured'});
    const x=JSON.parse(e.postData.contents||'{}'), token=String(x.job||'');
    if(!/^[a-f0-9]{64}$/.test(token))return out({ok:false,error:'invalid_job'});
    const k='job_'+token, op=x.operation||'upload';
    const lock=LockService.getScriptLock();if(!lock.tryLock(5000))return out({ok:false,error:'busy'});
    try{
      cleanup();
      let j=JSON.parse(p.getProperty(k)||'null');
      if(op==='register'){
        if(x.secret!==secret)return out({ok:false,error:'unauthorized'});
        if(j)return out({ok:false,error:'already_exists'});
        if(Object.keys(p.getProperties()).filter(s=>s.startsWith('job_')).length>=30)return out({ok:false,error:'too_many_jobs'});
        p.setProperty(k,JSON.stringify({exp:Date.now()+TTL}));
        return out({ok:true});
      }
      if(!j||j.exp<=Date.now())return out({ok:false,error:'expired_or_unknown'});
      if(op==='retrieve'){
        if(x.secret!==secret)return out({ok:false,error:'unauthorized'});
        if(!j.file)return out({ok:true,ready:false});
        const f=DriveApp.getFileById(j.file), bytes=f.getBlob().getBytes();
        // Keep until expiry so transient network errors can be retried.
        return out({ok:true,ready:true,base64:Utilities.base64Encode(bytes)});
      }
      if(op!=='upload'||j.file)return out({ok:false,error:'invalid_or_already_received'});
      const refs=x.openaiFileIdRefs;
      if(!Array.isArray(refs)||refs.length!==1)return out({ok:false,error:'one_image_required'});
      const ref=refs[0], url=String(ref.download_link||'');
      if(!/^https:\/\/(files\.oaiusercontent\.com|files\.openai\.com)\//i.test(url))return out({ok:false,error:'untrusted_file_host'});
      const mime=String(ref.mime_type||'').toLowerCase();
      if(!['image/png','image/jpeg','image/webp'].includes(mime))return out({ok:false,error:'invalid_image_type'});
      const r=UrlFetchApp.fetch(url,{followRedirects:false,muteHttpExceptions:true});
      if(r.getResponseCode()!==200)return out({ok:false,error:'download_failed'});
      const bytes=r.getContent();if(!bytes.length||bytes.length>LIMIT)return out({ok:false,error:'image_too_large'});
      const b=i=>bytes[i]&255;
      const png=bytes.length>=8&&b(0)===137&&b(1)===80&&b(2)===78&&b(3)===71;
      const jpg=bytes.length>=3&&b(0)===255&&b(1)===216&&b(2)===255;
      const webp=bytes.length>=12&&b(0)===82&&b(1)===73&&b(2)===70&&b(3)===70&&b(8)===87&&b(9)===69&&b(10)===66&&b(11)===80;
      if(!((mime==='image/png'&&png)||(mime==='image/jpeg'&&jpg)||(mime==='image/webp'&&webp)))return out({ok:false,error:'invalid_image_bytes'});
      const f=DriveApp.getFolderById(folder).createFile(Utilities.newBlob(bytes,mime,'thanasilp_'+token.slice(0,12)));
      j.file=f.getId();p.setProperty(k,JSON.stringify(j));return out({ok:true,message:'Image received by Thanasilp website'});
    }finally{lock.releaseLock();}
  }catch(e){return out({ok:false,error:'bridge_error'});}
}
// Install a time-based cleanup trigger (every 15 minutes) in the Apps Script editor.
