CREATE TABLE claim (
    id VARCHAR(255) PRIMARY KEY,
    original_text TEXT NOT NULL,
    submitted_by VARCHAR(255) NOT NULL,
    claim_type VARCHAR(50),
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sub_claim (
    id VARCHAR(255) PRIMARY KEY,
    claim_id VARCHAR(255) REFERENCES claim(id),
    atomic_text TEXT NOT NULL
);

CREATE TABLE evidence (
    id VARCHAR(255) PRIMARY KEY,
    sub_claim_id VARCHAR(255) REFERENCES sub_claim(id),
    source_url TEXT NOT NULL,
    excerpt TEXT NOT NULL,
    reliability_tier VARCHAR(50) NOT NULL,
    submitted_by VARCHAR(255) NOT NULL,
    retrieval_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE verification_round (
    id VARCHAR(255) PRIMARY KEY,
    sub_claim_id VARCHAR(255) REFERENCES sub_claim(id),
    verifier_argument TEXT NOT NULL,
    skeptic_argument TEXT NOT NULL
);

CREATE TABLE synthesis_verdict (
    id VARCHAR(255) PRIMARY KEY,
    claim_id VARCHAR(255) REFERENCES claim(id),
    final_confidence_grade VARCHAR(50) NOT NULL,
    synthesis_summary TEXT NOT NULL
);

CREATE TABLE contributor_trust_score (
    contributor_id VARCHAR(255) PRIMARY KEY,
    trust_weight FLOAT DEFAULT 1.0,
    successful_submissions INT DEFAULT 0
);
