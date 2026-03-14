CREATE SCHEMA IF NOT EXISTS fudosan;

CREATE TABLE fudosan.properties (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    address TEXT NOT NULL,
    type TEXT,
    total_units INTEGER,
    built_year INTEGER,
    owner_name TEXT,
    owner_contact TEXT,
    ev_charger BOOLEAN DEFAULT FALSE,
    ev_requested BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE fudosan.residents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    property_id UUID REFERENCES fudosan.properties(id),
    unit_number TEXT NOT NULL,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    move_in_date DATE,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE fudosan.contracts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    resident_id UUID REFERENCES fudosan.residents(id),
    property_id UUID REFERENCES fudosan.properties(id),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    rent INTEGER,
    deposit INTEGER,
    key_money INTEGER,
    status TEXT DEFAULT 'active',
    reminder_sent BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE fudosan.inquiries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    resident_id UUID REFERENCES fudosan.residents(id),
    property_id UUID REFERENCES fudosan.properties(id),
    category TEXT,
    content TEXT NOT NULL,
    ai_reply TEXT,
    final_reply TEXT,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE fudosan.ev_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    property_id UUID REFERENCES fudosan.properties(id),
    contact_name TEXT,
    contact_email TEXT,
    contact_phone TEXT,
    parking_count INTEGER,
    notes TEXT,
    status TEXT DEFAULT 'new',
    created_at TIMESTAMPTZ DEFAULT NOW()
);
