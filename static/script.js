// Переключение светлой и тёмной темы

// Находим кнопку переключения темы в шапке
const themeBtn = document.getElementById('theme-toggle');

// Применяем тему: вешаем класс на body
// Какая иконка видна на кнопке (солнце или луна), решает CSS
function applyTheme(theme) {
    document.body.classList.toggle('theme-dark', theme === 'dark');
}

// При загрузке сначала смотрим сохранённую тему, если её нет — системную
let currentTheme = localStorage.getItem('theme');
if (currentTheme !== 'dark' && currentTheme !== 'light') {
    currentTheme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}
applyTheme(currentTheme);

// По клику меняем тему на противоположную и запоминаем выбор
if (themeBtn) {
    themeBtn.addEventListener('click', function () {
        currentTheme = document.body.classList.contains('theme-dark') ? 'light' : 'dark';
        applyTheme(currentTheme);
        localStorage.setItem('theme', currentTheme);
    });
}

// Кнопка "Показать больше кейсов" на странице "Портфолио"

// Находим кнопку и скрытый блок с дополнительными кейсами
const toggleBtn = document.getElementById('toggle-cases');
const hiddenCases = document.getElementById('hidden-cases');

// Проверяем, что элементы есть на странице, чтобы не было ошибок
if (toggleBtn && hiddenCases) {
    // Обработчик клика по кнопке
    toggleBtn.addEventListener('click', function () {
        // Переключаем класс hidden: если класс есть — убираем, если нет — добавляем
        const isHidden = hiddenCases.classList.toggle('hidden');

        // Меняем текст кнопки в зависимости от состояния
        if (isHidden) {
            toggleBtn.textContent = 'Показать больше кейсов';
            toggleBtn.setAttribute('aria-expanded', 'false');
        } else {
            toggleBtn.textContent = 'Скрыть кейсы';
            toggleBtn.setAttribute('aria-expanded', 'true');
        }
    });
}