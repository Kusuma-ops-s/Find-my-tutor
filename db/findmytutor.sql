-- --------------------------------------------------------
-- Host:                         127.0.0.1
-- Server version:               5.0.17-nt - MySQL Community Edition (GPL)
-- Server OS:                    Win32
-- HeidiSQL Version:             9.4.0.5174
-- --------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;


-- Dumping database structure for findmytutor
CREATE DATABASE IF NOT EXISTS `findmytutor` /*!40100 DEFAULT CHARACTER SET latin1 */;
USE `findmytutor`;

-- Dumping structure for table findmytutor.assigned
CREATE TABLE IF NOT EXISTS `assigned` (
  `id` int(11) NOT NULL auto_increment,
  `sid` int(11) NOT NULL default '0',
  `tid` int(11) NOT NULL default '0',
  `status` varchar(50) NOT NULL default '0',
  PRIMARY KEY  (`id`),
  KEY `FK_assigned_tutee` (`sid`),
  KEY `FK_assigned_tutor` (`tid`),
  CONSTRAINT `FK_assigned_tutee` FOREIGN KEY (`sid`) REFERENCES `tutee` (`id`),
  CONSTRAINT `FK_assigned_tutor` FOREIGN KEY (`tid`) REFERENCES `tutor` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table findmytutor.assigned: ~1 rows (approximately)
/*!40000 ALTER TABLE `assigned` DISABLE KEYS */;
INSERT INTO `assigned` (`id`, `sid`, `tid`, `status`) VALUES
	(1, 1, 1, 'Accepted');
/*!40000 ALTER TABLE `assigned` ENABLE KEYS */;

-- Dumping structure for table findmytutor.earnings
CREATE TABLE IF NOT EXISTS `earnings` (
  `id` int(11) NOT NULL auto_increment,
  `amount` int(11) NOT NULL default '0',
  `noclasses` int(11) NOT NULL default '0',
  `tid` int(11) NOT NULL default '0',
  PRIMARY KEY  (`id`),
  KEY `FK_earnings_tutor` (`tid`),
  CONSTRAINT `FK_earnings_tutor` FOREIGN KEY (`tid`) REFERENCES `tutor` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table findmytutor.earnings: ~2 rows (approximately)
/*!40000 ALTER TABLE `earnings` DISABLE KEYS */;
INSERT INTO `earnings` (`id`, `amount`, `noclasses`, `tid`) VALUES
	(1, 2000, 1, 1),
	(2, 0, 0, 2);
/*!40000 ALTER TABLE `earnings` ENABLE KEYS */;

-- Dumping structure for table findmytutor.feedbacks
CREATE TABLE IF NOT EXISTS `feedbacks` (
  `id` int(11) NOT NULL auto_increment,
  `rating` varchar(50) NOT NULL default '0',
  `description` varchar(50) NOT NULL default '0',
  `sid` int(11) NOT NULL default '0',
  `tid` int(11) NOT NULL default '0',
  PRIMARY KEY  (`id`),
  KEY `FK_feedbacks_tutee` (`sid`),
  KEY `FK_feedbacks_tutor` (`tid`),
  CONSTRAINT `FK_feedbacks_tutee` FOREIGN KEY (`sid`) REFERENCES `tutee` (`id`),
  CONSTRAINT `FK_feedbacks_tutor` FOREIGN KEY (`tid`) REFERENCES `tutor` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table findmytutor.feedbacks: ~0 rows (approximately)
/*!40000 ALTER TABLE `feedbacks` DISABLE KEYS */;
/*!40000 ALTER TABLE `feedbacks` ENABLE KEYS */;

-- Dumping structure for table findmytutor.tutee
CREATE TABLE IF NOT EXISTS `tutee` (
  `id` int(11) NOT NULL auto_increment,
  `usn` varchar(150) NOT NULL default '0',
  `name` varchar(150) NOT NULL default '0',
  `email` varchar(150) NOT NULL default '0',
  `phone` varchar(150) NOT NULL default '0',
  `branch` varchar(150) NOT NULL default '0',
  `sem` varchar(150) NOT NULL default '0',
  `subject` varchar(150) NOT NULL default '0',
  `password` varchar(150) NOT NULL default '0',
  PRIMARY KEY  (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table findmytutor.tutee: ~2 rows (approximately)
/*!40000 ALTER TABLE `tutee` DISABLE KEYS */;
INSERT INTO `tutee` (`id`, `usn`, `name`, `email`, `phone`, `branch`, `sem`, `subject`, `password`) VALUES
	(1, '1nc12ec411', 'tutee1', 'tutee1@gmail.com', '8745698745', 'ECE', '1', 'DEEP LEARNING', '123'),
	(2, '1nc12ec413', 'tutee3', 'tutee3@gmail.com', '9874569874', 'MECHANICAL', '2', 'SIGNALS', '123');
/*!40000 ALTER TABLE `tutee` ENABLE KEYS */;

-- Dumping structure for table findmytutor.tutor
CREATE TABLE IF NOT EXISTS `tutor` (
  `id` int(11) NOT NULL auto_increment,
  `usn` varchar(150) NOT NULL default '0',
  `name` varchar(150) NOT NULL default '0',
  `email` varchar(150) NOT NULL default '0',
  `phone` varchar(150) NOT NULL default '0',
  `branch` varchar(150) NOT NULL default '0',
  `sem` varchar(150) NOT NULL default '0',
  `subject` varchar(150) NOT NULL default '0',
  `cie` varchar(150) NOT NULL default '0',
  `password` varchar(150) NOT NULL default '0',
  `fees` varchar(150) NOT NULL default '0',
  PRIMARY KEY  (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table findmytutor.tutor: ~2 rows (approximately)
/*!40000 ALTER TABLE `tutor` DISABLE KEYS */;
INSERT INTO `tutor` (`id`, `usn`, `name`, `email`, `phone`, `branch`, `sem`, `subject`, `cie`, `password`, `fees`) VALUES
	(1, '1nc12ec418', 'tutor1', 'tutor1@gmail.com', '9632262392', 'ECE', '1', 'DEEP LEARNING', '90', '123', '2000'),
	(2, '1nc12ec419', 'tutor2', 'tutor2@gmail.com', '9874563214', 'MECHANICAL', '1', 'SIGNALS', '90', '123', '2000');
/*!40000 ALTER TABLE `tutor` ENABLE KEYS */;

-- Dumping structure for trigger findmytutor.tutor_after_insert
SET @OLDTMP_SQL_MODE=@@SQL_MODE, SQL_MODE='STRICT_TRANS_TABLES,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION';
DELIMITER //
CREATE TRIGGER `tutor_after_insert` AFTER INSERT ON `tutor` FOR EACH ROW   BEGIN
insert into earnings (amount, noclasses, tid) values (0,0, new.id);
END//
DELIMITER ;
SET SQL_MODE=@OLDTMP_SQL_MODE;

/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IF(@OLD_FOREIGN_KEY_CHECKS IS NULL, 1, @OLD_FOREIGN_KEY_CHECKS) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
