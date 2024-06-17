-- phpMyAdmin SQL Dump
-- version 5.2.0
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jun 17, 2024 at 02:22 PM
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
-- Database: `test`
--

-- --------------------------------------------------------

--
-- Table structure for table `ainote`
--

CREATE TABLE `ainote` (
  `noteSectionID` int(11) DEFAULT NULL,
  `questionID` int(11) NOT NULL,
  `question` text DEFAULT NULL,
  `answer` text DEFAULT NULL,
  `response` text NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmalbum`
--

CREATE TABLE `cmalbum` (
  `albumID` int(11) NOT NULL,
  `username` char(32) DEFAULT NULL,
  `albumName` text DEFAULT 'my album',
  `dateCreated` timestamp NOT NULL DEFAULT current_timestamp(),
  `status` char(32) NOT NULL DEFAULT 'working'
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `cmessay`
--

CREATE TABLE `cmessay` (
  `essayID` int(11) NOT NULL,
  `username` char(32) DEFAULT NULL,
  `essayStatus` char(32) DEFAULT 'working',
  `albumID` int(11) DEFAULT NULL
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
  `essayID` int(11) DEFAULT NULL,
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
-- Table structure for table `cmguidedinteraction`
--

CREATE TABLE `cmguidedinteraction` (
  `guidedInteractionID` int(11) NOT NULL,
  `essayID` int(11) DEFAULT NULL,
  `question` text DEFAULT NULL,
  `answer` text DEFAULT NULL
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
-- Table structure for table `cmuser`
--

CREATE TABLE `cmuser` (
  `username` char(32) NOT NULL,
  `userType` char(32) DEFAULT NULL,
  `userTheme` varchar(32) DEFAULT 'light'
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
  ADD KEY `essayID` (`essayID`);

--
-- Indexes for table `cmexpertinfo`
--
ALTER TABLE `cmexpertinfo`
  ADD KEY `mapID` (`mapID`);

--
-- Indexes for table `cmguidedinteraction`
--
ALTER TABLE `cmguidedinteraction`
  ADD PRIMARY KEY (`guidedInteractionID`),
  ADD KEY `essayID` (`essayID`);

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
-- Indexes for table `cmuser`
--
ALTER TABLE `cmuser`
  ADD PRIMARY KEY (`username`);

--
-- Indexes for table `freenote`
--
ALTER TABLE `freenote`
  ADD KEY `noteSectionID` (`noteSectionID`);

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
-- AUTO_INCREMENT for table `cmguidedinteraction`
--
ALTER TABLE `cmguidedinteraction`
  MODIFY `guidedInteractionID` int(11) NOT NULL AUTO_INCREMENT;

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
  ADD CONSTRAINT `ainote_ibfk_1` FOREIGN KEY (`noteSectionID`) REFERENCES `smartnotesection` (`noteSectionID`);

--
-- Constraints for table `cmalbum`
--
ALTER TABLE `cmalbum`
  ADD CONSTRAINT `cmalbum_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`);

--
-- Constraints for table `cmessay`
--
ALTER TABLE `cmessay`
  ADD CONSTRAINT `cmessay_ibfk_1` FOREIGN KEY (`username`) REFERENCES `cmuser` (`username`),
  ADD CONSTRAINT `cmessay_ibfk_2` FOREIGN KEY (`albumID`) REFERENCES `cmalbum` (`albumID`);

--
-- Constraints for table `cmessay_version`
--
ALTER TABLE `cmessay_version`
  ADD CONSTRAINT `cmessay_version_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`);

--
-- Constraints for table `cmexpert`
--
ALTER TABLE `cmexpert`
  ADD CONSTRAINT `cmexpert_ibfk_1` FOREIGN KEY (`expertEssayID`) REFERENCES `cmexpertessay` (`expertEssayID`);

--
-- Constraints for table `cmexpertessay`
--
ALTER TABLE `cmexpertessay`
  ADD CONSTRAINT `cmexpertessay_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`);

--
-- Constraints for table `cmexpertinfo`
--
ALTER TABLE `cmexpertinfo`
  ADD CONSTRAINT `cmexpertinfo_ibfk_1` FOREIGN KEY (`mapID`) REFERENCES `cmexpert` (`mapID`);

--
-- Constraints for table `cmguidedinteraction`
--
ALTER TABLE `cmguidedinteraction`
  ADD CONSTRAINT `cmguidedinteraction_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`);

--
-- Constraints for table `cmmain`
--
ALTER TABLE `cmmain`
  ADD CONSTRAINT `cmmain_ibfk_1` FOREIGN KEY (`essayID`) REFERENCES `cmessay` (`essayID`);

--
-- Constraints for table `cmphoto`
--
ALTER TABLE `cmphoto`
  ADD CONSTRAINT `cmphoto_ibfk_1` FOREIGN KEY (`albumID`) REFERENCES `cmalbum` (`albumID`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
