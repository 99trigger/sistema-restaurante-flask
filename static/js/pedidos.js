const filterButtons = document.querySelectorAll(
  ".filter-button"
);

const orderCards = document.querySelectorAll(
  ".order-card"
);

const orderSearch = document.getElementById(
  "orderSearch"
);

const noFilterResults = document.getElementById(
  "noFilterResults"
);

const statusForms = document.querySelectorAll(
  ".status-form"
);

const cancelDisabledWrappers =
    document.querySelectorAll(
        ".cancel-disabled-wrapper"
    );

/* tempo de att */
const VIEW_STATE_KEY =
  "pedidos-view-state";

const AUTO_REFRESH_DELAY = 3000;

let activeFilter = "all";
let autoRefreshTimer = null;
let statusUpdateInProgress = false;
let cancelTooltipHovered = false;
let userInteractionInProgress = false;


function saveViewState() {
  const state = {
    filter: activeFilter,
    search: orderSearch.value,
    scrollY: window.scrollY,
  };

  sessionStorage.setItem(
    VIEW_STATE_KEY,
    JSON.stringify(state)
  );
}


function restoreViewState() {
  const rawState =
    sessionStorage.getItem(
      VIEW_STATE_KEY
    );

  if (!rawState) {
    return;
  }

  try {
    const state = JSON.parse(rawState);

    if (state.filter) {
      activeFilter = state.filter;
    }

    orderSearch.value =
      state.search || "";

    filterButtons.forEach((button) => {
      button.classList.toggle(
        "active",
        button.dataset.filter ===
          activeFilter
      );
    });

    requestAnimationFrame(() => {
      window.scrollTo(
        0,
        Number(state.scrollY) || 0
      );
    });
  } catch (error) {
    console.warn(
      "Não foi possível restaurar a tela de pedidos.",
      error
    );
  }
}


function applyOrderFilters() {
  const searchTerm =
    orderSearch.value
      .trim()
      .toLowerCase();

  let visibleCount = 0;

  orderCards.forEach((card) => {
    const matchesStatus =
      activeFilter === "all" ||
      card.dataset.status ===
        activeFilter;

    const searchableText =
      card.dataset.search || "";

    const matchesSearch =
      searchableText.includes(
        searchTerm
      );

    const shouldShow =
      matchesStatus &&
      matchesSearch;

    card.hidden = !shouldShow;

    if (shouldShow) {
      visibleCount += 1;
    }
  });

  noFilterResults.hidden =
    visibleCount > 0 ||
    orderCards.length === 0;
}


function scheduleAutoRefresh() {
  clearTimeout(autoRefreshTimer);

  autoRefreshTimer = setTimeout(
    () => {
      const searchIsBeingEdited =
        document.activeElement ===
        orderSearch;

      if (
        document.visibilityState !==
          "visible" ||
        searchIsBeingEdited ||
        statusUpdateInProgress ||
        cancelTooltipHovered ||
        userInteractionInProgress

      ) {
        scheduleAutoRefresh();
        return;
      }

      saveViewState();
      window.location.reload();
    },
    AUTO_REFRESH_DELAY
  );
}

cancelDisabledWrappers.forEach(
    (wrapper) => {


        wrapper.addEventListener(
            "mouseenter",
            () => {
                cancelTooltipHovered = true;

                clearTimeout(
                    autoRefreshTimer
                );
            }
        );

        wrapper.addEventListener(
            "mouseleave",
            () => {
                cancelTooltipHovered = false;

                scheduleAutoRefresh();
            }
        );

    }
);
const interactiveElements =
    document.querySelectorAll(
        "button, a, input, select, textarea"
    );

interactiveElements.forEach(
    (element) => {

        element.addEventListener(
            "pointerdown",
            () => {
                userInteractionInProgress = true;

                clearTimeout(
                    autoRefreshTimer
                );
            }
        );

        element.addEventListener(
            "pointerup",
            () => {
                userInteractionInProgress = false;

                scheduleAutoRefresh();
            }
        );

        element.addEventListener(
            "pointercancel",
            () => {
                userInteractionInProgress = false;

                scheduleAutoRefresh();
            }
        );

    }
);
filterButtons.forEach((button) => {
  button.addEventListener(
    "click",
    () => {
      activeFilter =
        button.dataset.filter;

      filterButtons.forEach(
        (filterButton) => {
          filterButton.classList.remove(
            "active"
          );
        }
      );

      button.classList.add("active");

      applyOrderFilters();
      saveViewState();
      scheduleAutoRefresh();
    }
  );
});


orderSearch.addEventListener(
  "input",
  () => {
    applyOrderFilters();
    saveViewState();
    scheduleAutoRefresh();
  }
);


orderSearch.addEventListener(
  "blur",
  scheduleAutoRefresh
);


statusForms.forEach((form) => {
  form.addEventListener(
    "submit",
    async (event) => {
      event.preventDefault();
          const confirmMessage =
      form.dataset.confirm;

    if (
      confirmMessage
      && !window.confirm(confirmMessage)
    ) {
      return;
    }

      statusUpdateInProgress = true;
      clearTimeout(autoRefreshTimer);

      const submitButton =
        form.querySelector(
          'button[type="submit"]'
        );

      const originalText =
        submitButton.textContent;

      submitButton.disabled = true;
      submitButton.textContent =
        "Atualizando...";

      try {
        const response = await fetch(
          form.action,
          {
            method: "POST",
            body: new FormData(form),
          }
        );

        if (!response.ok) {
          throw new Error(
            "O servidor não atualizou o pedido."
          );
        }

        saveViewState();
        window.location.reload();
      } catch (error) {
        console.error(error);

        alert(error.message);

        submitButton.disabled = false;
        submitButton.textContent =
          originalText;

        statusUpdateInProgress = false;
        scheduleAutoRefresh();
      }
    }
  );
});


document.addEventListener(
  "visibilitychange",
  () => {
    if (
      document.visibilityState ===
      "visible"
    ) {
      scheduleAutoRefresh();
    }
  }
);


restoreViewState();
applyOrderFilters();
scheduleAutoRefresh();