CREATE TABLE IF NOT EXISTS applications (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 request_key CHAR(64) NOT NULL UNIQUE,
 name VARCHAR(100) NOT NULL, phone VARCHAR(16) NOT NULL, district VARCHAR(100) NOT NULL,
 positions JSON NOT NULL, experience VARCHAR(40) NOT NULL, details JSON NOT NULL,
 availability VARCHAR(45) NOT NULL, candidate_note VARCHAR(1000) NOT NULL,
 state ENUM('Yeni','İncelendi','Görüşülecek','İşe alındı','Olumsuz') NOT NULL DEFAULT 'Yeni',
 staff_note VARCHAR(1500) NOT NULL DEFAULT '', rejected_at DATETIME NULL,
 notice_version VARCHAR(30) NOT NULL,
 notified TINYINT NOT NULL DEFAULT 0,
 INDEX state_date (state,created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS access_limits (
 bucket CHAR(64) PRIMARY KEY, attempts INT UNSIGNED NOT NULL DEFAULT 1,
 expires_at DATETIME NOT NULL, INDEX(expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
