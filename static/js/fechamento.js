const calendar = document.querySelector(
    "[data-calendar]"
);

if (calendar) {
    const selectedDate =
        calendar.dataset.selectedDate;
    
    let paymentDates = new Set(
    JSON.parse(
        calendar.dataset.paymentDates
        || "[]"
    )
);

    const [
        selectedYear,
        selectedMonth,
        selectedDay
    ] = selectedDate
        .split("-")
        .map(Number);

    let viewYear = selectedYear;
    let viewMonth = selectedMonth - 1;

    const title = calendar.querySelector(
        "[data-calendar-title]"
    );

    const grid = calendar.querySelector(
        "[data-calendar-grid]"
    );

    const prevButton = calendar.querySelector(
        "[data-calendar-prev]"
    );

    const nextButton = calendar.querySelector(
        "[data-calendar-next]"
    );


    function pad(value) {
        return String(value).padStart(
            2,
            "0"
        );
    }

    async function loadPaymentDates() {
    const response = await fetch(
        `/api/payment-dates`
        + `?year=${viewYear}`
        + `&month=${viewMonth + 1}`
    );

    if (!response.ok) {
        paymentDates = new Set();
        return;
    }

    const data = await response.json();

    paymentDates = new Set(
        data.payment_dates
    );
}
    
    function renderCalendar() {
        grid.innerHTML = "";

        const firstDay = new Date(
            viewYear,
            viewMonth,
            1
        ).getDay();

        const daysInMonth = new Date(
            viewYear,
            viewMonth + 1,
            0
        ).getDate();

        const monthName =
            new Intl.DateTimeFormat(
                "pt-BR",
                {
                    month: "long",
                    year: "numeric"
                }
            ).format(
                new Date(
                    viewYear,
                    viewMonth,
                    1
                )
            );

        title.textContent =
            monthName.charAt(0).toUpperCase()
            + monthName.slice(1);


        for (
            let i = 0;
            i < firstDay;
            i++
        ) {
            const empty =
                document.createElement("span");

            empty.className =
                "calendar-empty";

            grid.appendChild(empty);
        }


        const today = new Date();

        for (
            let day = 1;
            day <= daysInMonth;
            day++
        ) {
            const button =
                document.createElement("button");

            button.type = "button";
            button.className =
                "calendar-day";

            button.textContent = day;

            const date =
            `${viewYear}-`
            + `${pad(viewMonth + 1)}-`
            + `${pad(day)}`;


            const isSelected =
                viewYear === selectedYear &&
                viewMonth === selectedMonth - 1 &&
                day === selectedDay;

            const isToday =
                viewYear === today.getFullYear() &&
                viewMonth === today.getMonth() &&
                day === today.getDate();


            if (isSelected) {
                button.classList.add(
                    "selected"
                );
            }

            if (isToday) {
                button.classList.add(
                    "today"
                );
            }

            if (paymentDates.has(date)) {
                button.classList.add(
                    "has-payment"
                );
            }

            button.addEventListener(
                 "click",
                 () => {
                    window.location.href =
                    `/fechamento?date=${date}`;
                }
            );
            grid.appendChild(button);
        }
    }


prevButton.addEventListener(
    "click",
    async () => {
        viewMonth--;

        if (viewMonth < 0) {
            viewMonth = 11;
            viewYear--;
        }

        await loadPaymentDates();

        renderCalendar();
    }
);

    nextButton.addEventListener(
    "click",
    async () => {
        viewMonth++;

        if (viewMonth > 11) {
            viewMonth = 0;
            viewYear++;
        }

        await loadPaymentDates();

        renderCalendar();
    }
);


    renderCalendar();
}

const revenueChart =
    document.querySelector(
        "[data-revenue-chart]"
    );

if (revenueChart) {
    const series = JSON.parse(
        revenueChart.dataset.revenueSeries
        || "[]"
    );

    const barsContainer =
        revenueChart.querySelector(
            "[data-revenue-chart-bars]"
        );

    const maxRevenue = Math.max(
        ...series.map(
            item => item.revenue
        ),
        1
    );

    if (series.length === 0) {
        barsContainer.innerHTML = `
            <div class="chart-empty">
                Nenhum faturamento registrado
                neste mês.
            </div>
        `;
    } else {
        series.forEach((item) => {
            const column =
                document.createElement("div");

            column.className =
                "chart-column";

            const bar =
                document.createElement("div");

            bar.className =
                "chart-bar";

            const height =
                (
                    item.revenue
                    / maxRevenue
                ) * 100;

            bar.style.height =
                `${height}%`;

            bar.title =
                `R$ ${item.revenue.toFixed(2)}`;

            const value =
                document.createElement("span");

            value.className =
                "chart-value";

            value.textContent =
                `R$ ${item.revenue.toFixed(2)}`;

            const label =
                document.createElement("span");

            label.className =
                "chart-label";

            label.textContent =
                Number(
                    item.date.slice(-2)
                );

            column.appendChild(value);
            column.appendChild(bar);
            column.appendChild(label);

            barsContainer.appendChild(
                column
            );
        });
    }
}