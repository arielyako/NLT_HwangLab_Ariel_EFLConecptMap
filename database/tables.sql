CREATE TABLE cmuser(
    username char(32), 
    userType char(32),
    userTheme varchar(32) default "light",
    PRIMARY KEY (username)
)

CREATE TABLE cmalbum(
    albumID int NOT NULL AUTO_INCREMENT,
    username char(32),
    albumName text default "my album",
    dateCreated timestamp not null default current_timestamp,
    status char(32) default "working",
    PRIMARY KEY (albumID),
    FOREIGN KEY (username) references cmuser(username)
)

CREATE TABLE cmphoto(
    photoID int NOT NULL AUTO_INCREMENT,
    albumID int,
    photoDescription_byModel text,
    photoDescription_byStudent text,
    photoDirectory text,
    cover char(5) default "False",
    PRIMARY KEY (photoID),
    FOREIGN KEY (albumID) references cmalbum(albumID)
)

CREATE TABLE cmessay(
    essayID int NOT NULL AUTO_INCREMENT,
    username char(32),
    essayStatus char(32) default "working",
    albumID int(11),
    PRIMARY KEY (essayID),
    FOREIGN KEY (username) references cmuser(username),
    FOREIGN KEY (albumID) references cmalbum(albumID)
)

CREATE TABLE cmessay_version(
    essayVerID int not null AUTO_INCREMENT,
    essayID int,
    essayTitle text, 
    essayContent longtext,
    lastModified timestamp not null default current_timestamp,
    PRIMARY KEY (essayVerID),
    FOREIGN KEY (essayID) references cmessay(essayID)
)

CREATE TABLE cmguidedinteraction(
    guidedInteractionID int NOT NULL AUTO_INCREMENT,
    essayID int,
    question text,
    answer text,
    PRIMARY KEY (guidedInteractionID),
    FOREIGN KEY (essayID) references cmessay(essayID)
)

CREATE TABLE cmmain(
    mapID int NOT NULL AUTO_INCREMENT,
    essayID int,
    mapData json,
    PRIMARY KEY (mapID),
    FOREIGN KEY (essayID) references cmessay(essayID)
)

CREATE TABLE cmexpertessay(
    essayID int,
    expertEssayID int NOT NULL AUTO_INCREMENT,
    expertEssayContent text,
    PRIMARY KEY (expertEssayID),
    FOREIGN KEY (essayID) references cmessay(essayID)
)

CREATE TABLE cmexpert(
    mapID int NOT NULL AUTO_INCREMENT,
    expertEssayID int,
    mapData json,
    PRIMARY KEY (mapID),
    FOREIGN KEY (expertEssayID) references cmexpertessay(expertEssayID)
)

CREATE TABLE cmexpertinfo(
    mapID int,
    nodeID char,
    nodeName char,
    nodeInfo text,
    FOREIGN KEY (mapID) references cmexpert(mapID)
)
