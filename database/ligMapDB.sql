-- phpMyAdmin SQL Dump
-- version 5.2.0
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Oct 13, 2024 at 01:17 PM
-- Server version: 10.4.27-MariaDB
-- PHP Version: 8.2.0

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `ligmap`
--

-- --------------------------------------------------------

--
-- Table structure for table `ainote`
--

CREATE TABLE `ainote` (
  `noteSectionID` int(11) DEFAULT NULL,
  `questionID` int(11) NOT NULL,
  `question` mediumtext DEFAULT NULL,
  `answer` mediumtext DEFAULT NULL,
  `response` mediumtext NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmadminteacher`
--

CREATE TABLE `cmadminteacher` (
  `username` char(32) NOT NULL,
  `realName` text DEFAULT NULL,
  `userType` text DEFAULT NULL,
  `userKey` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmalbum`
--

CREATE TABLE `cmalbum` (
  `albumID` int(11) NOT NULL,
  `username` char(32) CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT NULL,
  `albumName` text CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT 'my album',
  `dateCreated` timestamp NOT NULL DEFAULT current_timestamp(),
  `status` char(32) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL DEFAULT 'working',
  `locked` tinyint(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessay`
--

CREATE TABLE `cmessay` (
  `essayID` int(11) NOT NULL,
  `username` char(32) DEFAULT NULL,
  `essayStatus` char(32) DEFAULT 'working',
  `albumID` int(11) DEFAULT NULL,
  `essayTopic` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessayrevision`
--

CREATE TABLE `cmessayrevision` (
  `essayRevisionID` int(11) NOT NULL,
  `draftEssayID` int(11) DEFAULT NULL,
  `essayRevisionContent` text DEFAULT NULL,
  `smartNote` text DEFAULT NULL,
  `lastModified` timestamp NOT NULL DEFAULT current_timestamp(),
  `essayStatus` text DEFAULT 'revision_working',
  `username` varchar(32) NOT NULL,
  `viewCount` int(11) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessayrevision_cg1`
--

CREATE TABLE `cmessayrevision_cg1` (
  `essayRevisionID` int(11) NOT NULL,
  `draftEssayID` int(11) DEFAULT NULL,
  `essayRevisionContent` text DEFAULT NULL,
  `smartNote` text DEFAULT NULL,
  `lastModified` timestamp NOT NULL DEFAULT current_timestamp(),
  `essayStatus` text DEFAULT 'revision_working',
  `username` varchar(32) NOT NULL,
  `viewCount` int(11) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessayrevision_cg1_score`
--

CREATE TABLE `cmessayrevision_cg1_score` (
  `essayRevisionID` int(11) DEFAULT NULL,
  `raterUsername` char(32) DEFAULT NULL,
  `taskAchievement` int(11) DEFAULT NULL,
  `coherenceCohesion` int(11) DEFAULT NULL,
  `lexicalResource` int(11) DEFAULT NULL,
  `grammar` int(11) DEFAULT NULL,
  `overall` float DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessayrevision_cg1_version`
--

CREATE TABLE `cmessayrevision_cg1_version` (
  `essayRevisionID` int(11) DEFAULT NULL,
  `draftEssayID` int(11) NOT NULL,
  `essayRevisionContent` text DEFAULT NULL,
  `dateSaved` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessayrevision_cg1_view`
--

CREATE TABLE `cmessayrevision_cg1_view` (
  `username` char(32) DEFAULT NULL,
  `essayRevisionID` int(11) DEFAULT NULL,
  `dateViewed` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessayrevision_score`
--

CREATE TABLE `cmessayrevision_score` (
  `essayRevisionID` int(11) DEFAULT NULL,
  `raterUsername` char(32) DEFAULT NULL,
  `taskAchievement` int(11) DEFAULT NULL,
  `coherenceCohesion` int(11) DEFAULT NULL,
  `lexicalResource` int(11) DEFAULT NULL,
  `grammar` int(11) DEFAULT NULL,
  `overall` float DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessayrevision_version`
--

CREATE TABLE `cmessayrevision_version` (
  `essayRevisionID` int(11) DEFAULT NULL,
  `draftEssayID` int(11) NOT NULL,
  `essayRevisionContent` text DEFAULT NULL,
  `smartNote` text DEFAULT NULL,
  `dateSaved` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessayrevision_view`
--

CREATE TABLE `cmessayrevision_view` (
  `username` char(32) DEFAULT NULL,
  `essayRevisionID` int(11) DEFAULT NULL,
  `dateViewed` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessay_score`
--

CREATE TABLE `cmessay_score` (
  `essayID` int(11) DEFAULT NULL,
  `raterUsername` char(32) DEFAULT NULL,
  `taskAchievement` int(11) DEFAULT NULL,
  `coherenceCohesion` int(11) DEFAULT NULL,
  `lexicalResource` int(11) DEFAULT NULL,
  `grammar` int(11) DEFAULT NULL,
  `overall` float DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessay_version`
--

CREATE TABLE `cmessay_version` (
  `essayVerID` int(11) NOT NULL,
  `essayID` int(11) DEFAULT NULL,
  `essayTitle` text DEFAULT NULL,
  `essayContent` longtext DEFAULT NULL,
  `lastModified` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmexpert`
--

CREATE TABLE `cmexpert` (
  `mapID` int(11) NOT NULL,
  `expertEssayID` int(11) DEFAULT NULL,
  `mapData` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`mapData`))
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmexpertessay`
--

CREATE TABLE `cmexpertessay` (
  `essayID` int(11) NOT NULL,
  `subtitles` longtext NOT NULL,
  `info` text NOT NULL,
  `expertEssayID` int(11) NOT NULL,
  `expertEssayContent` text DEFAULT NULL,
  `dateCreated` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmexpertinfo`
--

CREATE TABLE `cmexpertinfo` (
  `mapID` int(11) DEFAULT NULL,
  `nodeID` varchar(255) DEFAULT NULL,
  `nodeName` varchar(255) DEFAULT NULL,
  `nodeInfo` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmmain`
--

CREATE TABLE `cmmain` (
  `mapID` int(11) NOT NULL,
  `essayID` int(11) DEFAULT NULL,
  `mapData` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`mapData`))
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmphoto`
--

CREATE TABLE `cmphoto` (
  `photoID` int(11) NOT NULL,
  `albumID` int(11) DEFAULT NULL,
  `photoDescription_byModel` text DEFAULT NULL,
  `photoDescription_byStudent` text DEFAULT NULL,
  `photoDirectory` text DEFAULT NULL,
  `cover` char(5) DEFAULT 'False'
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmposttest`
--

CREATE TABLE `cmposttest` (
  `posttestID` int(11) NOT NULL,
  `username` char(32) DEFAULT NULL,
  `essayContent` text DEFAULT NULL,
  `dateSubmitted` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmposttest_score`
--

CREATE TABLE `cmposttest_score` (
  `posttestID` int(11) DEFAULT NULL,
  `raterUsername` char(32) DEFAULT NULL,
  `taskAchievement` int(11) DEFAULT NULL,
  `coherenceCohesion` int(11) DEFAULT NULL,
  `lexicalResource` int(11) DEFAULT NULL,
  `grammar` int(11) DEFAULT NULL,
  `overall` float DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmpretest`
--

CREATE TABLE `cmpretest` (
  `pretestID` int(11) NOT NULL,
  `username` char(32) DEFAULT NULL,
  `essayContent` text DEFAULT NULL,
  `dateSubmitted` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmpretest_score`
--

CREATE TABLE `cmpretest_score` (
  `pretestID` int(11) DEFAULT NULL,
  `raterUsername` char(32) DEFAULT NULL,
  `taskAchievement` int(11) DEFAULT NULL,
  `coherenceCohesion` int(11) DEFAULT NULL,
  `lexicalResource` int(11) DEFAULT NULL,
  `grammar` int(11) DEFAULT NULL,
  `overall` float DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmuser`
--

CREATE TABLE `cmuser` (
  `username` char(32) NOT NULL,
  `userType` char(32) DEFAULT NULL,
  `realName` text NOT NULL,
  `preTestDone` tinyint(1) NOT NULL DEFAULT 0,
  `postTestDone` tinyint(1) NOT NULL DEFAULT 0,
  `userGroup` int(11) DEFAULT NULL,
  `userKey` varchar(32) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmusergroup`
--

CREATE TABLE `cmusergroup` (
  `userGroup` int(11) NOT NULL,
  `postTestOpen` tinyint(1) NOT NULL,
  `postTestTopic` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `freenote`
--

CREATE TABLE `freenote` (
  `noteSectionID` int(11) DEFAULT NULL,
  `freeNoteContent` text DEFAULT NULL,
  `dateCreated` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `nodeclickhistory`
--

CREATE TABLE `nodeclickhistory` (
  `username` char(32) DEFAULT NULL,
  `expertMapID` int(11) DEFAULT NULL,
  `nodeID` varchar(255) DEFAULT NULL,
  `clickTimeStamp` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `posttesttopic`
--

CREATE TABLE `posttesttopic` (
  `testTopicID` int(11) NOT NULL,
  `photo1` text DEFAULT NULL,
  `photo2` text DEFAULT NULL,
  `photo3` text DEFAULT NULL,
  `photo1Caption` text DEFAULT NULL,
  `photo2Caption` text DEFAULT NULL,
  `photo3Caption` text DEFAULT NULL,
  `instruction` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `smartnote`
--

CREATE TABLE `smartnote` (
  `essayID` int(11) DEFAULT NULL,
  `noteID` int(11) NOT NULL,
  `dateCreated` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `smartnotesection`
--

CREATE TABLE `smartnotesection` (
  `noteID` int(11) DEFAULT NULL,
  `noteSectionID` int(11) NOT NULL,
  `noteSectionName` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `ainote`
--
ALTER TABLE `ainote`
  ADD PRIMARY KEY (`questionID`),
  ADD KEY `noteSectionID` (`noteSectionID`);

--
-- Indexes for table `cmadminteacher`
--
ALTER TABLE `cmadminteacher`
  ADD PRIMARY KEY (`username`);

--
-- Indexes for table `cmalbum`
--
ALTER TABLE `cmalbum`
  ADD PRIMARY KEY (`albumID`),
  ADD KEY `username` (`username`);

--
-- Indexes for table `cmessay`
--
ALTER TABLE `cmessay`
  ADD PRIMARY KEY (`essayID`),
  ADD KEY `username` (`username`),
  ADD KEY `albumID` (`albumID`);

--
-- Indexes for table `cmessayrevision`
--
ALTER TABLE `cmessayrevision`
  ADD PRIMARY KEY (`essayRevisionID`),
  ADD KEY `draftEssayID` (`draftEssayID`),
  ADD KEY `username` (`username`);

--
-- Indexes for table `cmessayrevision_cg1`
--
ALTER TABLE `cmessayrevision_cg1`
  ADD PRIMARY KEY (`essayRevisionID`),
  ADD KEY `draftEssayID` (`draftEssayID`),
  ADD KEY `username` (`username`);

--
-- Indexes for table `cmessayrevision_cg1_score`
--
ALTER TABLE `cmessayrevision_cg1_score`
  ADD UNIQUE KEY `essayRevisionID_2` (`essayRevisionID`,`raterUsername`),
  ADD KEY `essayRevisionID` (`essayRevisionID`),
  ADD KEY `raterUsername` (`raterUsername`);

--
-- Indexes for table `cmessayrevision_cg1_version`
--
ALTER TABLE `cmessayrevision_cg1_version`
  ADD KEY `draftEssayID` (`draftEssayID`),
  ADD KEY `cmessayrevision_cg1_version_ibfk_1` (`essayRevisionID`);

--
-- Indexes for table `cmessayrevision_cg1_view`
--
ALTER TABLE `cmessayrevision_cg1_view`
  ADD KEY `username` (`username`),
  ADD KEY `essayRevisionID` (`essayRevisionID`);

--
-- Indexes for table `cmessayrevision_score`
--
ALTER TABLE `cmessayrevision_score`
  ADD UNIQUE KEY `essayRevisionID` (`essayRevisionID`,`raterUsername`),
  ADD KEY `raterUsername` (`raterUsername`);

--
-- Indexes for table `cmessayrevision_version`
--
ALTER TABLE `cmessayrevision_version`
  ADD KEY `essayRevisionID` (`essayRevisionID`),
  ADD KEY `draftEssayID` (`draftEssayID`);

--
-- Indexes for table `cmessayrevision_view`
--
ALTER TABLE `cmessayrevision_view`
  ADD KEY `username` (`username`),
  ADD KEY `essayRevisionID` (`essayRevisionID`);

--
-- Indexes for table `cmessay_score`
--
ALTER TABLE `cmessay_score`
  ADD UNIQUE KEY `essayID` (`essayID`,`raterUsername`),
  ADD KEY `raterUsername` (`raterUsername`);

--
-- Indexes for table `cmessay_version`
--
ALTER TABLE `cmessay_version`
  ADD PRIMARY KEY (`essayVerID`),
  ADD KEY `essayID` (`essayID`);

--
-- Indexes for table `cmexpert`
--
ALTER TABLE `cmexpert`
  ADD PRIMARY KEY (`mapID`),
  ADD KEY `expertEssayID` (`expertEssayID`);

--
-- Indexes for table `cmexpertessay`
--
ALTER TABLE `cmexpertessay`
  ADD PRIMARY KEY (`expertEssayID`),
  ADD UNIQUE KEY `essayID` (`essayID`) USING BTREE;

--
-- Indexes for table `cmexpertinfo`
--
ALTER TABLE `cmexpertinfo`
  ADD KEY `mapID` (`mapID`);

--
-- Indexes for table `cmmain`
--
ALTER TABLE `cmmain`
  ADD PRIMARY KEY (`mapID`),
  ADD KEY `essayID` (`essayID`);

--
-- Indexes for table `cmphoto`
--
ALTER TABLE `cmphoto`
  ADD PRIMARY KEY (`photoID`),
  ADD KEY `albumID` (`albumID`);

--
-- Indexes for table `cmposttest`
--
ALTER TABLE `cmposttest`
  ADD PRIMARY KEY (`posttestID`),
  ADD KEY `username` (`username`);

--
-- Indexes for table `cmposttest_score`
--
ALTER TABLE `cmposttest_score`
  ADD UNIQUE KEY `posttestID` (`posttestID`,`raterUsername`),
  ADD KEY `raterUsername` (`raterUsername`);

--
-- Indexes for table `cmpretest`
--
ALTER TABLE `cmpretest`
  ADD PRIMARY KEY (`pretestID`),
  ADD KEY `username` (`username`);

--
-- Indexes for table `cmpretest_score`
--
ALTER TABLE `cmpretest_score`
  ADD UNIQUE KEY `pretestID` (`pretestID`,`raterUsername`) USING BTREE,
  ADD KEY `raterUsername` (`raterUsername`) USING BTREE;

--
-- Indexes for table `cmuser`
--
ALTER TABLE `cmuser`
  ADD PRIMARY KEY (`username`),
  ADD KEY `userGroup` (`userGroup`);

--
-- Indexes for table `cmusergroup`
--
ALTER TABLE `cmusergroup`
  ADD UNIQUE KEY `userGroup` (`userGroup`),
  ADD KEY `topic` (`postTestTopic`);

--
-- Indexes for table `freenote`
--
ALTER TABLE `freenote`
  ADD KEY `noteSectionID` (`noteSectionID`);

--
-- Indexes for table `nodeclickhistory`
--
ALTER TABLE `nodeclickhistory`
  ADD KEY `username` (`username`),
  ADD KEY `expertMapID` (`expertMapID`);

--
-- Indexes for table `posttesttopic`
--
ALTER TABLE `posttesttopic`
  ADD PRIMARY KEY (`testTopicID`);

--
-- Indexes for table `smartnote`
--
ALTER TABLE `smartnote`
  ADD PRIMARY KEY (`noteID`),
  ADD KEY `essayID` (`essayID`);

--
-- Indexes for table `smartnotesection`
--
ALTER TABLE `smartnotesection`
  ADD PRIMARY KEY (`noteSectionID`),
  ADD KEY `noteID` (`noteID`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `ainote`
--
ALTER TABLE `ainote`
  MODIFY `questionID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmalbum`
--
ALTER TABLE `cmalbum`
  MODIFY `albumID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmessay`
--
ALTER TABLE `cmessay`
  MODIFY `essayID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmessayrevision`
--
ALTER TABLE `cmessayrevision`
  MODIFY `essayRevisionID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmessayrevision_cg1`
--
ALTER TABLE `cmessayrevision_cg1`
  MODIFY `essayRevisionID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmessay_version`
--
ALTER TABLE `cmessay_version`
  MODIFY `essayVerID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmexpert`
--
ALTER TABLE `cmexpert`
  MODIFY `mapID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmexpertessay`
--
ALTER TABLE `cmexpertessay`
  MODIFY `expertEssayID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmmain`
--
ALTER TABLE `cmmain`
  MODIFY `mapID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmphoto`
--
ALTER TABLE `cmphoto`
  MODIFY `photoID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmposttest`
--
ALTER TABLE `cmposttest`
  MODIFY `posttestID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `cmpretest`
--
ALTER TABLE `cmpretest`
  MODIFY `pretestID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `posttesttopic`
--
ALTER TABLE `posttesttopic`
  MODIFY `testTopicID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `smartnote`
--
ALTER TABLE `smartnote`
  MODIFY `noteID` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `smartnotesection`
--
ALTER TABLE `smartnotesection`
  MODIFY `noteSectionID` int(11) NOT NULL AUTO_INCREMENT;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `ainote`
--
ALTER TABLE `ainote`
  ADD CONSTRAINT `ainote_ibfk_1` FOREIGN KEY (`noteSectionID`) REFERENCES `smartnotesection` (`noteSectionID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmalbum`
--
ALTER TABLE `cmalbum`
  ADD CONSTRAINT `cmalbum_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmessay`
--
ALTER TABLE `cmessay`
  ADD CONSTRAINT `cmessay_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `cmessay_ibfk_2` FOREIGN KEY (`albumID`) REFERENCES `cmalbum` (`albumID`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- Constraints for table `cmessayrevision`
--
ALTER TABLE `cmessayrevision`
  ADD CONSTRAINT `cmessayrevision_ibfk_1` FOREIGN KEY (`draftEssayID`) REFERENCES `cmessay` (`essayID`) ON DELETE SET NULL ON UPDATE CASCADE,
  ADD CONSTRAINT `cmessayrevision_ibfk_2` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmessayrevision_cg1`
--
ALTER TABLE `cmessayrevision_cg1`
  ADD CONSTRAINT `draftReference` FOREIGN KEY (`draftEssayID`) REFERENCES `cmessay` (`essayID`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `usernameReference` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmessayrevision_cg1_score`
--
ALTER TABLE `cmessayrevision_cg1_score`
  ADD CONSTRAINT `raterName` FOREIGN KEY (`raterUsername`) REFERENCES `cmadminteacher` (`username`),
  ADD CONSTRAINT `revisionCG` FOREIGN KEY (`essayRevisionID`) REFERENCES `cmessayrevision_cg1` (`essayRevisionID`);

--
-- Constraints for table `cmessayrevision_cg1_version`
--
ALTER TABLE `cmessayrevision_cg1_version`
  ADD CONSTRAINT `cmessayrevision_cg1_version_ibfk_1` FOREIGN KEY (`essayRevisionID`) REFERENCES `cmessayrevision_cg1` (`essayRevisionID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmessayrevision_cg1_view`
--
ALTER TABLE `cmessayrevision_cg1_view`
  ADD CONSTRAINT `cmessayrevision_cg1_view_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`),
  ADD CONSTRAINT `cmessayrevision_cg1_view_ibfk_2` FOREIGN KEY (`essayRevisionID`) REFERENCES `cmessayrevision_cg1` (`essayRevisionID`);

--
-- Constraints for table `cmessayrevision_score`
--
ALTER TABLE `cmessayrevision_score`
  ADD CONSTRAINT `cmessayrevision_score_ibfk_1` FOREIGN KEY (`essayRevisionID`) REFERENCES `cmessayrevision` (`essayRevisionID`),
  ADD CONSTRAINT `cmessayrevision_score_ibfk_2` FOREIGN KEY (`raterUsername`) REFERENCES `cmadminteacher` (`username`);

--
-- Constraints for table `cmessayrevision_version`
--
ALTER TABLE `cmessayrevision_version`
  ADD CONSTRAINT `cmessayrevision_version_ibfk_1` FOREIGN KEY (`essayRevisionID`) REFERENCES `cmessayrevision` (`essayRevisionID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmessayrevision_view`
--
ALTER TABLE `cmessayrevision_view`
  ADD CONSTRAINT `cmessayrevision_view_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `cmessayrevision_view_ibfk_2` FOREIGN KEY (`essayRevisionID`) REFERENCES `cmessayrevision` (`essayRevisionID`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- Constraints for table `cmessay_score`
--
ALTER TABLE `cmessay_score`
  ADD CONSTRAINT `cmessay_score_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`),
  ADD CONSTRAINT `cmessay_score_ibfk_2` FOREIGN KEY (`raterUsername`) REFERENCES `cmadminteacher` (`username`);

--
-- Constraints for table `cmessay_version`
--
ALTER TABLE `cmessay_version`
  ADD CONSTRAINT `cmessay_version_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmexpert`
--
ALTER TABLE `cmexpert`
  ADD CONSTRAINT `cmexpert_ibfk_1` FOREIGN KEY (`expertEssayID`) REFERENCES `cmexpertessay` (`expertEssayID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmexpertessay`
--
ALTER TABLE `cmexpertessay`
  ADD CONSTRAINT `cmexpertessay_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmexpertinfo`
--
ALTER TABLE `cmexpertinfo`
  ADD CONSTRAINT `cmexpertinfo_ibfk_1` FOREIGN KEY (`mapID`) REFERENCES `cmexpert` (`mapID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmmain`
--
ALTER TABLE `cmmain`
  ADD CONSTRAINT `cmmain_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmphoto`
--
ALTER TABLE `cmphoto`
  ADD CONSTRAINT `cmphoto_ibfk_1` FOREIGN KEY (`albumID`) REFERENCES `cmalbum` (`albumID`) ON DELETE CASCADE;

--
-- Constraints for table `cmposttest`
--
ALTER TABLE `cmposttest`
  ADD CONSTRAINT `cmposttest_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmposttest_score`
--
ALTER TABLE `cmposttest_score`
  ADD CONSTRAINT `cmposttest_score_ibfk_1` FOREIGN KEY (`posttestID`) REFERENCES `cmposttest` (`posttestID`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `cmposttest_score_ibfk_2` FOREIGN KEY (`raterUsername`) REFERENCES `cmadminteacher` (`username`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- Constraints for table `cmpretest`
--
ALTER TABLE `cmpretest`
  ADD CONSTRAINT `cmpretest_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `cmpretest_score`
--
ALTER TABLE `cmpretest_score`
  ADD CONSTRAINT `cmpretest_score_ibfk_1` FOREIGN KEY (`pretestID`) REFERENCES `cmpretest` (`pretestID`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `cmpretest_score_ibfk_2` FOREIGN KEY (`raterUsername`) REFERENCES `cmadminteacher` (`username`) ON DELETE SET NULL ON UPDATE CASCADE;

--
-- Constraints for table `cmuser`
--
ALTER TABLE `cmuser`
  ADD CONSTRAINT `userGroup` FOREIGN KEY (`userGroup`) REFERENCES `cmusergroup` (`userGroup`);

--
-- Constraints for table `cmusergroup`
--
ALTER TABLE `cmusergroup`
  ADD CONSTRAINT `topic` FOREIGN KEY (`postTestTopic`) REFERENCES `posttesttopic` (`testTopicID`) ON DELETE SET NULL;

--
-- Constraints for table `nodeclickhistory`
--
ALTER TABLE `nodeclickhistory`
  ADD CONSTRAINT `nodeclickhistory_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `nodeclickhistory_ibfk_2` FOREIGN KEY (`expertMapID`) REFERENCES `cmexpert` (`mapID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `smartnote`
--
ALTER TABLE `smartnote`
  ADD CONSTRAINT `referenceEssay` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`) ON DELETE CASCADE;

--
-- Constraints for table `smartnotesection`
--
ALTER TABLE `smartnotesection`
  ADD CONSTRAINT `smartNoteReference` FOREIGN KEY (`noteID`) REFERENCES `smartnote` (`noteID`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
