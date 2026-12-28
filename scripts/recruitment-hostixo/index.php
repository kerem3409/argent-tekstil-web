<?php
declare(strict_types=1);
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: no-referrer');
header('Cache-Control: no-store, private');
header("Content-Security-Policy: default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
header('X-Robots-Tag: noindex, nofollow');
ini_set('display_errors','0');
if (($_SERVER['HTTPS'] ?? '') !== 'on' && ($_SERVER['HTTPS'] ?? '') !== '1') {http_response_code(403);exit('HTTPS gerekli.');}
header('Strict-Transport-Security: max-age=31536000');
session_set_cookie_params(['lifetime'=>0,'path'=>'/','secure'=>true,'httponly'=>true,'samesite'=>'Strict']);
ini_set('session.use_strict_mode','1');
session_start();
$configFile=dirname((string)$_SERVER['DOCUMENT_ROOT']).'/argent-private/config.php';
if (!is_file($configFile)) {http_response_code(503);exit('Kurulum tamamlanmadı.');}
$c=require $configFile;
if (empty($c['enabled']) && empty($c['test_mode'])) {http_response_code(503);exit('Başvuru sistemi hazırlanmaktadır.');}
$test=!empty($c['test_mode']);
if (str_contains((string)$c['notice_text'],'REPLACE') || strlen((string)$c['rate_secret'])<64 || empty($c['admin_password_hash'])) {http_response_code(503);exit('Kurulum tamamlanmadı.');}
try {$db=new PDO($c['dsn'],$c['db_user'],$c['db_password'],[PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION,PDO::ATTR_EMULATE_PREPARES=>false,PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC]);} catch(Throwable $e){http_response_code(503);exit('Geçici olarak hizmet verilemiyor.');}
function h($v):string{return htmlspecialchars((string)$v,ENT_QUOTES|ENT_SUBSTITUTE,'UTF-8');}
function fail(string $m,int $code=400):never{http_response_code($code);exit($m);}
function redirect(string $to):never{header('Location: '.$to, true,303);exit;}
function val(string $key,int $max):string{$v=$_POST[$key]??'';if(!is_string($v))fail('Geçersiz veri.');$v=trim($v);if(mb_strlen($v)>$max)fail('Alan uzunluğu geçersiz.');return $v;}
function validCsrf():void{if(!is_string($_POST['csrf']??null)||!hash_equals($_SESSION['csrf']??'',$_POST['csrf']))fail('Oturum geçersiz. Sayfayı yenileyin.',403);}
function limit(PDO $db,array $c,string $key,int $max,int $minutes):void{
 $bucket=hash_hmac('sha256',$key.'|'.($_SERVER['REMOTE_ADDR']??'unknown'),$c['rate_secret']);
 $db->prepare('DELETE FROM access_limits WHERE expires_at < UTC_TIMESTAMP()')->execute();
 $q=$db->prepare('INSERT INTO access_limits(bucket,attempts,expires_at) VALUES(?,1,DATE_ADD(UTC_TIMESTAMP(),INTERVAL ? MINUTE)) ON DUPLICATE KEY UPDATE attempts=attempts+1');
 $q->execute([$bucket,$minutes]);$q=$db->prepare('SELECT attempts FROM access_limits WHERE bucket=?');$q->execute([$bucket]);if((int)$q->fetchColumn()>$max)fail('Çok fazla deneme. Daha sonra tekrar deneyin.',429);
}
function decode($v):array{return json_decode((string)$v,true)?:[];}
$questions=[
 'Dikim / Makineci'=>'Hangi dikiş makinelerini kullanabiliyorsunuz? (Düz dikiş, overlok, reçme vb.)',
 'Kesimhane'=>'Serim, kesim veya pastal deneyiminizi belirtin.',
 'Nakış ve Baskı'=>'Hangi nakış veya baskı tekniklerinde deneyimlisiniz?',
 'Kalite Kontrol'=>'Kumaş, ölçü veya dikiş hatası kontrolü deneyiminiz var mı?',
 'Ütü ve Paketleme'=>'Ütü, katlama, etiketleme ve paketleme deneyiminiz var mı?',
 'Genel Üretim Personeli'=>'Daha önce hangi üretim işlerinde çalıştınız?'
];
$experience=['Deneyimim yok, öğrenmek istiyorum','1 yıldan az','1–3 yıl','3–5 yıl','5 yıldan fazla'];
$availability=['Hemen','Bir hafta içinde','Daha sonra'];
$states=['Yeni','İncelendi','Görüşülecek','İşe alındı','Olumsuz'];
$admin=isset($_GET['panel']);
if(!isset($_SESSION['csrf']))$_SESSION['csrf']=bin2hex(random_bytes(32));
if(isset($_SESSION['admin_time']) && time()-(int)$_SESSION['admin_time']>1800){unset($_SESSION['admin_time']);session_regenerate_id(true);}
$auth=isset($_SESSION['admin_time']);
if($auth)$_SESSION['admin_time']=time();
if($_SERVER['REQUEST_METHOD']==='POST'){
 validCsrf();$action=val('action',20);
 try {
 if($action==='apply' && !$admin){
  limit($db,$c,'apply',8,60);
  if(val('website',150)!=='')fail('Başvuru doğrulanamadı.');
  $name=val('name',100);$phone=preg_replace('/[\s()\-]/u','',val('phone',30));$district=val('district',100);$exp=val('experience',40);$avail=val('availability',45);
  $pos=$_POST['positions']??[];$input=$_POST['details']??[];
  if(mb_strlen($name)<2 || !preg_match('/^\+?[0-9]{10,15}$/D',$phone)||mb_strlen($district)<2||!in_array($exp,$experience,true)||!in_array($avail,$availability,true)||!is_array($pos)||!$pos||count($pos)>6||!is_array($input)||val('notice',8)!=='yes')fail('Lütfen zorunlu alanları kontrol edin.');
  $detail=[];foreach($pos as $p){if(!is_string($p)||!isset($questions[$p])||isset($detail[$p]))fail('Geçersiz pozisyon.');$answer=$input[$p]??'';if(!is_string($answer)||mb_strlen($answer)>400)fail('Yanıt çok uzun.');$detail[$p]=trim($answer);}
  $key=val('request_key',64);if(!preg_match('/^[a-f0-9]{64}$/D',$key)||!hash_equals($_SESSION['request_key']??'', $key))fail('Formu yenileyin.');
  $q=$db->prepare('INSERT INTO applications(request_key,name,phone,district,positions,experience,details,availability,candidate_note,notice_version) VALUES(?,?,?,?,?,?,?,?,?,?)');
  try{$q->execute([$key,$name,$phone,$district,json_encode(array_values($pos),JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR),$exp,json_encode($detail,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR),$avail,val('candidate_note',1000),$c['notice_version']]);$id=(int)$db->lastInsertId();}catch(PDOException $e){if($e->getCode()==='23000')redirect('?sent=1');throw $e;}
  // No applicant-identifying information in email. No false success claim for mail delivery.
  if(!$test && filter_var($c['mail_from'],FILTER_VALIDATE_EMAIL) && filter_var($c['mail_to'],FILTER_VALIDATE_EMAIL)){
   try { $ok=mail($c['mail_to'],'Argent Tekstil - Yeni is basvurusu','Yeni basvuru alindi. Yetkili yonetim panelinizden inceleyin.',['From'=>$c['mail_from'],'Content-Type'=>'text/plain; charset=UTF-8']);
   if($ok)$db->prepare('UPDATE applications SET notified=1 WHERE id=?')->execute([$id]); } catch(Throwable $mailError) { /* Record remains available in the panel. */ }
  }
  unset($_SESSION['request_key']);redirect('?sent=1');
 }
 if($action==='login' && $admin){limit($db,$c,'login',5,15);$email=val('email',150);$pw=val('password',256);$ok=password_verify($pw,$c['admin_password_hash']);if(!$ok||!hash_equals($c['admin_email'],$email))fail('Giriş bilgileri yanlış.',403);session_regenerate_id(true);$_SESSION['admin_time']=time();$_SESSION['csrf']=bin2hex(random_bytes(32));redirect('?panel');}
 if(!$admin||!$auth)fail('Yetkisiz işlem.',403);
 if($action==='logout'){session_unset();session_destroy();redirect('?panel');}
 if($action==='update'){
  $state=val('state',25);$id=filter_var($_POST['id']??null,FILTER_VALIDATE_INT);if(!$id||!in_array($state,$states,true))fail('Geçersiz işlem.');
  $q=$db->prepare("UPDATE applications SET rejected_at=CASE WHEN ?='Olumsuz' THEN COALESCE(rejected_at,UTC_TIMESTAMP()) ELSE NULL END,state=?,staff_note=? WHERE id=?");$q->execute([$state,$state,val('staff_note',1500),$id]);redirect('?panel');
 }
 if($action==='purge'){ $db->exec("DELETE FROM applications WHERE state='Olumsuz' AND rejected_at < DATE_SUB(UTC_TIMESTAMP(),INTERVAL 90 DAY)");redirect('?panel');}
 fail('Geçersiz işlem.');
 }catch(Throwable $e){http_response_code(500);exit('İşlem tamamlanamadı. Lütfen daha sonra tekrar deneyin.');}
}
if($admin && $auth && isset($_GET['csv'])){
 header('Content-Type: text/csv; charset=UTF-8');header('Content-Disposition: attachment; filename="argent-basvurular.csv"');
 $out=fopen('php://output','w');fwrite($out,"\xEF\xBB\xBF");fputcsv($out,['Tarih','Ad Soyad','Telefon','İlçe','Pozisyon','Deneyim','Durum','Not'], ';','"','');
 foreach($db->query('SELECT created_at,name,phone,district,positions,experience,state,staff_note FROM applications ORDER BY created_at DESC') as $row){$row['positions']=implode(', ',decode($row['positions']));$safe=array_map(fn($x)=>preg_match('/^[\s]*[=+\-@]/u',(string)$x)?"'".$x:$x,$row);fputcsv($out,$safe,';','"','');}exit;
}
$csrf=h($_SESSION['csrf']);
if(!isset($_SESSION['request_key']))$_SESSION['request_key']=bin2hex(random_bytes(32));
?>
<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title><?= $admin?'Başvuru yönetimi':'Bizimle çalışmak ister misiniz?' ?> | Argent Tekstil</title><link rel="stylesheet" href="style.css"><script src="form.js" defer></script></head><body>
<main><a class="brand" href="https://argenttekstil.com/">ARGENT TEKSTİL</a>
<?php if($test): ?><p class="warn">TEST ORTAMI — yalnızca kurgu veriler girin. E-posta gönderimi kapalıdır.</p><?php endif; ?>
<?php if($admin): ?>
<h1>Başvuru yönetimi</h1>
<?php if(!$auth): ?><form method="post"><input type="hidden" name="csrf" value="<?= $csrf ?>"><input type="hidden" name="action" value="login"><label>E-posta<input type="email" name="email" autocomplete="username" required></label><label>Şifre<input type="password" name="password" autocomplete="current-password" required></label><button>Giriş yap</button></form>
<?php else:
 $filter=is_string($_GET['state']??null)?$_GET['state']:'';
 $position=is_string($_GET['position']??null)?$_GET['position']:'';
 $offset=max(0,min(100000,(int)($_GET['offset']??0)));
 $sql='SELECT * FROM applications WHERE 1=1';$args=[];
 if(in_array($filter,$states,true)){$sql.=' AND state=?';$args[]=$filter;}
 if(isset($questions[$position])){$sql.=' AND JSON_CONTAINS(positions,JSON_QUOTE(?))';$args[]=$position;}
 $sql.=' ORDER BY id DESC LIMIT 51 OFFSET '.(int)$offset;$q=$db->prepare($sql);$q->execute($args);$rows=$q->fetchAll();$more=count($rows)>50;$rows=array_slice($rows,0,50);
 $counts=$db->query("SELECT COUNT(*) AS total, SUM(state='Yeni') AS new_count,SUM(state='Görüşülecek') AS interview FROM applications")->fetch();
 ?>
<div class="stats"><div>Toplam<strong><?=h($counts['total'])?></strong></div><div>Yeni<strong><?=h($counts['new_count']??0)?></strong></div><div>Görüşülecek<strong><?=h($counts['interview']??0)?></strong></div></div>
<div class="actions"><a href="?panel&amp;csv=1">Excel uyumlu CSV indir</a><form method="post"><input type="hidden" name="csrf" value="<?=$csrf?>"><button name="action" value="logout">Çıkış</button></form></div>
<form method="get" class="filters"><input type="hidden" name="panel" value="1"><label>Durum<select name="state"><option value="">Tümü</option><?php foreach($states as $s):?><option <?= $s===$filter?'selected':'' ?>><?=h($s)?></option><?php endforeach;?></select></label><label>Pozisyon<select name="position"><option value="">Tümü</option><?php foreach($questions as $p=>$question):?><option <?= $p===$position?'selected':'' ?>><?=h($p)?></option><?php endforeach;?></select></label><button>Filtrele</button></form>
<?php if(!$rows):?><p>Henüz başvuru yok.</p><?php endif;?>
<?php foreach($rows as $r):?><article><div class="actions"><h2><?=h($r['name'])?></h2><span class="pill"><?=h($r['state'])?></span></div><p><?=h($r['created_at'])?> · <?=h(implode(', ',decode($r['positions'])))?></p><p><a href="tel:<?=h($r['phone'])?>"><?=h($r['phone'])?></a> · <?=h($r['district'])?></p><p><?=h($r['experience'])?> · <?=h($r['availability'])?></p><?php foreach(decode($r['details']) as $p=>$answer):?><p><b><?=h($p)?>:</b> <?=h($answer)?></p><?php endforeach;?><p><?=h($r['candidate_note'])?></p><p class="muted">Bildirim: <?= $r['notified']?'posta sistemine iletildi':'iletilmedi / kontrol edin' ?></p>
<form method="post"><input type="hidden" name="csrf" value="<?=$csrf?>"><input type="hidden" name="id" value="<?=h($r['id'])?>"><input type="hidden" name="action" value="update"><label>Durum<select name="state"><?php foreach($states as $s):?><option <?= $s===$r['state']?'selected':'' ?>><?=h($s)?></option><?php endforeach;?></select></label><label>Görüşme notu<textarea name="staff_note" maxlength="1500"><?=h($r['staff_note'])?></textarea></label><button>Kaydet</button></form></article><?php endforeach;?>
<div class="actions"><?php if($offset):?><a href="?<?=h(http_build_query(['panel'=>1,'state'=>$filter,'position'=>$position,'offset'=>max(0,$offset-50)]))?>">Önceki</a><?php endif;?><?php if($more):?><a href="?<?=h(http_build_query(['panel'=>1,'state'=>$filter,'position'=>$position,'offset'=>$offset+50]))?>">Sonraki</a><?php endif;?></div>
<details><summary>Saklama ve imha</summary><p>Olumsuz durumuna geçirildikten 90 gün sonra silinmeye uygun kayıtlar. İşlem geri alınamaz; yedeklerdeki kopyalar ayrıca yönetilmelidir. Saklama politikası onaylanmadan kullanmayın.</p><form method="post" id="purge-form"><input type="hidden" name="csrf" value="<?=$csrf?>"><button name="action" value="purge">Süresi dolmuş olumsuz kayıtları sil</button></form></details>
<?php endif; else: ?>
<h1>Bizimle çalışmak ister misiniz?</h1><p>Aydın / Efeler üretim atölyemiz için ilgilendiğiniz pozisyonları seçin.</p>
<?php if(isset($_GET['sent'])):?><p role="status" class="success">Başvurunuz alındı. İlginiz için teşekkür ederiz.</p><?php else:?>
<form method="post" id="apply-form"><input type="hidden" name="csrf" value="<?=$csrf?>"><input type="hidden" name="action" value="apply"><input type="hidden" name="request_key" value="<?=h($_SESSION['request_key'])?>">
<label>Ad Soyad *<input name="name" required maxlength="100" autocomplete="name"></label><label>Telefon *<input name="phone" type="tel" required maxlength="30" autocomplete="tel"></label><label>İkamet ettiğiniz ilçe *<input name="district" required maxlength="100" autocomplete="address-level2"></label>
<fieldset><legend>Başvurmak istediğiniz pozisyonlar *</legend><?php $i=0;foreach($questions as $p=>$question):$i++;?><label class="check"><input type="checkbox" name="positions[]" value="<?=h($p)?>" data-target="detail-<?=$i?>"><?=h($p)?></label><?php endforeach;?></fieldset>
<?php $i=0;foreach($questions as $p=>$question):$i++;?><label class="role-detail" id="detail-<?=$i?>"><?=h($question)?><textarea name="details[<?=h($p)?>]" maxlength="400" rows="2"></textarea></label><?php endforeach;?>
<label>Tekstil sektöründeki deneyiminiz *<select name="experience" required><option value="">Seçiniz</option><?php foreach($experience as $e):?><option><?=h($e)?></option><?php endforeach;?></select></label>
<label>Ne zaman başlayabilirsiniz? *<select name="availability" required><option value="">Seçiniz</option><?php foreach($availability as $a):?><option><?=h($a)?></option><?php endforeach;?></select></label><label>Ek bilgiler (isteğe bağlı)<textarea name="candidate_note" maxlength="1000" rows="3" placeholder="İş deneyiminiz veya yetkinlikleriniz"></textarea></label>
<label class="trap" aria-hidden="true">Web sitesi<input name="website" tabindex="-1" autocomplete="off"></label>
<p class="muted">Kimlik numarası, sağlık bilgisi, açık adres, CV ve özel belge yazmayın veya göndermeyin.</p>
<details><summary>İş başvurusu aydınlatma metni</summary><p class="notice"><?=h($c['notice_text'])?></p></details><label class="check"><input type="checkbox" name="notice" value="yes" required>KVKK Aydınlatma Metni'ni okudum.</label><button>Başvuruyu gönder</button>
</form><?php endif;endif;?><footer>Gümüş Turizm · Argent Tekstil</footer></main></body></html>
