# Вход и регистрация через МАКС (06.12.2026)
Бот «EAGLES Вход» @id312821386151_1_bot (токен: Lockbox login-max, секрет вебхука: login-max-hook).
Схема: сайт → max_start → ссылка на бота ?start=ключ → «Начать» → бот шлёт код в МАКС → код вводится на сайте → max_verify.
Вход по ID: login_request шлёт код в МАКС, если у человека привязан МАКС (колонка 18 MaxId в users), иначе на почту как раньше.
ПИН: pin_rec_request шлёт код в МАКС.
Патчи (с проверкой якорей): p_max_server.py, p_max_index.py, p_max_index_html.py. Выкладка: deploy-max.sh prep|go|hook|page.
Проверено на заглушке базы: test-server.js (16 проверок) и браузер (Playwright).
