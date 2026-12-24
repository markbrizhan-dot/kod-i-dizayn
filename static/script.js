// Переключение светлой и тёмной темы

// Находим кнопку с иконкой солнца/луны
const themeBtn = document.getElementById('theme-toggle');

// Применяем тему: добавляем или убираем класс theme-dark у body
function applyTheme(theme) {
    document.body.classList.toggle('theme-dark', theme === 'dark');
}

// При загрузке страницы: берём сохранённую тему, если её нет - смотрим настройку системы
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
        // Переключаем класс hidden: если класс есть - убираем, если нет - добавляем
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

// Всплывающие сообщения (flash) сами исчезают через 4 секунды.
// Сообщения об ошибках (flash-error) не исчезают, чтобы их точно заметили
const flashMessages = document.querySelectorAll('.flash:not(.flash-error)');

flashMessages.forEach(function (message) {
    // через 4 секунды запускаем плавное исчезновение (opacity в style.css)
    setTimeout(function () {
        message.classList.add('flash-hide');
    }, 4000);

    // когда анимация закончилась - убираем сообщение со страницы совсем
    setTimeout(function () {
        message.remove();
    }, 4500);
});

// Лайки и дизлайки: голос ставится и убирается без перезагрузки страницы.
// Клик по кнопке отправляет fetch, сервер возвращает новые счетчики,
// и мы обновляем цифры и подсветку кнопок прямо на странице
const voteButtons = document.querySelectorAll('form[data-review] .vote-btn');

voteButtons.forEach(function (btn) {
    btn.addEventListener('click', function (event) {
        // отменяем обычную отправку формы, чтобы страница не перезагружалась
        event.preventDefault();

        const form = btn.closest('form');
        const reviewId = form.getAttribute('data-review');
        // значение голоса лежит в скрытом поле vote внутри формы
        const voteValue = form.querySelector('input[name="vote"]').value;

        fetch(form.action, {
            method: 'POST',
            headers: {
                'X-Requested-With': 'fetch',
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: 'vote=' + encodeURIComponent(voteValue)
        })
            .then(function (response) { return response.json(); })
            .then(function (data) {
                updateVoteButtons(reviewId, data);
            })
            .catch(function () {
                // если fetch не сработал - отправляем форму обычным способом
                form.submit();
            });
    });
});

// обновляем цифры и подсветку обеих кнопок одного отзыва
function updateVoteButtons(reviewId, data) {
    const likeBtn = document.querySelector('form[data-review="' + reviewId + '"][data-vote="1"] .vote-btn');
    const dislikeBtn = document.querySelector('form[data-review="' + reviewId + '"][data-vote="-1"] .vote-btn');

    likeBtn.querySelector('.vote-count').textContent = data.likes;
    dislikeBtn.querySelector('.vote-count').textContent = data.dislikes;

    likeBtn.classList.toggle('voted', data.my_vote === 1);
    dislikeBtn.classList.toggle('voted', data.my_vote === -1);
}

// Редактирование отзыва и ответа прямо на странице отзывов.
// Кнопка-карандаш показывает спрятанную форму, кнопка Отмена ее прячет
const editToggles = document.querySelectorAll('.edit-toggle');

editToggles.forEach(function (btn) {
    btn.addEventListener('click', function () {
        // в data-target лежит id формы, которую надо показать или спрятать
        const formBox = document.getElementById(btn.getAttribute('data-target'));
        if (formBox) {
            formBox.classList.toggle('hidden');
        }
    });
});

// кнопка Отмена внутри формы редактирования прячет эту форму
const editCancels = document.querySelectorAll('.edit-cancel');

editCancels.forEach(function (btn) {
    btn.addEventListener('click', function () {
        const formBox = btn.closest('.review-edit-form, .reply-edit-form');
        if (formBox) {
            formBox.classList.add('hidden');
        }
    });
});