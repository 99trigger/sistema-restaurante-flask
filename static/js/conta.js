const tabButtons = document.querySelectorAll(
  ".item-tab"
);

const itemPanels = document.querySelectorAll(
  ".item-form-panel"
);

const ajaxForms = document.querySelectorAll(
  ".ajax-account-form"
);

const amountReceived = document.getElementById(
  "amountReceived"
);

const changeAmount = document.getElementById(
  "changeAmount"
);

const totalBox = document.getElementById(
  "totalBox"
);

const accountToast = document.getElementById(
  "accountToast"
);


function formatMoney(value) {
  return Number(value || 0).toLocaleString(
    "pt-BR",
    {
      style: "currency",
      currency: "BRL",
    }
  );
}


function parseMoneyInput(value) {
  const normalized = String(value || "")
    .trim()
    .replace(/R\$/gi, "")
    .replace(/\s/g, "")
    .replace(/\./g, "")
    .replace(",", ".")
    .replace(/[^0-9.-]/g, "");

  const parsed = Number(normalized);

  return Number.isFinite(parsed)
    ? parsed
    : 0;
}


function updateChange() {
  const total = Number(
    totalBox?.dataset.total || 0
  );

  const received = parseMoneyInput(
    amountReceived.value
  );

  const change =
    received >= total && total > 0
      ? received - total
      : 0;

  changeAmount.textContent =
    formatMoney(change);
}


function showToast(message) {
  accountToast.textContent = message;
  accountToast.hidden = false;

  setTimeout(
    () => {
      accountToast.hidden = true;
    },
    1800
  );
}


tabButtons.forEach((button) => {
  button.addEventListener(
    "click",
    () => {
      const selectedTab =
        button.dataset.tab;

      tabButtons.forEach((tabButton) => {
        tabButton.classList.toggle(
          "active",
          tabButton === button
        );
      });

      itemPanels.forEach((panel) => {
        panel.hidden =
          panel.dataset.panel !==
          selectedTab;
      });
    }
  );
});


amountReceived.addEventListener(
  "input",
  updateChange
);


amountReceived.addEventListener(
  "blur",
  () => {
    const value = parseMoneyInput(
      amountReceived.value
    );

    if (value > 0) {
      amountReceived.value =
        value.toLocaleString(
          "pt-BR",
          {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
          }
        );
    }
  }
);


ajaxForms.forEach((form) => {
  form.addEventListener(
    "submit",
    async (event) => {
      event.preventDefault();

      const confirmation =
        form.dataset.confirm;

      if (
        confirmation &&
        !window.confirm(confirmation)
      ) {
        return;
      }

      const submitButton =
        form.querySelector(
          'button[type="submit"]'
        );

      const originalText =
        submitButton?.textContent;

      if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent =
          "Atualizando...";
      }

      try {
        const response = await fetch(
          form.action,
          {
            method:
              form.method || "POST",
            body: new FormData(form),
          }
        );

        if (!response.ok) {
          throw new Error(
            "O servidor não atualizou a conta."
          );
        }

        if (
          form.dataset.action ===
          "release-table"
        ) {
          window.location.href =
            "/pedidos";

          return;
        }

        showToast("Conta atualizada.");

        setTimeout(
          () => {
            window.location.reload();
          },
          250
        );
      } catch (error) {
        console.error(error);
        alert(error.message);

        if (submitButton) {
          submitButton.disabled = false;
          submitButton.textContent =
            originalText;
        }
      }
    }
  );
});


updateChange();