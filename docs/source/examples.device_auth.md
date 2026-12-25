---
description: "Получение токена Яндекс Музыки на Python через OAuth Device Flow."
---

# Получение токена через Device Flow

Пример получения OAuth-токена через OAuth Device Flow без сторонних инструментов.
Метод `device_auth` блокирующий: он ждёт, пока вы подтвердите вход на странице
Яндекса, и возвращает `OAuthToken` с полями `access_token`, `refresh_token`,
`expires_in`, `token_type`. Библиотека не хранит токен:
сохраните его сами, например в файл или базу данных.

::::{tab-set}

:::{tab-item} Синхронный

```{literalinclude} ../../examples/device_auth.py
:language: python
:caption: examples/device_auth.py
```

:::

:::{tab-item} Асинхронный

```{literalinclude} ../../examples/device_auth_async.py
:language: python
:caption: examples/device_auth_async.py
```

:::

::::
