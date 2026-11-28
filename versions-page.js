// Locale switch (как было)
function switchLocale(lang, btn) {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'he' ? 'rtl' : 'ltr';
    document.querySelectorAll('.locale-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    location.hash = '#' + lang;
    location.reload();
}
if (location.hash) {
    const lang = location.hash.replace('#', '');
    if (['en', 'ru', 'he'].includes(lang)) {
        document.documentElement.lang = lang;
        document.documentElement.dir = lang === 'he' ? 'rtl' : 'ltr';
        document.addEventListener('DOMContentLoaded', () => {
            document.querySelectorAll('.locale-btn').forEach(b => {
                if (b.textContent.trim() === ({en:'English',ru:'Русский',he:'עברית'}[lang])) {
                    document.querySelectorAll('.locale-btn').forEach(x => x.classList.remove('active'));
                    b.classList.add('active');
                }
            });
        });
    }
}

// Tab switching
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.dataset.tab;
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
            btn.classList.add('active');
            const pane = document.getElementById(targetId);
            if (pane) pane.classList.add('active');
        });
    });
});

// Кнопки языка: обработчик здесь, а не onclick= в разметке — политика CSP встроенный код не пускает (аудит 28.11.2026).
document.querySelectorAll('[data-locale]').forEach(b => {
    b.addEventListener('click', () => switchLocale(b.dataset.locale, b));
});
