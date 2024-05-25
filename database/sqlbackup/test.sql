SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
SET time_zone = "+00:00";

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

CREATE DATABASE IF NOT EXISTS `test` DEFAULT CHARACTER SET latin1 COLLATE latin1_swedish_ci;
USE `test`;

CREATE TABLE IF NOT EXISTS `ainote` (
  `noteSectionID` int(11) DEFAULT NULL,
  `questionID` int(11) NOT NULL,
  `question` text DEFAULT NULL,
  `answer` text DEFAULT NULL,
  PRIMARY KEY (`questionID`),
  KEY `noteSectionID` (`noteSectionID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmalbum` (
  `albumID` int(11) NOT NULL AUTO_INCREMENT,
  `username` char(32) DEFAULT NULL,
  `albumName` text DEFAULT 'my album',
  `dateCreated` timestamp NOT NULL DEFAULT current_timestamp(),
  `status` char(32) NOT NULL DEFAULT 'working',
  PRIMARY KEY (`albumID`),
  KEY `username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmessay` (
  `essayID` int(11) NOT NULL AUTO_INCREMENT,
  `username` char(32) DEFAULT NULL,
  `essayStatus` char(32) DEFAULT 'working',
  `albumID` int(11) DEFAULT NULL,
  PRIMARY KEY (`essayID`),
  KEY `username` (`username`),
  KEY `albumID` (`albumID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmessay_version` (
  `essayVerID` int(11) NOT NULL AUTO_INCREMENT,
  `essayID` int(11) DEFAULT NULL,
  `essayTitle` text DEFAULT NULL,
  `essayContent` longtext DEFAULT NULL,
  `lastModified` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`essayVerID`),
  KEY `essayID` (`essayID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmexpert` (
  `mapID` int(11) NOT NULL AUTO_INCREMENT,
  `expertEssayID` int(11) DEFAULT NULL,
  `mapData` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`mapData`)),
  PRIMARY KEY (`mapID`),
  KEY `expertEssayID` (`expertEssayID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmexpertessay` (
  `essayID` int(11) DEFAULT NULL,
  `subtitles` longtext NOT NULL,
  `info` text NOT NULL,
  `expertEssayID` int(11) NOT NULL AUTO_INCREMENT,
  `expertEssayContent` text DEFAULT NULL,
  `dateCreated` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`expertEssayID`),
  KEY `essayID` (`essayID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmexpertinfo` (
  `mapID` int(11) DEFAULT NULL,
  `nodeID` varchar(255) DEFAULT NULL,
  `nodeName` varchar(255) DEFAULT NULL,
  `nodeInfo` text DEFAULT NULL,
  `row_num` bigint(21) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmguidedinteraction` (
  `guidedInteractionID` int(11) NOT NULL AUTO_INCREMENT,
  `essayID` int(11) DEFAULT NULL,
  `question` text DEFAULT NULL,
  `answer` text DEFAULT NULL,
  PRIMARY KEY (`guidedInteractionID`),
  KEY `essayID` (`essayID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmmain` (
  `mapID` int(11) NOT NULL AUTO_INCREMENT,
  `essayID` int(11) DEFAULT NULL,
  `mapData` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`mapData`)),
  `dateCreated` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`mapID`),
  KEY `essayID` (`essayID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmphoto` (
  `photoID` int(11) NOT NULL AUTO_INCREMENT,
  `albumID` int(11) DEFAULT NULL,
  `photoDescription_byModel` text DEFAULT NULL,
  `photoDescription_byStudent` text DEFAULT NULL,
  `photoDirectory` text DEFAULT NULL,
  `cover` char(5) DEFAULT 'False',
  PRIMARY KEY (`photoID`),
  KEY `albumID` (`albumID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `cmuser` (
  `username` char(32) NOT NULL,
  `userType` char(32) DEFAULT NULL,
  `userTheme` varchar(32) DEFAULT 'light',
  PRIMARY KEY (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `freenote` (
  `noteSectionID` int(11) DEFAULT NULL,
  `freeNoteContent` text DEFAULT NULL,
  `dateCreated` timestamp NOT NULL DEFAULT current_timestamp(),
  KEY `noteSectionID` (`noteSectionID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `smartnote` (
  `essayID` int(11) DEFAULT NULL,
  `noteID` int(11) NOT NULL AUTO_INCREMENT,
  `dateCreated` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`noteID`),
  KEY `essayID` (`essayID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

CREATE TABLE IF NOT EXISTS `smartnotesection` (
  `noteID` int(11) DEFAULT NULL,
  `noteSectionID` int(11) NOT NULL AUTO_INCREMENT,
  `noteSectionName` text DEFAULT NULL,
  PRIMARY KEY (`noteSectionID`),
  KEY `noteID` (`noteID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;


ALTER TABLE `ainote`
  ADD CONSTRAINT `ainote_ibfk_1` FOREIGN KEY (`noteSectionID`) REFERENCES `smartnotesection` (`noteSectionID`);

ALTER TABLE `cmalbum`
  ADD CONSTRAINT `cmalbum_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`);

ALTER TABLE `cmessay`
  ADD CONSTRAINT `cmessay_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`),
  ADD CONSTRAINT `cmessay_ibfk_2` FOREIGN KEY (`albumID`) REFERENCES `cmalbum` (`albumID`);

ALTER TABLE `cmessay_version`
  ADD CONSTRAINT `cmessay_version_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`);

ALTER TABLE `cmexpert`
  ADD CONSTRAINT `cmexpert_ibfk_1` FOREIGN KEY (`expertEssayID`) REFERENCES `cmexpertessay` (`expertEssayID`);

ALTER TABLE `cmexpertessay`
  ADD CONSTRAINT `cmexpertessay_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`);

ALTER TABLE `cmguidedinteraction`
  ADD CONSTRAINT `cmguidedinteraction_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`);

ALTER TABLE `cmmain`
  ADD CONSTRAINT `cmmain_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`);

ALTER TABLE `cmphoto`
  ADD CONSTRAINT `cmphoto_ibfk_1` FOREIGN KEY (`albumID`) REFERENCES `cmalbum` (`albumID`);

ALTER TABLE `freenote`
  ADD CONSTRAINT `freenote_ibfk_1` FOREIGN KEY (`noteSectionID`) REFERENCES `smartnotesection` (`noteSectionID`);

ALTER TABLE `smartnote`
  ADD CONSTRAINT `smartnote_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`);

ALTER TABLE `smartnotesection`
  ADD CONSTRAINT `smartnotesection_ibfk_1` FOREIGN KEY (`noteID`) REFERENCES `smartnote` (`noteID`);

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
