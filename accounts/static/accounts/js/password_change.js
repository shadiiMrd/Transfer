(function () {
    const form = document.getElementById("pw-form");
    const pw1 = document.getElementById("id_new_password1");
    const pw2 = document.getElementById("id_new_password2");
    const route = document.getElementById("route");
    const routeLabel = document.getElementById("route-label");
    const stops = route.querySelectorAll(".stop");
    const rules = document.querySelectorAll("#rules li");
    const matchEl = document.getElementById("match");
    const submitBtn = document.getElementById("submit-btn");

    const LABELS = [
        "رمز جدید را تایپ کن",
        "ضعیف؛ هنوز به مقصد نرسیدی",
        "متوسط؛ کمی دیگر",
        "خوب؛ نزدیک مقصد",
        "عالی؛ به مقصد رسیدی",
    ];

    /* نمایش / مخفی کردن رمز */
    document.querySelectorAll(".toggle").forEach(function (btn) {
        btn.addEventListener("click", function () {
            const input = document.getElementById(btn.dataset.target);
            const show = input.type === "password";
            input.type = show ? "text" : "password";
            btn.textContent = show ? "مخفی" : "نمایش";
            btn.setAttribute("aria-label", show ? "مخفی کردن رمز" : "نمایش رمز");
        });
    });

    /* ارزیابی رمز جدید */
    function evaluate(value) {
        const checks = {
            length: value.length >= 8,
            letter: /[A-Za-z\u0600-\u06FF]/.test(value),
            digit: /\d/.test(value),
        };
        const strong = value.length >= 12 || /[^A-Za-z0-9\u0600-\u06FF\s]/.test(value);
        let score = 0;
        if (value.length > 0) {
            score = Object.values(checks).filter(Boolean).length;
            if (score === 3 && strong) score = 4;
            if (score === 0) score = 1; // حداقل یک ایستگاه برای هر ورودی
        }
        return {checks: checks, score: Math.min(score, 4)};
    }

    function updateStrength() {
        const result = evaluate(pw1.value);
        stops.forEach(function (s, i) {
            s.classList.toggle("on", i < result.score);
        });
        route.style.setProperty("--stops", result.score);
        route.dataset.level = result.score;
        routeLabel.textContent = LABELS[result.score];
        rules.forEach(function (li) {
            li.classList.toggle("ok", result.checks[li.dataset.rule]);
        });
    }

    /* تطبیق تکرار رمز */
    function updateMatch() {
        if (!pw2.value) {
            matchEl.textContent = "";
            matchEl.className = "match";
            return;
        }
        const same = pw1.value === pw2.value;
        matchEl.textContent = same ? "رمزها یکسان هستند" : "رمزها با هم یکسان نیستند";
        matchEl.className = "match " + (same ? "ok" : "bad");
    }

    pw1.addEventListener("input", function () {
        updateStrength();
        updateMatch();
    });
    pw2.addEventListener("input", updateMatch);

    /* جلوگیری از ارسال دوباره فرم */
    form.addEventListener("submit", function () {
        submitBtn.disabled = true;
        submitBtn.textContent = "در حال ذخیره...";
    });

    updateStrength();
})();