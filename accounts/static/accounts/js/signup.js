(function () {
    var form = document.getElementById('signup-form');
    if (!form) return;

    var steps = [].slice.call(form.querySelectorAll('.step'));
    var last = steps.length - 1;
    var bars = document.querySelectorAll('.steps-nav span');
    var title = document.querySelector('.step-title');
    var stops = document.querySelectorAll('.route-svg .stop');
    var next = form.querySelector('.btn-next');
    var back = form.querySelector('.btn-back');
    var submit = form.querySelector('button[type=submit]');
    var cur = 0;

    /* ---------- ابزارها ---------- */
    function norm(s) {   // ارقام فارسی/عربی -> انگلیسی
        return s.replace(/[\u06F0-\u06F9\u0660-\u0669]/g, function (d) {
            var c = d.charCodeAt(0);
            return c >= 1776 ? c - 1776 : c - 1632;
        });
    }
    function el(name) { return document.getElementById('id_' + name); }

    function validNC(c) {   // همان الگوریتم کد ملی سمت سرور
        if (!/^\d{10}$/.test(c) || /^(\d)\1{9}$/.test(c)) return false;
        var s = 0, i;
        for (i = 0; i < 9; i++) s += c[i] * (10 - i);
        var r = s % 11, k = +c[9];
        return r < 2 ? k === r : k === 11 - r;
    }
    function req(msg) { return function (v) { return v.trim() ? '' : msg; }; }

    var RULES = {
        first_name: req('نام را وارد کنید.'),
        last_name: req('نام خانوادگی را وارد کنید.'),
        nationalCode: function (v) { return !v || validNC(v) ? '' : 'کد ملی معتبر نیست.'; },
        phone: function (v) { return /^09\d{9}$/.test(v) ? '' : 'شماره موبایل معتبر نیست. نمونه: 09123456789'; },
        email: function (v, e) { return !v || e.validity.valid ? '' : 'ایمیل معتبر نیست.'; },
        password1: function (v) { return v.length >= 8 ? '' : 'رمز عبور باید حداقل ۸ نویسه باشد.'; },
        password2: function (v) { return v === el('password1').value ? '' : 'تکرار رمز با رمز عبور یکسان نیست.'; }
    };

    /* ---------- اعتبارسنجی زنده ---------- */
    function check(name, shake) {
        var e = el(name);
        if (!e || !RULES[name]) return true;
        var msg = RULES[name](norm(e.value), e);
        var box = e.closest('.field');
        box.classList.toggle('has-error', !!msg);
        box.querySelector('.live-error').textContent = msg;
        if (msg && shake) {
            box.classList.remove('shake');
            void box.offsetWidth;
            box.classList.add('shake');
        }
        return !msg;
    }

    Object.keys(RULES).forEach(function (name) {
        var e = el(name);
        if (!e) return;
        e.addEventListener('blur', function () { if (e.value) check(name); });
        e.addEventListener('input', function () {
            if (name === 'phone' || name === 'nationalCode') e.value = norm(e.value);  // نمایش ارقام انگلیسی
            if (e.closest('.field').classList.contains('has-error')) check(name);
            if (name === 'password1' && el('password2').value) check('password2');
        });
    });

    /* ---------- قدرت رمز عبور ---------- */
    var meter = form.querySelector('.strength');
    var LABELS = ['', 'ضعیف', 'متوسط', 'خوب', 'قوی'];
    el('password1').addEventListener('input', function () {
        var p = this.value, s = 0;
        if (p.length >= 8) s++;
        if (p.length >= 12) s++;
        if (/[A-Za-z\u0600-\u06FF]/.test(p) && /\d/.test(p)) s++;
        if (/[^A-Za-z0-9\u0600-\u06FF]/.test(p) && p.length >= 8) s++;
        if (/^\d+$/.test(p)) s = Math.min(s, 1);
        meter.dataset.score = p ? s : 0;
        meter.querySelector('em').textContent = p ? LABELS[s] || 'ضعیف' : '';
    });

    /* ---------- نمایش / پنهان کردن رمز ---------- */
    form.querySelectorAll('.toggle-pass').forEach(function (btn) {
        btn.addEventListener('click', function () {
            var input = btn.parentElement.querySelector('input');
            var show = input.type === 'password';
            input.type = show ? 'text' : 'password';
            btn.textContent = show ? 'پنهان' : 'نمایش';
        });
    });

    /* ---------- کارت‌های نقش ---------- */
    var chk = el('is_driver');
    var cards = [].slice.call(document.querySelectorAll('.role-card'));
    function syncRole() {
        cards.forEach(function (c) {
            c.setAttribute('aria-checked', String((c.dataset.driver === '1') === chk.checked));
        });
    }
    cards.forEach(function (c) {
        c.addEventListener('click', function () { chk.checked = c.dataset.driver === '1'; syncRole(); });
    });
    syncRole();

    /* ---------- مراحل ---------- */
    function names(step) {
        return [].slice.call(step.querySelectorAll('input[id^=id_]')).map(function (i) { return i.id.slice(3); });
    }
    function validStep(i) {
        var ok = true;
        names(steps[i]).forEach(function (n) { if (!check(n, true)) ok = false; });
        return ok;
    }
    function show(i, focus) {
        cur = i;
        steps.forEach(function (s, j) { s.classList.toggle('active', j === i); });
        bars.forEach(function (b, j) { b.classList.toggle('on', j <= i); });
        stops.forEach(function (s, j) {
            s.classList.toggle('reached', j <= i);
            s.classList.toggle('current', j === i);
        });
        title.textContent = 'مرحله ' + (i + 1) + ' از ' + steps.length + ' · ' + steps[i].dataset.title;
        back.hidden = i === 0;
        next.hidden = i === last;
        submit.hidden = i !== last;
        if (focus) {
            var f = steps[i].querySelector('input:not([type=hidden]):not([type=checkbox]), select');
            if (f) f.focus({ preventScroll: true });
        }
    }

    next.addEventListener('click', function () { if (validStep(cur)) show(cur + 1, true); });
    back.addEventListener('click', function () { show(cur - 1, true); });

    form.addEventListener('submit', function (ev) {
        if (cur < last) { ev.preventDefault(); next.click(); return; }
        for (var i = 0; i <= last; i++) {
            if (!validStep(i)) { ev.preventDefault(); show(i, true); return; }
        }
    });

    // اگر سرور خطا برگردانده، مرحله‌ی دارای خطا را نشان بده
    var bad = form.querySelector('.has-error');
    var start = bad ? steps.indexOf(bad.closest('.step')) : 0;
    show(start < 0 ? last : start, false);
})();
