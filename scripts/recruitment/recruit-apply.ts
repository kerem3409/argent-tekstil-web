// Supabase Edge Function, deploy as recruit-apply with JWT verification disabled.
// The public endpoint has mandatory Turnstile verification; no anonymous DB access.
const origins = new Set(["https://argenttekstil.com","https://www.argenttekstil.com"]);
const positions=["Dikim / Makineci","Kesimhane","Nakış ve Baskı","Kalite Kontrol","Ütü ve Paketleme","Genel Üretim Personeli"];
const experience=["Deneyimim yok","1 yıldan az","1–3 yıl","3–5 yıl","5 yıl ve üzeri"];
const availability=["Hemen","1 hafta içerisinde","15 gün içerisinde","1 ay içerisinde","Diğer"];
const machines=["Düz dikiş","Overlok","Reçme","İlik / Düğme","Diğer"];
const env=(name:string)=>Deno.env.get(name)||"";
Deno.serve(async(req)=>{
 const origin=req.headers.get("origin")||"";
 const cors={"Access-Control-Allow-Origin":origins.has(origin)?origin:"https://argenttekstil.com","Access-Control-Allow-Methods":"POST, OPTIONS","Access-Control-Allow-Headers":"content-type, apikey","Vary":"Origin","Cache-Control":"no-store","Content-Type":"application/json"};
 const reply=(status:number,body:object)=>new Response(JSON.stringify(body),{status,headers:cors});
 if(!origins.has(origin))return reply(403,{ok:false});
 if(req.method==="OPTIONS")return new Response(null,{status:204,headers:cors});
 if(req.method!=="POST")return reply(405,{ok:false});
 if(env("RECRUIT_ENABLED")!=="true"||!env("TURNSTILE_SECRET")||!env("RECRUIT_NOTICE_VERSION")||!env("RESEND_API_KEY")||!env("RECRUIT_MAIL_FROM")||!env("RECRUIT_MAIL_TO"))return reply(503,{ok:false});
 try{
  const text=await req.text();
  if(text.length>9000)return reply(413,{ok:false});
  const d=JSON.parse(text);
  const clean=(v:unknown,max:number)=>typeof v==="string"&&v.trim().length<=max?v.trim():null;
  const full_name=clean(d.full_name,100),phone=clean(d.phone,25)?.replace(/[\s().-]/g,""),location=clean(d.location,120),notes=clean(d.notes??"",600);
  const selected=Array.isArray(d.positions)?d.positions:[];
  if(!selected.length||selected.length>6||new Set(selected).size!==selected.length||!selected.every((p:unknown)=>typeof p==="string"&&positions.includes(p)))return reply(400,{ok:false});
  const primary=selected.includes("Dikim / Makineci")?"Dikim / Makineci":selected[0];
  const details=d.role_details;
  if(!details||typeof details!=="object"||Array.isArray(details)||Object.keys(details).length!==selected.length||!Object.entries(details).every(([p,v])=>selected.includes(p)&&typeof v==="string"&&v.trim().length<=350))return reply(400,{ok:false});
  if(!full_name||full_name.length<2||!phone||!/^\+?\d{10,15}$/.test(phone)||!location||location.length<2||notes===null||!experience.includes(d.experience)||!availability.includes(d.availability)||!["","Evet","Hayır",null].includes(d.employment)||d.notice!==true||d.website||!Array.isArray(d.machines)||d.machines.length>5||!d.machines.every((x:string)=>machines.includes(x))||(!selected.includes("Dikim / Makineci")&&d.machines.length)||typeof d.request_id!=="string"||!/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(d.request_id)||typeof d.captcha!=="string"||d.captcha.length>2048)return reply(400,{ok:false});
  const captcha=await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify",{method:"POST",body:new URLSearchParams({secret:env("TURNSTILE_SECRET"),response:d.captcha})});
  const result=await captcha.json();
  if(!result.success||!["argenttekstil.com","www.argenttekstil.com"].includes(result.hostname))return reply(400,{ok:false});
  const key=env("SUPABASE_SERVICE_ROLE_KEY"),db=env("SUPABASE_URL")+"/rest/v1/job_applications";
  const headers={apikey:key,Authorization:"Bearer "+key,"Content-Type":"application/json"};
  const inserted=await fetch(db+"?on_conflict=request_id&select=id",{method:"POST",headers:{...headers,Prefer:"resolution=ignore-duplicates,return=representation"},body:JSON.stringify({request_id:d.request_id,full_name,phone,location,position:primary,positions:selected,role_details:details,experience:d.experience,employment:d.employment||null,availability:d.availability,machines:[...new Set(d.machines)],notes,notice_version:env("RECRUIT_NOTICE_VERSION")})});
  if(!inserted.ok)return reply(503,{ok:false});
  const rows=await inserted.json();
  if(rows.length){
   let mailOk=false;
   try{
    const mail=await fetch("https://api.resend.com/emails",{method:"POST",headers:{Authorization:"Bearer "+env("RESEND_API_KEY"),"Content-Type":"application/json","Idempotency-Key":"recruit-"+rows[0].id},body:JSON.stringify({from:env("RECRUIT_MAIL_FROM"),to:[env("RECRUIT_MAIL_TO")],subject:"Argent Tekstil: Yeni iş başvurusu",text:"Yeni bir başvuru kaydedildi. Yetkili yönetim panelinde inceleyebilirsiniz: https://argenttekstil.com/is-basvurusu-yonetim.html"})});
    mailOk=mail.ok;
   }catch{/* Application stays persisted; notification state records the error. */}
   try{await fetch(db+"?id=eq."+rows[0].id,{method:"PATCH",headers,body:JSON.stringify({notification_state:mailOk?"sent":"failed"})})}catch{/* pending can be reviewed by administrator */}
  }
  return reply(200,{ok:true});
 }catch{return reply(503,{ok:false})}
});