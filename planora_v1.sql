create database planora; 
use planora; 
CREATE TABLE pl_users ( 
id_us INT AUTO_INCREMENT PRIMARY KEY NOT NULL, 
nome_users VARCHAR(200) NOT NULL, 
email_users VARCHAR(150) UNIQUE NOT NULL, 
senha VARCHAR(255) NOT NULL); 

CREATE TABLE pl_events ( 
id_ev INT AUTO_INCREMENT UNIQUE PRIMARY KEY NOT NULL, 
user_id INT NOT NULL, 
nome_events VARCHAR(150) NOT NULL, 
local_evento VARCHAR(255) NOT NULL,
descricao TEXT, data_evento DATE NOT NULL, 
horario TIME NOT NULL, link_maps TEXT NULL, 
link_share VARCHAR(255) UNIQUE NOT NULL, 
criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
FOREIGN KEY (user_id) REFERENCES pl_users(id_us) ON DELETE CASCADE ); 

CREATE TABLE pl_guests ( id_gt INT AUTO_INCREMENT PRIMARY KEY NOT NULL, 
event_id INT NOT NULL, 
nome_guest VARCHAR(150) NOT NULL, 
telefone VARCHAR(20) NULL, 
email_guest VARCHAR(200) UNIQUE NULL, 
status_presenca BOOL DEFAULT NULL, 
FOREIGN KEY (event_id) REFERENCES pl_events(id_ev) ON DELETE CASCADE );