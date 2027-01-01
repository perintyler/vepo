-- Synthetic scenario. Identifiers after @ denote immutable versions.
-- Ticks are logical. All assertions are open-ended until explicitly defeated.
CREATE TABLE event(eid TEXT PRIMARY KEY, tick INTEGER, kind TEXT, who TEXT, model TEXT,
                   turn_ref TEXT, change_rev TEXT);
CREATE TABLE port(eid TEXT REFERENCES event, role TEXT, slot INTEGER, state TEXT,
                  PRIMARY KEY(eid,role,slot));
CREATE TABLE assertion(id TEXT PRIMARY KEY, subject TEXT, predicate TEXT, object TEXT,
                       valid INTEGER, recorded INTEGER, source TEXT, method TEXT,
                       interpretation TEXT, family TEXT);
CREATE TABLE defeat(target TEXT REFERENCES assertion, valid INTEGER, recorded INTEGER,
                    authority TEXT, reason TEXT);
CREATE TABLE probe(run_id TEXT, candidate TEXT, harness TEXT, env TEXT, x INTEGER, y INTEGER,
                   recorded INTEGER, PRIMARY KEY(run_id,x));
CREATE INDEX subject_lookup ON assertion(subject,predicate,recorded);
CREATE INDEX reverse_lookup ON assertion(object,predicate,recorded);
CREATE INDEX target_lookup ON defeat(target,recorded);

INSERT INTO event VALUES
 ('eA',2,'edit','agentA','modelX@7','opaque-1','lower@1'),
 ('eB',2,'edit','agentB','modelY@2','opaque-2','upper@1'),
 ('eM',3,'combine','integrator',NULL,NULL,'bundle@1'),
 ('eS',4,'split','integrator',NULL,NULL,'bundle@2'),
 ('eC',5,'save','observer',NULL,NULL,NULL),
 ('eP',6,'approve','reviewer',NULL,NULL,NULL);
INSERT INTO port VALUES
 ('eA','in',1,'base'), ('eA','out',1,'clamped'),
 ('eB','in',1,'base'), ('eB','out',1,'clamped'),
 ('eM','in',1,'clamped'), ('eM','in',2,'clamped'),
 ('eM','in',3,'tests'), ('eM','out',1,'PR@1'),
 ('eS','in',1,'PR@1'), ('eS','out',1,'impl@1'), ('eS','out',2,'cases@1'),
 ('eC','in',1,'impl@1'), ('eC','out',1,'withCopy@1'),
 ('eP','in',1,'impl@1'), ('eP','in',2,'cases@1');

-- "norm" names the behavior of one public entry point. eC contains a second,
-- unannotated occurrence in a preview. No observed copy operation.
INSERT INTO assertion VALUES
 ('a','norm','requires','A@1',1,1,'Ada','ticket','floor negatives','reqA'),
 ('b','norm','requires','B@1',1,1,'Bo','ticket','cap overflow','reqB'),
 ('d1','norm','requires','ADR@1',1,1,'council','ratified','cap overflow','adr'),
 ('d2','norm','requires','ADR@2',8,9,'council','ratified','return overflow intact','adr'),
 ('neutral','norm','requires','contract@1',1,1,'owner','ratified','preserve 0 and 1','core'),
 ('m1','eA','declares','A@1',2,2,'agentA','tool argument','stated reason','a'),
 ('m2','eB','declares','B@1',2,2,'agentB','tool argument','stated reason','b'),
 ('i1','eM#1','used','eA#1',3,3,'integrator','receipt','input slot','m'),
 ('i2','eM#2','used','eB#1',3,3,'integrator','receipt','input slot','m'),
 ('f1','impl@1/norm','selected','PR@1/norm',4,4,'integrator','receipt','slice','split'),
 ('f2','cases@1/test','selected','PR@1/test',4,4,'integrator','receipt','slice','split'),
 ('l1','impl@1/norm','implements','norm',4,4,'owner','binding','confirmed scope','scope'),
 ('l2','impl@1/norm','addresses','A@1',4,4,'integrator','declared','review link','m'),
 ('l3','impl@1/norm','addresses','B@1',4,4,'integrator','declared','review link','m'),
 ('r1','eP','ratifies','review@1',6,6,'reviewer','comment','both split views together','r'),
 ('r2','review@1','cites','ADR@1',6,6,'reviewer','comment','explicit citation','r'),
 ('r3','review@1','cites','old',6,6,'reviewer','comment','run record','r'),
 ('n1','review@1','note','note@1',6,6,'reviewer','text','keep existing boundaries','n'),
 ('n2','review@1','note','note@2',6,11,'reviewer','correction','public entry only','n'),
 ('h','withCopy@1/preview','implements','norm',5,5,'matcher','string equality','1.0 exact text only','text'),
 ('s','withCopy@1/preview','implements','norm',5,5,'agentA','self-report','0.98 uncalibrated','text'),
 ('t','withCopy@1/preview','implements','norm',5,5,'bot-summary','quotes s','0.98 uncalibrated','text'),
 ('u','withCopy@1/preview','disputes','norm',5,7,'reader','comment','might be independent','question');
INSERT INTO defeat VALUES
 ('d1',8,9,'council','reversal'),
 ('b',10,10,'Bo','withdrawal'),
 ('n1',6,11,'reviewer','retroactive correction'),
 ('s',12,12,'agentA','withdrawn'),
 ('t',12,12,'bot-summary','withdrawn source');

-- Fixed synthetic run. The input set is deliberately incomplete.
INSERT INTO probe VALUES ('old','clamp','suite@1','desktop',-1,0,5),
                         ('old','clamp','suite@1','desktop',2,1,5);

-- Two legitimate projections of the same event relation.
CREATE VIEW arrows AS SELECT DISTINCT i.state AS src,o.state AS dst
 FROM event e JOIN port i USING(eid) JOIN port o USING(eid)
 WHERE kind='edit' AND i.role='in' AND o.role='out';
CREATE VIEW attempts AS SELECT i.state AS src,o.state AS dst,e.eid,who,model,change_rev,
 a.object AS stated_goal FROM event e JOIN port i USING(eid) JOIN port o USING(eid)
 JOIN assertion a ON a.subject=e.eid AND a.predicate='declares'
 WHERE kind='edit' AND i.role='in' AND o.role='out';
