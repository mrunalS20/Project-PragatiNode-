CREATE TABLE IF NOT EXISTS schemes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT,
    description TEXT,
    eligibility TEXT,
    benefits TEXT,
    icon_class TEXT
);

CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scheme_id INTEGER,
    username TEXT,
    full_name TEXT,
    id_proof TEXT,
    status TEXT DEFAULT 'Pending',
    applied_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (scheme_id) REFERENCES schemes (id)
);

INSERT INTO schemes (title, category, description, eligibility, benefits, icon_class) VALUES 
('Solar Subsidy 2026', 'Energy', 'Get 40% subsidy on rooftop solar.', 'Homeowners', 'Reduced bills', 'bi-sun-fill'),
('Startup Grant', 'Economy', 'Seed funding for new tech.', 'DPIIT Startups', '₹50L Grant', 'bi-rocket-takeoff-fill');