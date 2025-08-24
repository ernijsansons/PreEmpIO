-- Insert sample domains for testing
INSERT INTO domains (name, category, ai_score, description, status, created_at, updated_at) VALUES
('techstartup.ai', 'AI', 95, 'Premium AI startup domain with high commercial value', 'available', datetime('now'), datetime('now')),
('fintech.pro', 'Finance', 92, 'Professional fintech domain perfect for financial services', 'available', datetime('now'), datetime('now')),
('healthapp.io', 'Health', 90, 'Modern health application domain with broad appeal', 'available', datetime('now'), datetime('now')),
('cryptoexchange.co', 'Crypto', 88, 'High-value cryptocurrency exchange domain', 'available', datetime('now'), datetime('now')),
('ecommerce.guru', 'Business', 85, 'Expert-level ecommerce domain for online retail', 'available', datetime('now'), datetime('now')),
('cloudtech.dev', 'Technology', 93, 'Developer-focused cloud technology domain', 'available', datetime('now'), datetime('now')),
('aistudio.com', 'AI', 91, 'Premium AI studio domain for machine learning companies', 'available', datetime('now'), datetime('now')),
('dataanalytics.io', 'Analytics', 89, 'Professional data analytics domain', 'available', datetime('now'), datetime('now')),
('blockchain.expert', 'Crypto', 87, 'Expert blockchain consulting domain', 'available', datetime('now'), datetime('now')),
('startup.fund', 'Finance', 94, 'High-value startup funding domain', 'available', datetime('now'), datetime('now')),
('machinelearning.ai', 'AI', 96, 'Premium machine learning domain', 'available', datetime('now'), datetime('now')),
('digitalbank.com', 'Finance', 93, 'Professional digital banking domain', 'available', datetime('now'), datetime('now')),
('healthtech.io', 'Health', 91, 'Modern health technology domain', 'available', datetime('now'), datetime('now')),
('nftmarket.co', 'Crypto', 86, 'NFT marketplace domain with commercial potential', 'available', datetime('now'), datetime('now')),
('biztools.pro', 'Business', 84, 'Professional business tools domain', 'available', datetime('now'), datetime('now')),
('devops.guru', 'Technology', 88, 'Expert DevOps consulting domain', 'available', datetime('now'), datetime('now')),
('aiassistant.com', 'AI', 92, 'AI assistant domain with broad market appeal', 'available', datetime('now'), datetime('now')),
('financeapp.io', 'Finance', 90, 'Modern finance application domain', 'available', datetime('now'), datetime('now')),
('medtech.pro', 'Health', 89, 'Professional medical technology domain', 'available', datetime('now'), datetime('now')),
('cryptowallet.co', 'Crypto', 87, 'Cryptocurrency wallet domain', 'available', datetime('now'), datetime('now'));

-- Update rankings
INSERT OR REPLACE INTO domain_rankings (domain_id, category, rank, score, created_at) 
SELECT id, category, ROW_NUMBER() OVER (PARTITION BY category ORDER BY ai_score DESC), ai_score, datetime('now')
FROM domains;

-- Insert overall rankings
INSERT OR REPLACE INTO domain_rankings (domain_id, category, rank, score, created_at)
SELECT id, 'overall', ROW_NUMBER() OVER (ORDER BY ai_score DESC), ai_score, datetime('now')
FROM domains;