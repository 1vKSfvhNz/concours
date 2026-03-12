\c concours_db

INSERT INTO plans (
    name,
    description,
    plan_type,
    price,
    currency,
    billing_period,
    billing_cycle_days,
    max_questions,
    max_concurrent_tests,
    has_analytics,
    has_custom_branding,
    has_priority_support,
    features,
    is_active,
    display_order
) VALUES (
    'Free',
    'Plan gratuit de découverte',
    'free',
    0.0,
    'XOF',
    'permanent',
    30,
    10,
    1,
    FALSE,
    FALSE,
    FALSE,
    '["Accès limité", "Support standard"]',
    TRUE,
    1
);


INSERT INTO subscriptions (
    user_id,
    plan_id,
    end_date,
    status,
    auto_renew,
    payment_method
)
VALUES (
    1,
    6,
    NOW() + INTERVAL '30 days',
    'active',
    true,
    'ORANGE_MONEY'
);
