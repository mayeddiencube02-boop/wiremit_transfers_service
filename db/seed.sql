


INSERT INTO customers (full_name, email) VALUES
    ('Kelvin Moyo',     'kelvin@example.com'),
    ('Rutendo Chivunga',  'rutendo@example.com'),
    ('Eddie Ncube',     'eddie@example.com'),
    ('Naomi Matavire',      'naomi@example.com');   -- never sends a transfer (query c)

INSERT INTO recipients (customer_id, full_name, phone) VALUES
    (1, 'Tariro Moyo',      '+263781000001'),
    (1, 'Blessing Moyo',    '+263781000002'),
    (2, 'Kudzai Chikwanha', '+263781000003'),
    (3, 'Nyasha Ncube',     '+263781000004');

INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES

    (1, 1,  100.00,  3.00,  103.00, 'PAID',      NOW() - INTERVAL '40 days'),
    (1, 1,   50.00,  2.00,   52.00, 'PENDING',   NOW() - INTERVAL '3 hours'),
    (1, 2,  250.00,  7.50,  257.50, 'FAILED',    NOW() - INTERVAL '5 hours'),
    (1, 2,   10.00,  2.00,   12.00, 'PENDING',   NOW() - INTERVAL '30 minutes'),
    (2, 3,  500.00, 15.00,  515.00, 'PAID',      NOW() - INTERVAL '8 hours'),
    (2, 3, 1000.00, 30.00, 1030.00, 'PENDING',   NOW() - INTERVAL '26 hours'),
    (2, 3,   66.67,  2.00,   68.67, 'CANCELLED', NOW() - INTERVAL '4 hours'),
    (3, 4,  200.00,  6.00,  206.00, 'PAID',      NOW() - INTERVAL '45 days'),
    (3, 4,   75.00,  2.25,   77.25, 'PENDING',   NOW() - INTERVAL '90 minutes'),
    (3, 4,  400.00, 12.00,  412.00, 'PAID',      NOW() - INTERVAL '12 hours');
