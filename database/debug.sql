select * from cmexpert
where expertEssayID in
(SELECT expertEssayID FROM cmexpertessay WHERE essayID in (select essayID from cmessay where username='12b-26_Stanley'))