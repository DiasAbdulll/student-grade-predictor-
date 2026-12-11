# Студенттің қорытынды бағасын болжайтын ақпараттық жүйе

Автор: Абдулла Диас, группа: ______

## Мәселе

Оқытушылар студенттің сессиядан құлап қалу қаупін көбіне тым кеш, емтихан алдында ғана байқайды, ал студент өз нәтижесінің қандай факторларға байланысты екенін білмейді. Жоба студенттің сабаққа қатысуы, үй тапсырмасы, аралық бақылауы және өзге көрсеткіштері бойынша қорытынды баллды (бағаны) алдын ала болжайтын, әлсіз тұстарды көрсетіп, кеңес беретін веб-қосымшаны әзірлейді. Қосымша студенттерге, оқытушыларға және әкімшіге арналған.

## Акторлар

- Студент
- Оқытушы
- Әкімші

## Талаптар

### Функционалдық

1. Жүйе студенттің көрсеткіштерін (қатысу, өздік дайындық, алдыңғы балл, үй тапсырмасы, midterm) енгізуге мүмкіндік беруі керек
2. Жүйе қорытынды баллды (0–100) автоматты түрде болжауы керек
3. Жүйе баллды әріптік бағаға (A–F) және GPA-ға ауыстыруы керек
4. Жүйе әр фактордың нәтижеге әсерін көрсетуі және кеңес беруі керек
5. Жүйе сессиядан құлау қаупі бар студентті (балл < 50) ескертуі керек
6. Жүйе студенттер тобын CSV арқылы бір мезгілде болжауы керек
7. Жүйе болжамдар тарихын сақтауы керек

### Функционалдық емес

1. Қосымша Windows, macOS және Linux жүйелерінде орнатусыз (тек Python 3) жұмыс істеуі керек
2. Болжау 1 секундтан аз уақытта орындалуы керек
3. Модельдің дәлдігі R² ≥ 0.8 болуы керек (қазіргі нәтиже ≈ 0.87)

## Іске қосу

**Windows:** `start.bat` файлын екі рет басыңыз.
**macOS / Linux:** `start.command` файлын екі рет басыңыз.

Басқанда екі нәрсе бірден орындалады:
1. барлық өзгеріс GitHub-қа автоматты жүктеледі (Git орнатылған болса);
2. бағдарлама іске қосылып, браузер өзі ашылады.

Қажет нәрсе: Python 3 (https://www.python.org/downloads/) және Git (https://git-scm.com/downloads). Бірінші рет жүктегенде GitHub-қа кіру терезесі ашылады, одан кейін автоматты жұмыс істейді.

## Технологиялар

- Python 3 (`http.server`, `sqlite3`)
- Көп айнымалы сызықтық регрессия (өз имплементациясы)
- HTML + CSS + JavaScript

## Диаграммалар

### 1. Use Case

[![Use Case](diagrams/01-usecase.png)](diagrams/01-usecase.png)

### 2. Class

[![Class](diagrams/02-class.png)](diagrams/02-class.png)

### 3. Activity: Бағаны болжау (жолақтармен)

Диаграммада екі жолақ (swimlane) бар: **Студент** (деректерді енгізу, нәтижені қарау) және **Жүйе** (тексеру `validate(values)`, болжау `predict(x)`, есептеу, сақтау `save(prediction)`, нәтижені көрсету).

[![Activity](diagrams/03-activity.png)](diagrams/03-activity.png)

### 4. Sequence: Бағаны болжау (нөмірленген)

Хабарламалар 1–10 деп нөмірленген және әдіс түрінде жазылған: `enterValues(values)`, `predict(values)`, `validate(values)`, `predict(x)`, `toGrade(score)`, `explain(x)`, `save(prediction)`, `showResult(result)`.

[![Sequence](diagrams/04-sequence.png)](diagrams/04-sequence.png)

### 5. ER диаграммасы (5 кесте, қарға табаны)

[![ER](diagrams/05-er.png)](diagrams/05-er.png)

Кестелер: `users`, `students`, `subjects`, `grades`, `predictions`. Схема — [`db/schema.sql`](db/schema.sql) (әр кестеде 5 тест жазба бар), сұраулар — [`db/queries.sql`](db/queries.sql) (5 сұрау, JOIN және GROUP BY). Қосымша бірінші рет қосылғанда `data/university.db` файлын осы схема бойынша өзі жасайды.

### 5. C4 Context

[![C4 Context](diagrams/05-c4-context.png)](diagrams/05-c4-context.png)

### 5. C4 Container

[![C4 Container](diagrams/05-c4-container.png)](diagrams/05-c4-container.png)

## 6-жұмыс: UI, паттерн, тесттер, сапа

### UI экрандары (8 экран + дизайн-жүйе)

Экрандар `diagrams/ui/` ішінде (PNG және Figma-ға импорттауға болатын SVG). Батырмалар байланысы және Figma прототипінің сілтемесі — [`prototype.txt`](prototype.txt).

| | | |
|---|---|---|
| ![Кіру](diagrams/ui/01-login.png) | ![Басты бет](diagrams/ui/02-dashboard.png) | ![Болжау](diagrams/ui/03-predict.png) |
| ![Нәтиже](diagrams/ui/04-result.png) | ![CSV](diagrams/ui/05-batch.png) | ![Тарих](diagrams/ui/06-history.png) |
| ![Студенттер](diagrams/ui/07-students.png) | ![Баптаулар](diagrams/ui/08-settings.png) | ![Дизайн-жүйе](diagrams/ui/00-design-system.png) |

### Паттерн (Strategy)

Код: [`code/strategy.py`](code/strategy.py), демо: `python code/demo.py`. Қай SOLID принципі қолданылғаны, STRIDE бойынша 6 қауіп және 2 өнімділік талабы — [`docs/quality.md`](docs/quality.md).

### Тесттер

14 тест-кейс (4-еуі негативті): [`docs/tests.md`](docs/tests.md). Автоматты іске қосу: `python tests/test_app.py`.
