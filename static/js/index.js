const categoryButtons = document.querySelectorAll(
  ".category-button"
);

const productCards = document.querySelectorAll(
  ".product-card"
);

const productSearch = document.getElementById(
  "productSearch"
);

const addProductButtons = document.querySelectorAll(
  ".add-product-button"
);

const newOrderButton = document.getElementById(
  "newOrderButton"
);

const draftEmpty = document.getElementById(
  "draftEmpty"
);

const draftItems = document.getElementById(
  "draftItems"
);

const draftCount = document.getElementById(
  "draftCount"
);

const draftTotal = document.getElementById(
  "draftTotal"
);


const amountReceived = document.getElementById(
  "amountReceived"
);

const changeAmount = document.getElementById(
  "changeAmount"
);

const sendOrderButton = document.getElementById(
  "sendOrderButton"
);

const chooseTableButton = document.getElementById(
  "chooseTableButton"
);

const deliveryButton = document.getElementById(
  "deliveryButton"
);

const selectedDestination = document.getElementById(
  "selectedDestination"
);


const tableModal = document.getElementById(
  "tableModal"
);

const tableOptionButtons = document.querySelectorAll(
  ".table-option"
);

const closeTableModalButton = document.getElementById(
  "closeTableModal"
);

const cancelTableModalButton = document.getElementById(
  "cancelTableModal"
);

const clearTableSelectionButton = document.getElementById(
  "clearTableSelection"
);


const orderIdentification = document.getElementById(
  "orderIdentification"
);

const orderToast = document.getElementById(
  "orderToast"
);

/* Elementos do modal de pratos */

const dishModal = document.getElementById(
  "dishModal"
);

const dishForm = document.getElementById(
  "dishForm"
);

const dishModalTitle = document.getElementById(
  "dishModalTitle"
);

const dishType = document.getElementById(
  "dishType"
);

const dishBeans = document.getElementById(
  "dishBeans"
);

const dishRice = document.getElementById(
  "dishRice"
);

const dishPasta = document.getElementById(
  "dishPasta"
);

const dishQuantity = document.getElementById(
  "dishQuantity"
);

const dishObservation = document.getElementById(
  "dishObservation"
);

const dishPricePreview = document.getElementById(
  "dishPricePreview"
);

const closeDishModalButton = document.getElementById(
  "closeDishModal"
);

const cancelDishModalButton = document.getElementById(
  "cancelDishModal"
);


let activeCategory = "all";
let selectedDish = null;


const draftOrder = {
  destination: {
    type: "none",
    value: null,
  },

  obs_atendimento: "",
  items: [],
};


function createTemporaryId() {
  if (
    typeof crypto !== "undefined" &&
    typeof crypto.randomUUID === "function"
  ) {
    return crypto.randomUUID();
  }

  return `${Date.now()}-${Math.random()}`;
}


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


function updateChangeAmount() {
  const total = getDraftTotal();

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


function filterProducts() {
  const searchTerm = productSearch.value
    .trim()
    .toLowerCase();

  productCards.forEach((card) => {
    const category = card.dataset.category;
    const name = card.dataset.name || "";

    const matchesCategory =
      activeCategory === "all" ||
      category === activeCategory;

    const matchesSearch =
      name.includes(searchTerm);

    card.hidden = !(
      matchesCategory &&
      matchesSearch
    );
  });
}


function getDraftTotal() {
  return draftOrder.items.reduce(
    (total, item) => {
      return total + item.price * item.qty;
    },
    0
  );
}


function getDraftQuantity() {
  return draftOrder.items.reduce(
    (total, item) => {
      return total + item.qty;
    },
    0
  );
}


function findExtraInDraft(name, price) {
  return draftOrder.items.find(
    (item) =>
      item.kind === "extra" &&
      item.name === name &&
      item.price === price
  );
}


function findMatchingDish(config) {
  return draftOrder.items.find(
    (item) =>
      item.kind === "prato" &&
      item.name === config.name &&
      item.tipo === config.tipo &&
      item.feijao === config.feijao &&
      item.arroz === config.arroz &&
      item.macarrao === config.macarrao &&
      item.obs === config.obs &&
      item.price === config.price
  );
}


function addExtraToDraft(name, price) {
  const existingItem = findExtraInDraft(
    name,
    price
  );

  if (existingItem) {
    existingItem.qty += 1;
  } else {
    draftOrder.items.push({
      id: createTemporaryId(),
      kind: "extra",
      name,
      price,
      qty: 1,
    });
  }

  renderDraft();
}


function calculateDishPrice(tipo, basePrice) {
  if (tipo === "Comercial") {
    return basePrice >= 30 ? 70 : 60;
  }

  return basePrice;
}


function updateDishPricePreview() {
  if (!selectedDish) {
    dishPricePreview.textContent = "R$ 0,00";
    return;
  }

  const price = calculateDishPrice(
    dishType.value,
    selectedDish.basePrice
  );

  dishPricePreview.textContent =
    formatMoney(price);
}


function openDishModal(name, basePrice) {
  selectedDish = {
    name,
    basePrice,
  };

  dishModalTitle.textContent = name;

  dishType.value = "PF";
  dishBeans.value = "Tropeiro";
  dishRice.value = "Com arroz";
  dishPasta.value = "Com macarrão";
  dishQuantity.value = "1";
  dishObservation.value = "";

  updateDishPricePreview();

  dishModal.showModal();
}


function closeDishModal() {
  dishModal.close();
  selectedDish = null;
}


function addDishToDraft(config) {
  const existingItem = findMatchingDish(config);

  if (existingItem) {
    existingItem.qty += config.qty;
  } else {
    draftOrder.items.push({
      id: createTemporaryId(),
      kind: "prato",

      name: config.name,
      price: config.price,
      qty: config.qty,

      tipo: config.tipo,
      feijao: config.feijao,
      arroz: config.arroz,
      macarrao: config.macarrao,
      obs: config.obs,
    });
  }

  renderDraft();
}


function changeItemQuantity(
  itemId,
  difference
) {
  const item = draftOrder.items.find(
    (draftItem) =>
      draftItem.id === itemId
  );

  if (!item) {
    return;
  }

  item.qty += difference;

  if (item.qty <= 0) {
    draftOrder.items =
      draftOrder.items.filter(
        (draftItem) =>
          draftItem.id !== itemId
      );
  }

  renderDraft();
}


function removeDraftItem(itemId) {
  draftOrder.items =
    draftOrder.items.filter(
      (item) =>
        item.id !== itemId
    );

  renderDraft();
}


function createItemDetails(item) {
  if (item.kind !== "prato") {
    return null;
  }

  const details =
    document.createElement("span");

  let text =
    `${item.tipo} • ` +
    `${item.feijao}, ` +
    `${item.arroz}, ` +
    `${item.macarrao}`;

  if (item.obs) {
    text += ` • Obs: ${item.obs}`;
  }

  details.textContent = text;

  return details;
}


function renderDraft() {
  draftItems.innerHTML = "";

  const totalQuantity =
    getDraftQuantity();

  const totalValue =
    getDraftTotal();

  const hasItems =
    draftOrder.items.length > 0;

  draftEmpty.hidden = hasItems;
  draftItems.hidden = !hasItems;

  draftCount.textContent =
    totalQuantity === 1
      ? "1 item"
      : `${totalQuantity} itens`;

  draftTotal.textContent =
    formatMoney(totalValue);

  updateChangeAmount();

  sendOrderButton.disabled = !hasItems;


  draftOrder.items.forEach((item) => {
    const itemElement =
      document.createElement("article");

    itemElement.className =
      "draft-item";


    const description =
      document.createElement("div");

    description.className =
      "draft-item-description";


    const name =
      document.createElement("strong");

    name.textContent = item.name;

    description.appendChild(name);


    const itemDetails =
      createItemDetails(item);

    if (itemDetails) {
      description.appendChild(
        itemDetails
      );
    }


    const unitPrice =
      document.createElement("span");

    unitPrice.textContent =
      `${formatMoney(item.price)} cada`;

    description.appendChild(unitPrice);


    const controls =
      document.createElement("div");

    controls.className =
      "draft-item-controls";


    const decreaseButton =
      document.createElement("button");

    decreaseButton.type = "button";
    decreaseButton.className =
      "quantity-button";

    decreaseButton.textContent = "−";

    decreaseButton.setAttribute(
      "aria-label",
      `Diminuir quantidade de ${item.name}`
    );

    decreaseButton.addEventListener(
      "click",
      () => {
        changeItemQuantity(
          item.id,
          -1
        );
      }
    );


    const quantity =
      document.createElement("span");

    quantity.className =
      "draft-item-quantity";

    quantity.textContent = item.qty;


    const increaseButton =
      document.createElement("button");

    increaseButton.type = "button";
    increaseButton.className =
      "quantity-button";

    increaseButton.textContent = "+";

    increaseButton.setAttribute(
      "aria-label",
      `Aumentar quantidade de ${item.name}`
    );

    increaseButton.addEventListener(
      "click",
      () => {
        changeItemQuantity(
          item.id,
          1
        );
      }
    );


    const subtotal =
      document.createElement("strong");

    subtotal.className =
      "draft-item-subtotal";

    subtotal.textContent =
      formatMoney(
        item.price * item.qty
      );


    const removeButton =
      document.createElement("button");

    removeButton.type = "button";
    removeButton.className =
      "remove-draft-item";

    removeButton.textContent = "×";
    removeButton.title = "Remover item";

    removeButton.setAttribute(
      "aria-label",
      `Remover ${item.name} do pedido`
    );

    removeButton.addEventListener(
      "click",
      () => {
        removeDraftItem(item.id);
      }
    );


    controls.append(
      decreaseButton,
      quantity,
      increaseButton,
      subtotal,
      removeButton
    );


    itemElement.append(
      description,
      controls
    );

    draftItems.appendChild(
      itemElement
    );
  });
}




let orderToastTimer = null;


function showOrderToast(orderId) {
  orderToast.textContent =
    `Pedido ${orderId} enviado com sucesso.`;

  orderToast.hidden = false;

  clearTimeout(orderToastTimer);

  orderToastTimer = setTimeout(
    () => {
      orderToast.hidden = true;
    },
    3500
  );
}


function refreshTableSelection() {
  const selectedTable =
    draftOrder.destination.type === "mesa"
      ? draftOrder.destination.value
      : null;

  tableOptionButtons.forEach((button) => {
    button.classList.toggle(
      "selected",
      button.dataset.table === selectedTable
    );
  });

  clearTableSelectionButton.hidden =
    !selectedTable;
}

/* função da att mesas */
async function openTableModal() {
  const originalButtonText =
    chooseTableButton.textContent;

  chooseTableButton.disabled = true;
  chooseTableButton.textContent =
    "Atualizando...";

  try {
    const response = await fetch(
      "/api/mesas-status",
      {
        cache: "no-store",
      }
    );

    if (!response.ok) {
      throw new Error(
        "Não foi possível consultar as mesas."
      );
    }

    const data = await response.json();

    const selectedTable =
      draftOrder.destination.type === "mesa"
        ? draftOrder.destination.value
        : null;

    let selectedTableBecameBusy = false;

    tableOptionButtons.forEach((button) => {
      const tableName =
        button.dataset.table;

      const currentStatus =
        data.mesas?.[tableName] ||
        "Disponível";

      const isBusy =
        currentStatus === "Ocupada";

      button.disabled = isBusy;

      button.classList.toggle(
        "selected",
        !isBusy &&
          tableName === selectedTable
      );

      const statusLabel =
        button.querySelector("span");

      if (statusLabel) {
        statusLabel.textContent =
          currentStatus;
      }

      if (
        isBusy &&
        tableName === selectedTable
      ) {
        selectedTableBecameBusy = true;
      }
    });

    if (selectedTableBecameBusy) {
      setDestination("none");

      alert(
        "A mesa anteriormente selecionada foi ocupada por outro pedido."
      );
    }

    refreshTableSelection();
    tableModal.showModal();
  } catch (error) {
    console.error(error);

    alert(
      "Não foi possível atualizar as mesas agora. Tente novamente."
    );
  } finally {
    chooseTableButton.disabled = false;

    chooseTableButton.textContent =
      draftOrder.destination.type === "mesa"
        ? "Alterar mesa"
        : originalButtonText;
  }
}


function closeTableModal() {
  tableModal.close();
}


function setDestination(type, value = null) {
  draftOrder.destination = {
    type,
    value,
  };

  const isDelivery =
    type === "delivery";

  const hasTable =
    type === "mesa" &&
    Boolean(value);

  deliveryButton.classList.toggle(
    "selected",
    isDelivery
  );

  chooseTableButton.classList.toggle(
    "selected",
    hasTable
  );

  deliveryButton.textContent =
    isDelivery
      ? "Remover Delivery"
      : "Marcar Delivery";

  chooseTableButton.textContent =
    hasTable
      ? "Alterar mesa"
      : "Vincular mesa";

  if (hasTable) {
    selectedDestination.textContent =
      `Mesa vinculada: ${value}`;

    return;
  }

  if (isDelivery) {
    selectedDestination.textContent =
      "Pedido marcado como Delivery.";

    return;
  }

  selectedDestination.textContent =
    "Sem mesa vinculada. Você pode definir depois.";
}





function resetDraft() {
  draftOrder.items = [];
  draftOrder.obs_atendimento = "";

  orderIdentification.value = "";
  amountReceived.value = "";
  changeAmount.textContent = formatMoney(0);

  setDestination("none");

  if (dishModal.open) {
    dishModal.close();
  }

  if (tableModal.open) {
    tableModal.close();
  }

  selectedDish = null;

  renderDraft();
}


/* Filtros de categorias */



categoryButtons.forEach((button) => {
  button.addEventListener(
    "click",
    () => {
      activeCategory =
        button.dataset.category;

      categoryButtons.forEach(
        (categoryButton) => {
          categoryButton.classList.remove(
            "active"
          );
        }
      );

      button.classList.add(
        "active"
      );

      filterProducts();
    }
  );
});


productSearch.addEventListener(
  "input",
  filterProducts
);


/* Botões + dos produtos */

addProductButtons.forEach((button) => {
  button.addEventListener(
    "click",
    () => {
      const kind =
        button.dataset.kind;

      const name =
        button.dataset.name;

      const price =
        Number(button.dataset.price);


      if (kind === "extra") {
        addExtraToDraft(
          name,
          price
        );

        return;
      }


      openDishModal(
        name,
        price
      );
    }
  );
});


/* Modal dos pratos */

dishType.addEventListener(
  "change",
  updateDishPricePreview
);


closeDishModalButton.addEventListener(
  "click",
  closeDishModal
);


cancelDishModalButton.addEventListener(
  "click",
  closeDishModal
);


dishForm.addEventListener(
  "submit",
  (event) => {
    event.preventDefault();

    if (!selectedDish) {
      return;
    }

    const qty = Math.max(
      1,
      Number(dishQuantity.value) || 1
    );

    const unitPrice =
      calculateDishPrice(
        dishType.value,
        selectedDish.basePrice
      );


    addDishToDraft({
      name: selectedDish.name,
      price: unitPrice,
      qty,

      tipo: dishType.value,
      feijao: dishBeans.value,
      arroz: dishRice.value,
      macarrao: dishPasta.value,

      obs:
        dishObservation.value.trim(),
    });


    closeDishModal();
  }
);


dishModal.addEventListener(
  "click",
  (event) => {
    const modalRectangle =
      dishModal.getBoundingClientRect();

    const clickedOutside =
      event.clientX <
        modalRectangle.left ||
      event.clientX >
        modalRectangle.right ||
      event.clientY <
        modalRectangle.top ||
      event.clientY >
        modalRectangle.bottom;

    if (clickedOutside) {
      closeDishModal();
    }
  }
);


/* Calculadora de troco */

amountReceived.addEventListener(
  "input",
  updateChangeAmount
);


amountReceived.addEventListener(
  "blur",
  () => {
    const received = parseMoneyInput(
      amountReceived.value
    );

    if (received > 0) {
      amountReceived.value =
        received.toLocaleString(
          "pt-BR",
          {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
          }
        );
    }
  }
);


/* Comanda / identificação */

orderIdentification.addEventListener(
  "input",
  () => {
    draftOrder.obs_atendimento =
      orderIdentification.value.trim();
  }
);


/* Destino opcional */

chooseTableButton.addEventListener(
  "click",
  openTableModal
);


tableOptionButtons.forEach((button) => {
  button.addEventListener(
    "click",
    () => {
      if (button.disabled) {
        return;
      }

      setDestination(
        "mesa",
        button.dataset.table
      );

      closeTableModal();
    }
  );
});


closeTableModalButton.addEventListener(
  "click",
  closeTableModal
);


cancelTableModalButton.addEventListener(
  "click",
  closeTableModal
);


clearTableSelectionButton.addEventListener(
  "click",
  () => {
    setDestination("none");
    closeTableModal();
  }
);


tableModal.addEventListener(
  "click",
  (event) => {
    const modalRectangle =
      tableModal.getBoundingClientRect();

    const clickedOutside =
      event.clientX <
        modalRectangle.left ||
      event.clientX >
        modalRectangle.right ||
      event.clientY <
        modalRectangle.top ||
      event.clientY >
        modalRectangle.bottom;

    if (clickedOutside) {
      closeTableModal();
    }
  }
);

deliveryButton.addEventListener(
  "click",
  () => {
    const alreadyDelivery =
      draftOrder.destination.type ===
      "delivery";

    if (alreadyDelivery) {
      setDestination("none");
      return;
    }

    setDestination("delivery");
  }
);


/* Limpar pedido */

newOrderButton.addEventListener(
  "click",
  () => {
    if (
      draftOrder.items.length > 0 &&
      !confirm(
        "Limpar o pedido em montagem e começar outro?"
      )
    ) {
      return;
    }

    resetDraft();
  }
);


/* Escolha de mesa ainda provisória */




/* Envio real ao Flask */

sendOrderButton.addEventListener(
  "click",
  async () => {
    if (
      draftOrder.items.length === 0
    ) {
      return;
    }

    draftOrder.obs_atendimento =
      orderIdentification.value.trim();

    const originalText =
      sendOrderButton.textContent;

    sendOrderButton.disabled = true;
    sendOrderButton.textContent =
      "Enviando...";

    try {
      const response = await fetch(
        "/teste_novo_pedido",
        {
          method: "POST",

          headers: {
            "Content-Type":
              "application/json",
          },

          body: JSON.stringify(
            draftOrder
          ),
        }
      );

      const data = await response.json();

      if (
        !response.ok ||
        !data.ok
      ) {
        throw new Error(
          data.error ||
          "O Flask recusou o pedido."
        );
      }

      resetDraft();
      showOrderToast(data.order_id);
    } catch (error) {
      console.error(error);

      alert(
        "Não foi possível enviar o pedido: " +
        error.message
      );
    } finally {
      sendOrderButton.textContent =
        originalText;

      sendOrderButton.disabled =
        draftOrder.items.length === 0;
    }
  }
);


orderToast.hidden = true;
setDestination("none");
renderDraft();