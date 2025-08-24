-- Insert sample domains with correct schema
INSERT INTO domains (name, score, price, status, category, prediction, confidence, available_tlds, tld_count, created_at) VALUES
('techstartup.ai', 95, 50000, 'premium', 'AI', 'High demand for AI-related domains in 2024', 92, '.com,.net,.io', 3, datetime('now')),
('fintech.pro', 92, 75000, 'premium', 'Finance', 'Financial technology sector growing rapidly', 90, '.com,.io,.co', 3, datetime('now')),
('healthapp.io', 90, 35000, 'available', 'Health', 'Health tech applications in high demand', 88, '.com,.net,.app', 3, datetime('now')),
('cryptoexchange.co', 88, 100000, 'premium', 'Crypto', 'Cryptocurrency trading platforms trending', 85, '.com,.exchange,.co', 3, datetime('now')),
('ecommerce.guru', 85, 25000, 'available', 'Business', 'E-commerce consulting opportunities rising', 80, '.com,.shop,.store', 3, datetime('now')),
('cloudtech.dev', 93, 40000, 'premium', 'Technology', 'Cloud development services expanding', 91, '.com,.dev,.tech', 3, datetime('now')),
('aistudio.com', 91, 60000, 'premium', 'AI', 'AI development studios in high demand', 89, '.com,.studio,.ai', 3, datetime('now')),
('dataanalytics.io', 89, 45000, 'available', 'Analytics', 'Data analytics services growing fast', 87, '.com,.io,.analytics', 3, datetime('now')),
('blockchain.expert', 87, 80000, 'premium', 'Crypto', 'Blockchain expertise highly valued', 84, '.com,.expert,.blockchain', 3, datetime('now')),
('startup.fund', 94, 120000, 'premium', 'Finance', 'Startup funding platforms trending', 93, '.com,.fund,.vc', 3, datetime('now')),
('machinelearning.ai', 96, 90000, 'premium', 'AI', 'Machine learning demand at all-time high', 95, '.com,.ai,.ml', 3, datetime('now')),
('digitalbank.com', 93, 150000, 'premium', 'Finance', 'Digital banking transformation accelerating', 92, '.com,.bank,.finance', 3, datetime('now')),
('healthtech.io', 91, 55000, 'available', 'Health', 'Health technology innovation booming', 89, '.com,.io,.health', 3, datetime('now')),
('nftmarket.co', 86, 70000, 'available', 'Crypto', 'NFT marketplaces still showing strong interest', 82, '.com,.market,.nft', 3, datetime('now')),
('biztools.pro', 84, 20000, 'available', 'Business', 'Business productivity tools growing', 78, '.com,.pro,.tools', 3, datetime('now')),
('devops.guru', 88, 30000, 'available', 'Technology', 'DevOps consulting services expanding', 85, '.com,.guru,.dev', 3, datetime('now')),
('aiassistant.com', 92, 65000, 'premium', 'AI', 'AI assistants becoming mainstream', 90, '.com,.assistant,.ai', 3, datetime('now')),
('financeapp.io', 90, 40000, 'available', 'Finance', 'Personal finance apps trending', 87, '.com,.io,.app', 3, datetime('now')),
('medtech.pro', 89, 50000, 'available', 'Health', 'Medical technology advancing rapidly', 86, '.com,.pro,.med', 3, datetime('now')),
('cryptowallet.co', 87, 45000, 'available', 'Crypto', 'Crypto wallet solutions in demand', 83, '.com,.wallet,.crypto', 3, datetime('now'));

-- Insert some test users
INSERT INTO users (id, email, subscription_status, subscription_plan, created_at) VALUES
('user_test_001', 'test@example.com', 'free', 'free', datetime('now')),
('user_test_002', 'premium@example.com', 'active', 'professional', datetime('now'));

-- Update domain_rankings if the table exists
INSERT OR REPLACE INTO domain_rankings (domain_id, category, rank, score, created_at) 
SELECT id, category, ROW_NUMBER() OVER (PARTITION BY category ORDER BY score DESC), score, datetime('now')
FROM domains;