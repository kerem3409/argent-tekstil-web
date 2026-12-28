'use strict';
const form=document.getElementById('apply-form');
if(form){
 const choices=[...form.querySelectorAll('[data-target]')];
 const sync=()=>{for(const c of choices){const group=document.getElementById(c.dataset.target);group.hidden=!c.checked;group.querySelector('textarea').disabled=!c.checked;}choices[0].setCustomValidity(choices.some(c=>c.checked)?'':'En az bir pozisyon seçin.');};
 choices.forEach(c=>c.addEventListener('change',sync));sync();
 form.addEventListener('submit',()=>{if(form.checkValidity())form.querySelector('button').disabled=true;});
}
document.getElementById('purge-form')?.addEventListener('submit',e=>{if(!confirm('90 günü dolmuş olumsuz kayıtlar kalıcı olarak silinecek. Onaylıyor musunuz?'))e.preventDefault();});
