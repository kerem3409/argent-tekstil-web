<?php
// Copy to a private directory outside DOCUMENT_ROOT. Never commit actual values.
return [
 'enabled'=>false, // only after privacy and synthetic end-to-end tests
 'test_mode'=>false, // isolated test DB exclusively; never allow real data
 'dsn'=>'mysql:host=localhost;dbname=REPLACE;charset=utf8mb4',
 'db_user'=>'REPLACE','db_password'=>'REPLACE',
 'admin_email'=>'argenttextile@gmail.com',
 'admin_password_hash'=>'REPLACE_WITH_PASSWORD_HASH',
 'rate_secret'=>'REPLACE_WITH_64_RANDOM_HEX',
 'mail_from'=>'REPLACE_WITH_LOCAL_VERIFIED_MAILBOX',
 'mail_to'=>'argenttextile@gmail.com',
 'notice_version'=>'2026-12-draft',
 'notice_text'=>'REPLACE_WITH_APPROVED_RECRUITMENT_PRIVACY_NOTICE',
];
