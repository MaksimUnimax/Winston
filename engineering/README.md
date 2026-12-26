# Пересборка Paw160 J16

[К проекту](../README.md) · [Геометрия, параметры и тесты](../Paw160-J16/src) · [Протокол измерений](../docs/bench.md)

Простой контроль комплекта запускается из корня репозитория без сторонних библиотек.

```bash
python3 scripts/verify.py
```

Для полной сборки проверены Linux, Python 3.12, Blender 4.3.2, Node.js 24, утилита pdftoppm из Poppler и шрифты DejaVu Sans и Mono в системном каталоге /usr/share/fonts/truetype/dejavu. Python-зависимости перечислены в [requirements.txt](requirements.txt).

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r engineering/requirements.txt
python3 engineering/build.py --cad --render --dest build/run-01
```

Укажите новый каталог для каждого запуска. Исходная папка с материалами остаётся без изменений. Рабочие файлы, расчёты и промежуточные модели будут в work, готовые файлы в out. Не публикуйте рабочую папку целиком. Запуск без --cad использует готовую геометрию, без --render используются три готовых вида. Скрипт не подключает моторы, не запускает печать и не запрашивает цены с сервера.

| Этап | Исходники |
|---|---|
| Геометрия, сечения и виды | [paw.py](../Paw160-J16/src/paw.py), [sections.py](../Paw160-J16/src/sections.py), [render.py](render.py) |
| Проверка STEP и STL, ручная раскладка | [checkstep.py](checkstep.py), [plate.py](../Paw160-J16/src/plate.py) |
| Сценарии | [check.py](../Paw160-J16/src/check.py), [stance.py](../Paw160-J16/src/stance.py), [mesh_pair.py](../Paw160-J16/src/mesh_pair.py), [weights.py](../Paw160-J16/src/weights.py) |
| Страницы и таблицы | [shop.py](shop.py), [app.py](app.py), [шаблон](app.tpl), [инструменты](toolkit/build.py) |
| Листы и архив | [book.py](book.py), [template.py](template.py), [hero.py](hero.py), [pack.py](pack.py) |

Снимки цен в cards.json и toolkit/prices.json относятся к указанным позициям. Для пересборки не нужны ключи API. У J16 графика использует геометрию из CAD. Старый концепт корпуса в Blender — отдельная иллюстрация.

При повторном экспорте могут отличаться отметки времени, идентификаторы DXF, порядок блоков оформления STEP, сжатие архивов и результат рендера. Для сравнения проверяйте геометрию, отчёт step.txt, XML внутри 3MF и таблицы. Скрипт verify.py проверяет именно опубликованную пару архивов и соответствующие файлы этой ревизии. После конструктивных изменений нужно пересмотреть зависимые чертежи, документацию и проверки.
