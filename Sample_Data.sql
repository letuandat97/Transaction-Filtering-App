-- DROP & CREATE TABLES
DROP TABLE IF EXISTS watchlist_hits;
DROP TABLE IF EXISTS swift_messages;

CREATE TABLE swift_messages (
    id SERIAL PRIMARY KEY,
    swift_id VARCHAR(20) NOT NULL,
    message_type VARCHAR(10) NOT NULL,
    sender VARCHAR(100),
    amount NUMERIC(15,2),
    date TIMESTAMP,
    content TEXT,
    raw_message TEXT,
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE watchlist_hits (
    id SERIAL PRIMARY KEY,
    swift_message_id INT REFERENCES swift_messages(id) ON DELETE CASCADE,
    watchlist_name VARCHAR(100),
    entity VARCHAR(100),
    hit_detail TEXT,
    score INT
);

-- INSERT SWIFT MESSAGES (realistic)
INSERT INTO swift_messages (swift_id, message_type, sender, amount, date, content, raw_message, status, created_at)
SELECT
    'TX' || LPAD(g::text, 4, '0') AS swift_id,
    CASE WHEN g % 3 = 0 THEN 'MT103'
         WHEN g % 3 = 1 THEN 'MT202'
         ELSE 'MT299' END AS message_type,
    CASE WHEN g % 5 = 0 THEN 'JPMORGAN CHASE'
         WHEN g % 5 = 1 THEN 'CITI BANK'
         WHEN g % 5 = 2 THEN 'HSBC'
         WHEN g % 5 = 3 THEN 'BNP PARIBAS'
         ELSE 'DBS BANK' END AS sender,
    ROUND((1000 + random() * 50000)::numeric,2) AS amount,
    NOW() - (g || ' days')::interval AS date,
    'Payment for invoice #' || (1000+g) AS content,
    -- raw SWIFT realistic
    ':20:' || 'TX' || LPAD(g::text, 4, '0') || E'\n' ||
    ':32A:' || TO_CHAR(NOW() - (g || ' days')::interval,'YYMMDD') || 'USD' || ROUND((1000 + random() * 50000)::numeric,2) || E'\n' ||
    ':50K:' || CASE WHEN g % 2=0 THEN 'John Doe' ELSE 'ACME Corp' END || E'\n' ||
    ':59:' || CASE WHEN g % 2=0 THEN 'Jane Smith' ELSE 'XYZ Ltd' END || E'\n' ||
    ':70:Invoice ' || (1000+g) || ' Payment' || E'\n' ||
    ':71A:OUR' AS raw_message,
    'Pending Review' AS status,
    NOW() - (g || ' hours')::interval AS created_at
FROM generate_series(1,20) AS g;

-- INSERT WATCHLIST HITS (3-5 per SWIFT)
DO $$
DECLARE
    msg_id INT;
    num_hits INT;
    i INT;
    watchlists TEXT[] := ARRAY['OFAC SDN List','UN Sanctions','PEP List','FATF High Risk','Internal Watchlist'];
    entities TEXT[] := ARRAY['John Doe','Jane Smith','ACME Corp','XYZ Ltd','Global Holdings','Mike Johnson','Samantha Lee'];
BEGIN
    FOR msg_id IN 1..20 LOOP
        num_hits := 3 + FLOOR(random()*3)::INT;
        FOR i IN 1..num_hits LOOP
            INSERT INTO watchlist_hits (swift_message_id, watchlist_name, entity, hit_detail, score)
            VALUES (
                msg_id,
                watchlists[1 + FLOOR(random()*ARRAY_LENGTH(watchlists,1))::INT],
                entities[1 + FLOOR(random()*ARRAY_LENGTH(entities,1))::INT],
                'Name match: ' || (50 + FLOOR(random()*50)) || '%; Partial address match',
                50 + FLOOR(random()*50)::INT
            );
        END LOOP;
    END LOOP;
END $$;
