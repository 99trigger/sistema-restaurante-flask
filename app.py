from flask import (
    Flask,
    request,
    redirect,
    render_template,
    render_template_string,
    abort,
    url_for,
)
import os
import json

from datetime import datetime

from persistence import(
    load_state,
    save_state,
    record_payment,
    mark_payment_reopened,
    get_max_payment_batch,
    get_payments_by_date,
    get_daily_revenue,
    get_payment_dates_by_month,
    get_monthly_revenue,
    get_monthly_paid_count,
    get_monthly_reopened_count,
    get_daily_revenue_by_month,
    get_daily_paid_order_count,
    get_monthly_paid_order_count,
    backup_database_once_per_day,
    backup_database,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)

orders = []
next_id = 1
next_item_id = 1

kitchen_seq = 1

def bump_kitchen_seq() -> int:
    global kitchen_seq
    v = kitchen_seq
    kitchen_seq += 1
    return v


def new_item_id() -> int:
    global next_item_id
    v = next_item_id
    next_item_id += 1
    return v


# contas: account_id -> {status: "Aberta"/"Fechada", orders:[ids], items:[]}
accounts = {}
saved_state = load_state()

if saved_state is not None:
    orders = saved_state["orders"]
    accounts = saved_state["accounts"]
    next_id = saved_state["next_id"]
    next_item_id = saved_state["next_item_id"]
    kitchen_seq = saved_state["kitchen_seq"]

backup_database_once_per_day()

def persist_current_state():
    save_state(
        orders,
        accounts,
        next_id,
        next_item_id,
        kitchen_seq,
    )

DISHES = [
    "Rabada",
    "Feijoada",
    "Quiabada",
    "Dobradinha",
    "Carneiro",
    "Sarapatel",
    "Strogonoff",
    "Figado",
    "Bife acebolado",
    "File de frango",
    "Bisteca",
    "Toscana",
    "Ensopado (boi)",
    "Ensopado (frango)",
    "Mocofato",
    "Coxa-Sobrecoxa",
    "Caruru",
    "Moqueca de peixe",
    "Peixe frito",
    "Bife ao molho",
    "Carne do sol",
    "Fritas",
    "Carne do sol c/ fritas",

]

PRICES = {
    "Rabada": 30.0,
    "Feijoada": 30.0,
    "Quiabada": 30.0,
    "Dobradinha": 30.0,
    "Carneiro": 30.0,
    "Sarapatel": 30.0,
    "Strogonoff": 25.0,
    "Figado": 25.0,
    "Bife acebolado": 25.0,
    "File de frango": 25.0,
    "Bisteca": 25.0,
    "Toscana": 25.0,
    "Ensopado (boi)": 25.0,
    "Ensopado (frango)": 25.0,
    "Mocofato": 30.0,
    "Coxa-Sobrecoxa": 25.0,
    "Caruru": 30.0,
    "Moqueca de peixe": 30.0,
    "Peixe frito": 30.0,
    "Bife ao molho": 25.0,
    "Carne do sol": 45.0,
    "Fritas": 25.0,
    "Carne do sol c/ fritas": 55.0,
}

EXTRAS = [

    {"name": "Bala", "price": 0.20},
    {"name": "Bom-bom", "price": 3.00},
    {"name": "Pé de moça", "price": 2.00},
    {"name": "Paçoca / Nego Bom", "price": 1.00},
    
    {"name": "Halls", "price": 3.00},
    {"name": "Trident", "price": 4.00},

    {"name": "Cocada-Subauma", "price": 4.00},
    {"name": "Doce de amendoin", "price": 4.00},
    {"name": "Copo de amendoim", "price": 5.00},
    
    {"name": "Picolé", "price": 8.00},
    {"name": "Picolé", "price": 12.00},    
    {"name": "Picolé", "price": 15.00},

    {"name": "Sorvete", "price": 8.00},

    {"name": "Gelo saborizado", "price": 6.00},
    
    {"name": "Água", "price": 3.00},
    {"name": "Água c/ gas", "price": 4.00},
    {"name": "Sprite Lemon Fresh (lata 510ml)", "price": 8.00},
    {"name": "H2O (garrafa 500ml)", "price": 8.00},
  
    {"name": "Suco da casa (500ml)", "price": 5.00},
    {"name": "Suco da casa (1L)", "price": 10.00},
    
    {"name": "Del Valle", "price": 5.00},

    {"name": "Refrigerante (lata 350ml)", "price": 6.00},
    {"name": "Refrigerante (1 L)", "price": 10.00},

    {"name": "Amstel (lata 350ml)", "price": 5.00},
    {"name": "Amstel (lata 260ml)", "price": 4.00},
    {"name": "Amstel (600ml)", "price": 12.00},

    {"name": "Brahma (lata 350ml)", "price": 5.00},
    {"name": "Brahma (600ml)", "price": 12.00},

    {"name": "Devassa (600ml)", "price": 10.00},

    {"name": "Malzbier (lata 350ml)", "price": 8.00},

    {"name": "Itaipava (lata 350ml)", "price": 5.00},
    {"name": "Itaipava Premium (lata 350ml)", "price": 6.00},
    {"name": "Itaipava (600ml)", "price": 11.00},

    {"name": "Original (600ml)", "price": 13.00},

    {"name": "Spatten (600ml)", "price": 14.00},

    {"name": "Stella (600ml)", "price": 14.00},
    {"name": "Stella Long (330ml)", "price": 12.00},


    {"name": "Heineken lata (250ml)", "price": 8.00},
    {"name": "Heineken Long (330ml)", "price": 10.00},
    {"name": "Heineken (600ml)", "price": 17.00},

    {"name": "Corona (330ml)", "price": 12.00},
    
    {"name": "Eisenbahn (355ml)", "price": 10.00},

    {"name": "Ice cabaré (275ml)", "price": 10.00},

    {"name": "RedBull (250ml)", "price": 15.00},

    {"name": "Monster (250ml)", "price": 15.00},


    
]


MESAS = [f"Mesa {i}" for i in range(1, 11)]


def dish_price(prato: str) -> float:                        #Retorna o preço unitário de um prato
    return float(PRICES.get(prato, 0.0))

def item_price(tipo: str, prato: str) -> float:
    base = dish_price(prato)

    if tipo == "Comercial":
        if base >= 30:
            return 70.0
        return 60.0

    return base

def money(v: float) -> str:
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def calc_total(items: list[dict]) -> float:
    return sum(i.get("subtotal", 0) for i in items)

def priority_sort(items):
    status_priority = {
        "Em preparação": 0,
        "Pronto": 1,
        "Cancelado": 2,
    }

    BIG = 10**18

    def key(o):
        st = status_priority.get(
            o.get("status"),
            9,
        )

        kseq = o.get(
            "kitchen_seq",
            BIG,
        )

        pid = o.get(
            "id",
            BIG,
        )

        return (
            st,
            kseq,
            pid,
        )

    return sorted(
        items,
        key=key,
    )



def get_order(pid: int):
    for o in orders:
        if o["id"] == pid:
            return o
    return None

def ensure_account(account_id: str):
    if account_id not in accounts:
        accounts[account_id] = {
            "status": "Aberta",
            "orders": [],
            "items": [],
        }

    account = accounts[account_id]

    account.setdefault(
        "status",
        "Aberta",
    )

    account.setdefault(
        "orders",
        [],
    )

    account.setdefault(
        "items",
        [],
    )

    return account


def account_total(account_id: str) -> float:
    account = ensure_account(
        account_id
    )

    return sum(
        float(item.get("subtotal", 0))
        for item in account["items"]
    )


def account_paid_total(
    account_id: str,
) -> float:
    account = ensure_account(
        account_id
    )

    return sum(
        float(item.get("subtotal", 0))
        for item in account["items"]
        if item.get("paid", False)
    )


def account_pending_total(
    account_id: str,
) -> float:
    account = ensure_account(
        account_id
    )

    return sum(
        float(item.get("subtotal", 0))
        for item in account["items"]
        if not item.get("paid", False)
    )


def next_payment_batch(
    account_id: str,
) -> int:
    account = ensure_account(
        account_id
    )

    item_batches = [
        int(item.get("payment_batch", 0))
        for item in account["items"]
        if item.get("payment_batch")
    ]

    history_batch = get_max_payment_batch(
        account_id
    )

    max_item_batch = (
        max(item_batches)
        if item_batches
        else 0
    )

    return max(
        max_item_batch,
        history_batch,
    ) + 1


def refresh_account_status(
    account_id: str,
) -> str:
    account = ensure_account(
        account_id
    )

    paid_total = account_paid_total(
        account_id
    )

    pending_total = account_pending_total(
        account_id
    )

    if pending_total > 0.001:
        if paid_total > 0.001:
            status = "Adicional pendente"
        else:
            status = "Aberta"

    elif paid_total > 0.001:
        status = "Fechada"

    else:
        status = "Aberta"

    account["status"] = status

    for order_id in account.get(
        "orders",
        [],
    ):
        order = get_order(
            order_id
        )

        if order:
            order["conta_status"] = status

    return status


def add_item_to_account(
    account_id: str,
    item: dict,
):
    account = ensure_account(
        account_id
    )

    if not item.get("item_id"):
        item["item_id"] = new_item_id()

    item.setdefault(
        "paid",
        False,
    )

    if not item["paid"]:
        item.pop(
            "payment_batch",
            None,
        )

    account["items"].append(
        item
    )

    refresh_account_status(
        account_id
    )


def remove_first_matching_line(text: str, target: str):
    """Remove somente a primeira linha exatamente igual ao prato lançado."""
    target = (target or "").strip()
    lines = [line for line in (text or "").split("\n") if line.strip()]

    out = []
    removed = False

    for line in lines:
        if not removed and line.strip() == target:
            removed = True
            continue
        out.append(line)

    return "\n".join(out), removed


def rebuild_order_desc(order: dict):
    """Reconstrói a descrição visível do pedido a partir do já preparado + novo."""
    if not order:
        return

    order["desc"] = "\n".join(filter(None, [
        (order.get("desc_done") or "").strip(),
        (order.get("desc_new") or "").strip(),
    ]))


def item_kitchen_desc(item: dict) -> str:
    """
    Descrição usada para remover o prato da cozinha.
    Primeiro tenta kitchen_desc. Se faltar, tenta reconstruir pelo que aparece na conta.
    """
    if not item:
        return ""

    if item.get("kitchen_desc"):
        return str(item.get("kitchen_desc", "")).strip()

    # fallback para itens antigos ou criados sem kitchen_desc
    name = str(item.get("name", "")).strip()
    meta_desc = str(item.get("meta_desc", "")).strip()

    if name and meta_desc:
        return f"{name} | {meta_desc}".strip()

    return name


def count_pratos(account_id: str) -> int:
    ensure_account(account_id)
    return sum(1 for it in accounts[account_id].get("items", []) if it.get("kind") == "prato")


def can_delete_item(
    account_id: str,
    item: dict,
) -> bool:
    if account_id not in accounts:
        return False

    # Itens de pagamentos já concluídos não podem
    # ser apagados normalmente.
    if item.get("paid", False):
        return False

    if item.get("kind") == "extra":
        return True

    if item.get("kind") == "prato":
        account_items = accounts[
            account_id
        ].get(
            "items",
            [],
        )

        unpaid_dishes = sum(
            1
            for account_item
            in account_items
            if (
                account_item.get("kind")
                == "prato"
                and not account_item.get(
                    "paid",
                    False,
                )
            )
        )

        has_paid_items = any(
            account_item.get(
                "paid",
                False,
            )
            for account_item
            in account_items
        )

        # Antes do primeiro pagamento, mantém a
        # regra antiga. Depois de um pagamento,
        # permite apagar o único adicional.
        return (
            unpaid_dishes >= 2
            or has_paid_items
        )

    return False




def prepare_items_for_conta(
    account_id: str,
) -> list[dict]:
    account = ensure_account(
        account_id
    )

    items = account.get(
        "items",
        [],
    )

    for item in items:
        if not item.get("item_id"):
            item["item_id"] = new_item_id()

        item.setdefault(
            "paid",
            False,
        )

        item["_can_delete"] = (
            can_delete_item(
                account_id,
                item,
            )
        )

    return items






def find_order_for_item(account_id: str, item: dict):
    """Acha o pedido ligado a um item da conta."""
    oid = item.get("order_id")
    if oid:
        return get_order(int(oid))

    # fallback: tenta pelo pedido mais recente da conta
    order_ids = accounts.get(account_id, {}).get("orders", [])
    candidates = [get_order(pid) for pid in order_ids]
    candidates = [o for o in candidates if o]
    if candidates:
        return max(candidates, key=lambda x: x.get("id", 0))

    return None


def order_has_account_items(account_id: str, order_id: int) -> bool:
    """Confere se ainda existe algum prato/extra da conta vinculado ao pedido."""
    if account_id not in accounts:
        return False

    for it in accounts[account_id].get("items", []):
        if it.get("order_id") == order_id:
            return True
    return False


def create_default_account_for_order(pid: int):
    # Cada pedido nasce com uma conta própria (para manter "CONTA ABERTA" sempre)
    acc_id = f"pedido_{pid}"
    ensure_account(acc_id)
    if pid not in accounts[acc_id]["orders"]:
        accounts[acc_id]["orders"].append(pid)
    return acc_id


def move_order_to_account(pid: int, new_acc_id: str):
    """
    Move pedido para outra conta (ex: mesa_3, balcao_12, delivery_15).
    Se a conta antiga ficar vazia, remove.
    """
    o = get_order(pid)
    if not o:
        return

    old_acc = o.get("account_id")
    ensure_account(new_acc_id)

    # remove da antiga
    if old_acc and old_acc in accounts:
        if pid in accounts[old_acc]["orders"]:
            accounts[old_acc]["orders"].remove(pid)
        # se antiga ficou sem pedidos e for conta "pedido_*", remove pra não acumular lixo
        if len(accounts[old_acc]["orders"]) == 0 and old_acc.startswith("pedido_"):
            accounts.pop(old_acc, None)

    # adiciona na nova
    if pid not in accounts[new_acc_id]["orders"]:
        accounts[new_acc_id]["orders"].append(pid)

    o["account_id"] = new_acc_id


def mesa_account_id(mesa_label: str):
    # "Mesa 3" -> "mesa_3"
    num = mesa_label.split()[-1]
    return f"mesa_{num}"

def merge_account_items(old_acc: str, new_acc: str):  #atribuição de mesa = conta = mesa
    """
    Move itens da conta old_acc para new_acc (append),
    depois limpa itens antigos e remove conta do tipo pedido_* se fizer sentido.
    """
    if not old_acc or old_acc not in accounts:
        return

    ensure_account(new_acc)

    old_items = accounts[old_acc].get("items", [])
    if old_items:
        accounts[new_acc]["items"].extend(old_items)
        accounts[old_acc]["items"] = []

    # se for conta temporária do pedido, remove pra não acumular lixo
    if old_acc.startswith("pedido_"):
        # só remove se não tiver mais pedidos associados
        if len(accounts[old_acc].get("orders", [])) == 0:
            accounts.pop(old_acc, None)

def mesa_tem_movimento(account_id: str) -> bool:
    """Retorna True quando a mesa ainda possui pedido ou item vinculado."""
    if account_id not in accounts:
        return False

    acc = accounts[account_id]
    return bool(acc.get("orders")) or bool(acc.get("items"))


def mesa_ocupada_para_outro_pedido(account_id: str, order_id: int) -> bool:
    """
    Impede dois pedidos diferentes na mesma mesa.
    A mesa continua ocupada mesmo quando a conta já foi fechada/paga.
    """
    if account_id not in accounts:
        return False

    acc = accounts[account_id]
    pids = list(acc.get("orders", []))
    tem_itens = bool(acc.get("items"))

    if not pids and not tem_itens:
        return False

    # Se a mesa pertence somente a esse mesmo pedido, não bloqueia.
    if pids and all(pid == order_id for pid in pids):
        return False

    # Itens em uma mesa sem o pedido atual indicam que ela já está ocupada.
    if tem_itens and order_id not in pids:
        return True

    # Qualquer outro pedido vinculado bloqueia a atribuição.
    return any(pid != order_id for pid in pids)


def liberar_mesa_account(account_id: str):
    """
    Libera a mesa de verdade, preservando o histórico em contas pedido_<id>.

    - move cada pedido da mesa para sua conta própria;
    - preserva os itens da mesa;
    - marca as contas arquivadas como fechadas;
    - limpa a mesa para que ela volte a ficar disponível.
    """
    if account_id not in accounts or not account_id.startswith("mesa_"):
        return

    mesa_orders = list(accounts[account_id].get("orders", []))
    mesa_items = list(accounts[account_id].get("items", []))

    # Itens sem order_id (principalmente extras) ficam com o primeiro pedido.
    itens_sem_pedido = [
        it for it in mesa_items
        if it.get("order_id") not in mesa_orders
    ]

    for index, pid in enumerate(mesa_orders):
        o = get_order(pid)
        if not o:
            continue

        if len(mesa_orders) == 1:
            itens_do_pedido = list(mesa_items)
        else:
            itens_do_pedido = [
                it for it in mesa_items
                if it.get("order_id") == pid
            ]
            if index == 0:
                itens_do_pedido.extend(itens_sem_pedido)

        acc_pedido = create_default_account_for_order(pid)
        accounts[acc_pedido]["status"] = "Fechada"
        accounts[acc_pedido]["items"] = itens_do_pedido

        move_order_to_account(pid, acc_pedido)

        o["mesa_label"] = None
        o["conta_status"] = "Fechada"

    # A mesa somente fica disponível depois desta limpeza explícita.
    accounts[account_id]["items"] = []
    accounts[account_id]["orders"] = []
    accounts[account_id]["status"] = "Fechada"


def reset_mesa_account(account_id: str):
    """Compatibilidade com chamadas antigas: agora usa a liberação segura."""
    liberar_mesa_account(account_id)


def liberar_mesa_do_pedido(pid: int):
    """Ao cancelar um pedido vinculado a uma mesa, libera essa mesa."""
    o = get_order(pid)
    if not o:
        return

    acc_id = o.get("account_id")
    if acc_id and acc_id.startswith("mesa_"):
        liberar_mesa_account(acc_id)




HTML = """
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Atendimento Albergue</title>
<style>
 
  .order-desc {
  color: #e7eefc;
  white-space: pre-line;
  line-height: 1.35;
  font-size: 15px;

  background: rgba(255,255,255,.03);
  border: 1px solid rgba(159,176,199,.18);
  border-radius: 10px;
  padding: 10px 12px;

  max-height: 120px;
  overflow-y: auto;
  word-break: break-word;
}
  body { font-family: Arial; margin: 0; background:#0b0f14; color:#fff; }
  .wrap { display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 16px; padding: 16px; height: 100vh; box-sizing: border-box; }
  .panel { background:#111826; border:1px solid #223047; border-radius: 14px; padding: 14px; overflow: auto; }
  h1 { margin: 0 0 10px; font-size: 22px; }
  .hint { color:#9fb0c7; font-size: 13px; margin-bottom: 10px; }

  .topbar { display:flex; justify-content:space-between; align-items:center; gap:12px; }
  .toplinks { display:flex; gap:10px; align-items:center; }
  .linkbtn {
    text-decoration:none; display:inline-flex; align-items:center; justify-content:center;
    padding: 10px 12px; border-radius:12px; border:1px solid #2b3b56;
    background:#0f1622; color:#fff; font-weight:900; font-size:14px;
  }
  .linkbtn:hover { filter: brightness(1.08); }

  .section-separator { margin: 26px 0; padding-top: 18px; border-top: 1px solid #2b3b56; }

  .list { display: flex; flex-direction: column; gap: 10px; }
  .dish {
    background: linear-gradient(180deg, #162235, #101a2a);
    border: 1px solid #2b3b56;
    border-radius: 14px;
    padding: 14px;
    font-size: 18px;
    cursor: pointer;
    user-select: none;
    transition: transform .08s ease, border-color .08s ease, filter .08s ease;
  }
  .dish:hover { border-color:#4b6ea6; filter: brightness(1.05); }
  .dish:active { transform: translateY(2px) scale(0.995); }
  .dish.selected { border-color: #7aa7ff; box-shadow: 0 0 0 2px rgba(122,167,255,.18) inset; }

  .row { display:flex; gap: 10px; flex-wrap: wrap; align-items:center; }
  select, button, input, textarea {
    font-size: 16px; padding: 12px; border-radius: 12px; border:1px solid #2b3b56;
    background:#0f1622; color:#fff;
  }
  textarea { width: 100%; min-height: 90px; resize: vertical; }
  button {
    cursor:pointer; border-color:#3a5a8b; background: linear-gradient(180deg, #234a7a, #1a3558);
    font-weight: bold;
  }
  button:hover { filter: brightness(1.08); }
  .danger { border-color:#6b2b2b; background: linear-gradient(180deg, #6b2b2b, #401a1a); }
  .mini { font-size:14px; padding:10px 12px; }

  .chip {
    display:flex; justify-content: space-between; align-items:center;
    background:#0f1622; border:1px solid #24344b; border-radius: 12px;
    padding: 10px 12px; font-size: 16px;
  }
  .title2 { margin-top: 12px; font-size: 16px; font-weight: bold; }

  /* Badge conta */
  .badge {
    display:inline-flex; align-items:center; justify-content:center;
    padding:6px 10px; border-radius:999px; font-weight:900; letter-spacing:.4px;
    font-size:12px; border:1px solid #2b3b56; background:#0b1220; white-space:nowrap;
  }
  .badge-open { color:#ffb84d; border-color: rgba(255,184,77,.55); background:rgba(255,184,77,.08); }
  .badge-closed { color:#5CFF7A; border-color: rgba(92,255,122,.55); background:rgba(92,255,122,.08); }
  .badge-canceled {
  color:#ff5c5c;
  border-color: rgba(255,92,92,.65);
  background:rgba(255,92,92,.10);
  }

.order-canceled {
  opacity: .62;
  filter: grayscale(.25);
  background: linear-gradient(180deg, #111827, #0b101a) !important;
  border-color: rgba(255,92,92,.25) !important;
  }

  .muted { color:#9fb0c7; }

  /*  NOVO: layout do rodapé dos botões (2 colunas) */
  .order-actions {
    display:grid;
    grid-template-columns: 1fr 1fr;
    gap:12px;
    margin-top:6px;
    align-items:start;
  }
  .order-actions .left { display:flex; gap:10px; flex-wrap:wrap; }
  .order-actions .right { display:flex; gap:10px; flex-wrap:wrap; justify-content:flex-end; }
</style>
</head>
<body>
  <div class="wrap">
    <div class="panel">
      <div class="topbar">
        <div>
          <h1 style="margin:0;">ATENDIMENTO</h1>
          <div class="hint">1) Selecione o prato principal. 2) Escolha PF/Quentinha/Comercial e acompanhamentos. 3) Envie.</div>
        </div>
        <div class="toplinks">
          <a class="linkbtn" href="/mesas">Mesas</a>
          <a class="linkbtn" href="/cozinha" target="_blank">Cozinha</a>
        </div>
      </div>

      <div class="list" id="dishList">
        {% for d in dishes %}
          <div class="dish" data-name="{{d}}" onclick="selectDish('{{d}}')">{{d}}</div>
        {% endfor %}
      </div>
    </div>

    <div class="panel">
      <h1>PEDIDO</h1>

      <div class="row">
        <label><b>Tipo:</b></label>
        <select id="tipo">
          <option>PF</option>
          <option>Quentinha</option>
          <option>Comercial</option>
        </select>
      </div>


      <div class="title2">Prato principal</div>
      <div class="chip"><span id="pratoSelecionado">Nenhum</span><span></span></div>

      <div class="title2">Acompanhamentos</div>
      <div class="row">
        <label><b>Feijão:</b></label>
        <select id="feijao">
          <option value="Tropeiro">Tropeiro</option>
          <option value="De caldo">De caldo</option>
          <option value="Sem feijão">Sem feijão</option>
        </select>

        <label><b>Arroz:</b></label>
        <select id="arroz">
          <option value="Com arroz">Com</option>
          <option value="Sem arroz">Sem</option>
        </select>

        <label><b>Macarrão:</b></label>
        <select id="macarrao">
          <option value="Com macarrão">Com</option>
          <option value="Sem macarrão">Sem</option>
        </select>
      </div>

      <div class="title2">Comanda/Observação</div>
      <input id="obs_atendimento"
             placeholder="Ex: mesa 1, fulano, balcão... (opcional)"
             style="width:100%; box-sizing:border-box; margin-bottom:10px;">

      <div class="title2">Observação da cozinha</div>
      <textarea id="obs" placeholder="Ex: sem cebola, sem salada, pouco molho... (opcional)"></textarea>

      <form method="post" action="/add" onsubmit="return submitOrder()">
        <input type="hidden" name="payload_json" id="payload_json">
        <div class="row">
          <button type="submit">ENVIAR PEDIDO</button>
          <button type="button" class="danger" onclick="clearAll()">LIMPAR</button>
        </div>
      </form>

      <div class="section-separator"></div>

      <div class="title2">Pedidos enviados (mudar status)</div>

      {% if orders|length == 0 %}
        <div class="hint">Ainda não há pedidos enviados.</div>
      {% endif %}

      {% for o in orders %}
        <div class="chip {% if o.get('status') == 'Cancelado' %}order-canceled{% endif %}"
            style="flex-direction:column; align-items:stretch; gap:10px;">
          <div style="display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; align-items:center;">
            <b>
              Pedido {{o["id"]}}
              {% if o.get("mesa_label") %}
                <span class="muted">• {{o["mesa_label"]}}</span>
              {% elif o.get("direct_label") %}
                <span class="muted">• {{o["direct_label"]}}</span>
              {% endif %}
            </b>

            {% if o.get("status") == "Cancelado" %}
              <span class="badge badge-canceled">PEDIDO CANCELADO</span>
            {% elif o.get("conta_status") == "Fechada" %}
              <span class="badge badge-closed">CONTA FECHADA</span>
            {% else %}
              <span class="badge badge-open">CONTA ABERTA</span>
            {% endif %}

            <span class="muted"><b>{{o["status"]}}</b></span>
          </div>

          <div class="order-desc">{{o["desc"]}}</div>

          {% if o.get("obs_atendimento") %}
            <div class="muted" style="font-size:14px; margin-top:6px;">
              {{ o["obs_atendimento"] }}
            </div>
          {% endif %}

          <!--  NOVO: botões em 2 colunas (esquerda/direita) -->
          <div class="order-actions">
            <div class="left">
              <form method="post" action="/update_status">
                <input type="hidden" name="id" value="{{o['id']}}">
                <input type="hidden" name="status" value="Pronto">
                <button type="submit">Pronto</button>
              </form>

              <form method="post" action="/update_status">
                <input type="hidden" name="id" value="{{o['id']}}">
                <input type="hidden" name="status" value="Cancelado">
                <button type="submit" class="danger">Cancelado</button>
              </form>
            </div>

            <div class="right">
              <form method="get" action="/conta/{{o['account_id']}}">
                <button class="mini" type="submit">Conta</button>
              </form>

              <form method="get" action="/mesas">
                <input type="hidden" name="order_id" value="{{o['id']}}">
                <button class="mini" type="submit">Adicionar mesa</button>
              </form>
            </div>
          </div>

        </div>
      {% endfor %}

    </div>
  </div>

<script>
  let prato = null;

  function selectDish(name) {
    prato = name;
    document.getElementById("pratoSelecionado").innerText = name;
    document.querySelectorAll(".dish").forEach(el => {
      el.classList.toggle("selected", el.dataset.name === name);
    });
  }

  function clearAll() {
    prato = null;
    document.getElementById("pratoSelecionado").innerText = "Nenhum";
    document.getElementById("tipo").value = "PF";
    document.getElementById("feijao").value = "Tropeiro";
    document.getElementById("arroz").value = "Com arroz";
    document.getElementById("macarrao").value = "Com macarrão";
    document.getElementById("obs").value = "";
    document.getElementById("obs_atendimento").value = "";
    document.querySelectorAll(".dish").forEach(el => el.classList.remove("selected"));
  }

  function submitOrder() {
    if (!prato) {
      alert("Selecione o prato principal.");
      return false;
    }

    const payload = {
      tipo: document.getElementById("tipo").value,
      prato: prato,
      feijao: document.getElementById("feijao").value,
      arroz: document.getElementById("arroz").value,
      macarrao: document.getElementById("macarrao").value,
      obs: document.getElementById("obs").value.trim(),
      obs_atendimento: document.getElementById("obs_atendimento").value.trim(),
    };

    document.getElementById("payload_json").value = JSON.stringify(payload);
    clearAll();
    return true;
  }
</script>
</body>
</html>
"""



MESAS_HTML = """
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mesas</title>

<style>
  body { font-family: Arial; margin: 0; background:#0b0f14; color:#fff; }
  .panel { background:#111826; border:1px solid #223047; border-radius: 14px; padding: 14px; margin:16px; }
  .top { display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap; }
  a.btn {
    text-decoration:none; display:inline-flex; align-items:center; justify-content:center;
    padding: 10px 12px; border-radius:12px; border:1px solid #2b3b56;
    background:#0f1622; color:#fff; font-weight:900; font-size:14px;
  }
  a.btn:hover { filter: brightness(1.08); }

  .grid { display:grid; grid-template-columns: repeat(5, 1fr); gap:12px; margin-top:14px; }
  .card { border:1px solid #2b3b56; border-radius:14px; padding:14px; background:#0f1622; cursor:pointer; }
  .card.disabled {
    opacity:.45;
    cursor:not-allowed;
    filter:grayscale(.35);
  }
  .title { font-size:18px; font-weight:900; }
  .tag { margin-top:8px; display:inline-flex; padding:6px 10px; border-radius:999px; font-weight:900; font-size:12px; border:1px solid #2b3b56; }
  .free { color:#5CFF7A; border-color: rgba(92,255,122,.55); background:rgba(92,255,122,.08); }
  .busy { color:#ffb84d; border-color: rgba(255,184,77,.55); background:rgba(255,184,77,.08); }
  .hint { color:#9fb0c7; font-size: 13px; margin-top: 10px; }
  .actions { display:flex; gap:10px; flex-wrap:wrap; margin-top:14px; }
</style>
</head>
<body>
  <div class="panel">
    <div class="top">
      <div>
        <div style="font-weight:900; font-size:22px;">MESAS</div>
        {% if order_id %}
          <div class="hint">Modo selecionar: escolha uma mesa para o <b>Pedido {{order_id}}</b> ou use conta direta.</div>
        {% else %}
          <div class="hint">Clique numa mesa para abrir a conta da mesa.</div>
        {% endif %}
      </div>

  
       <a class="btn" href="/pedidos">Voltar</a>
       
</div>

   

    
   <div class="grid">
  {% for m in mesas %}
    {% set ocupada = status[m] == "Ocupada" %}

    <div class="card {% if order_id and ocupada %}disabled{% endif %}"
      {% if order_id and ocupada %}
        onclick="alert('Mesa ocupada. Feche/libere ou cancele o pedido atual antes de usar esta mesa.')"
      {% elif order_id %}
        onclick="location.href='/select_mesa?mesa={{ m }}&order_id={{ order_id }}'"
      {% else %}
        onclick="location.href='/conta/{{ mesa_account_id(m) }}'"
      {% endif %}
    >
      <div class="title">{{m}}</div>

      {% if status[m] == "Disponível" %}
        <div class="tag free">DISPONÍVEL</div>
      {% else %}
        <div class="tag busy">OCUPADA</div>
      {% endif %}
    </div>
  {% endfor %}
</div>

  </div>
</body>
</html>
"""


CONTA_HTML = """
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Conta</title>
<style>
  body { font-family: Arial; margin: 0; background:#0b0f14; color:#fff; }
  .wrap { display:grid; grid-template-columns: 1.1fr 0.9fr; gap:16px; padding:16px; height:100vh; box-sizing:border-box; }
  .panel { background:#111826; border:1px solid #223047; border-radius:14px; padding:14px; overflow:auto; }
  .topbar { display:flex; justify-content:space-between; align-items:center; gap:12px; margin-bottom:12px; }
  .linkbtn {
    text-decoration:none; display:inline-flex; align-items:center; justify-content:center;
    padding: 10px 12px; border-radius:12px; border:1px solid #2b3b56;
    background:#0f1622; color:#fff; font-weight:900; font-size:14px;
  }
  .linkbtn:hover { filter: brightness(1.08); }

  h1 { margin:0; font-size:22px; }
  .hint { color:#9fb0c7; font-size:13px; margin-top:6px; }

  .title2 { margin-top: 12px; font-size: 16px; font-weight: 900; }
  .row { display:flex; gap: 10px; flex-wrap: wrap; align-items:center; }
  select, button, input, textarea {
    font-size: 16px; padding: 12px; border-radius: 12px; border:1px solid #2b3b56;
    background:#0f1622; color:#fff;
  }
  textarea { width: 100%; min-height: 90px; resize: vertical; }
  button {
    cursor:pointer; border-color:#3a5a8b; background: linear-gradient(180deg, #234a7a, #1a3558);
    font-weight: 900;
  }
  button:hover { filter: brightness(1.08); }
  .danger { border-color:#6b2b2b; background: linear-gradient(180deg, #6b2b2b, #401a1a); }

  .sep { margin: 18px 0; padding-top: 14px; border-top:1px solid #2b3b56; }

  .item {
    display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; align-items:center;
    background:#0f1622; border:1px solid #24344b; border-radius:12px; padding:10px 12px;
    margin-top:10px;
  }
  .item-right { display:flex; align-items:center; gap:10px; margin-left:auto; }
  .delete-item-form { margin:0; }
  .delete-item-btn {
    width:30px; height:30px; padding:0; border-radius:999px;
    display:inline-flex; align-items:center; justify-content:center;
    font-size:22px; line-height:1; font-weight:900;
    color:#fff;
    border:1px solid #ff6b6b;
    background:#8b1e1e;
  }
  .muted { color:#9fb0c7; }
  .bigTotal { font-size:28px; font-weight: 900; margin-top:10px; }
</style>
</head>
<body>

<div class="wrap">

  <!-- ESQUERDA: adicionar -->
  <div class="panel">
    <div class="topbar">
      <h1>{{page_title}}</h1>
      <a class="linkbtn" href="/mesas">Mesas</a>
    </div>

    <div class="title2">Adicionar PRATO (vai para cozinha)</div>

    <form method="post" action="/conta/{{account_id}}/add_prato">
      <input type="hidden" name="order_id" value="{{order_id}}">
      <div class="row" style="margin-top:10px;">
        <label><b>Tipo:</b></label>
        <select name="tipo">
          <option>PF</option>
          <option>Quentinha</option>
          <option>Comercial</option>
        </select>

        <label><b>Prato:</b></label>
        <select name="prato">
          {% for d in dishes %}
            <option value="{{d}}">{{d}}</option>
          {% endfor %}
        </select>
      </div>

      <div class="row" style="margin-top:10px;">
        <label><b>Feijão:</b></label>
        <select name="feijao">
          <option value="Tropeiro">Tropeiro</option>
          <option value="De caldo">De caldo</option>
          <option value="Sem feijão">Sem feijão</option>
        </select>

        <label><b>Arroz:</b></label>
        <select name="arroz">
          <option value="Com arroz">Com</option>
          <option value="Sem arroz">Sem</option>
        </select>

        <label><b>Macarrão:</b></label>
        <select name="macarrao">
          <option value="Com macarrão">Com</option>
          <option value="Sem macarrão">Sem</option>
        </select>
      </div>

      <div class="title2">Obs cozinha (preparo):</div>
      <textarea name="obs" placeholder="Ex: sem cebola, pouco sal..."></textarea>

      <div class="row" style="margin-top:10px;">
        <label><b>Qtd:</b></label>
        <input name="qty" type="number" min="1" value="1" style="width:110px;">
        <button type="submit">Adicionar prato</button>
      </div>

      <div class="hint">* O preço do prato entra automaticamente.</div>
    </form>

    <div class="sep"></div>

    <div class="title2">Adicionar EXTRA (não vai para cozinha)</div>

    <form method="post" action="/conta/{{account_id}}/add_extra">
      <div class="row" style="margin-top:10px;">
        <select name="extra_name">
          {% for e in extras %}
            <option value="{{e['name']}}">{{e['name']}} — R$ {{money(e['price'])}}</option>
          {% endfor %}
        </select>

        <label><b>Qtd:</b></label>
        <input name="qty" type="number" min="1" value="1" style="width:110px;">
        <button type="submit">Adicionar extra</button>
      </div>
    </form>

    <div class="sep"></div>

    <div class="row">
      <form method="post" action="/conta/{{account_id}}/fechar">
        <button type="submit">Fechar conta</button>
      </form>

      {% if account_id.startswith("mesa_") %}
        <form method="post"
              action="/conta/{{account_id}}/liberar_mesa"
              onsubmit="return confirm('Liberar esta mesa? Ela ficará disponível para outro pedido.')">
          <button class="danger" type="submit">Liberar mesa</button>
        </form>
      {% endif %}

      <form method="post" action="/conta/{{account_id}}/abrir">
        <button type="submit">Reabrir conta</button>
      </form>

      
      <a class="linkbtn" href="/pedidos">Voltar</a>
    </div>

  </div>

  <!-- DIREITA: conta -->
  <div class="panel">
    <h1>{{conta_title}}</h1>

    {% if items|length == 0 %}
  <div class="hint" style="margin-top:10px;">
    Mesa vazia no momento. Para atribuir um pedido, use <b>“Adicionar mesa”</b> em um Pedido.
  </div>
{% endif %}


    {% for it in items %}
      <div class="item">
        <div>
          <div><b>{{it["name"]}}</b> <span class="muted">x{{it["qty"]}}</span></div>
          {% if it.get("kind") == "prato" and it.get("meta_desc") %}
            <div class="muted" style="margin-top:4px;">{{it["meta_desc"]}}</div>
          {% endif %}
        </div>

        <div class="item-right">
          <b>R$ {{money(it["subtotal"])}}</b>

          {% if it.get("_can_delete") %}
            <form class="delete-item-form" method="post" action="/conta/{{account_id}}/delete_item/{{it['item_id']}}">
              <button class="delete-item-btn" type="submit" title="Apagar item" onclick="return confirm('Apagar este item da conta?')">×</button>
            </form>
          {% endif %}
        </div>
      </div>
    {% endfor %}


    <div class="bigTotal" id="totalBox" data-total="{{ total }}">Total: R$ {{money(total)}}</div>

    <div class="sep"></div>
    
    <div class="title2">Troco</div>
    <div class="row" style="margin-top:10px;">
      <label><b>Recebido:</b></label>
      <input id="valorRecebido" type="number" step="0.01" min="0" placeholder="Ex: 50,00" style="width:160px;">
      <div class="chip" style="min-width:220px;">
         <b>Troco:</b> <span id="trocoLabel" style="margin-left:8px;">R$ 0,00</span>
      </div>
    </div>


</div>

<script>
  function fmtBR(v){
    v = Number(v || 0);
    return v.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function calcTroco(){
    const total = Number(document.getElementById("totalBox")?.dataset?.total || 0);
    const recebido = Number((document.getElementById("valorRecebido").value || "0").replace(",", "."));
    const troco = recebido - total;
    document.getElementById("trocoLabel").innerText = "R$ " + fmtBR(Math.max(0, troco));
  }

  document.addEventListener("input", (e) => {
    if (e.target && e.target.id === "valorRecebido") calcTroco();
  });
</script>

</body>
</html>
"""




# ---------------- ROUTES ----------------

@app.route("/")
def index():
    orders_sorted = priority_sort(orders)
    
    return render_template_string(HTML, dishes=DISHES, orders=orders_sorted)



@app.route("/add", methods=["POST"]) # legado
def add():
    global next_id
    import json

    payload = json.loads(request.form.get("payload_json", "{}"))

    tipo = payload.get("tipo", "PF")
    prato = payload.get("prato", "")
    feijao = payload.get("feijao", "")
    arroz = payload.get("arroz", "")
    macarrao = payload.get("macarrao", "")
    obs = payload.get("obs", "")
    obs_atendimento = payload.get("obs_atendimento", "")

    unit_price = item_price(tipo, prato)
    qty = 1

    status = "Em preparação"
    desc = f"{tipo} — {prato} | {feijao}, {arroz}, {macarrao}"
    if obs:
        desc += f" | Obs: {obs}"

    pid = next_id
    next_id += 1

    item_prato = {
        "kind": "prato",
        "name": prato,
        "qty": qty,
        "unit_price": unit_price,
        "subtotal": unit_price * qty,
        "kitchen_desc": desc,
        "order_id": pid,
    }

    # cria pedido (SEM guardar account_items aqui)
    o = {
        "id": pid,
        "desc": desc,
        "status": status,
        "obs_atendimento": obs_atendimento,
        "kitchen_seq": bump_kitchen_seq(),

        "conta_status": "Aberta",
        "account_id": None,

        "mesa_label": None,
        "direct_label": None,

        "desc_done": "",
        "desc_new": desc,
    }

    orders.append(o)

    # cria conta e adiciona o 1º item
    acc_id = create_default_account_for_order(pid)
    o["account_id"] = acc_id
    add_item_to_account(acc_id, item_prato)

    return redirect("/")


@app.route("/add_item", methods=["POST"])
def add_item():
    import json

    # 1) quem é o pedido existente?
    pid = int(request.form["id"])  # id do pedido existente (Pedido X)

    payload = json.loads(request.form.get("payload_json", "{}"))

    # 2) monta item (prato) exatamente como no /add
    tipo = payload.get("tipo", "PF")
    prato = payload.get("prato", "")
    feijao = payload.get("feijao", "")
    arroz = payload.get("arroz", "")
    macarrao = payload.get("macarrao", "")
    obs = payload.get("obs", "").strip()

    qty = int(payload.get("qty", 1))
    if qty < 1:
        qty = 1

    unit_price = item_price(tipo, prato)  # usa sua função de preço
    subtotal = unit_price * qty

    item_desc = f"{tipo} — {prato} | {feijao}, {arroz}, {macarrao}"
    if obs:
        item_desc += f" | Obs: {obs}"

    item_prato = {
        "kind": "prato",
        "name": prato,
        "qty": qty,
        "unit_price": unit_price,
        "subtotal": subtotal,
        "meta_desc": f"{feijao}, {arroz}, {macarrao}" + (f" | Obs: {obs}" if obs else ""),
        "kitchen_desc": item_desc,
        "order_id": pid,
        "meta": {
            "tipo": tipo,
            "feijao": feijao,
            "arroz": arroz,
            "macarrao": macarrao,
            "obs": obs,
        }
    }

    # 3) acha o pedido e a conta dele (sem criar outro pedido!)
    order = next((o for o in orders if o["id"] == pid), None)
    if not order:
        return redirect("/")

    acc_id = order.get("account_id")
    if not acc_id:
        # fallback: se por algum motivo o pedido não tem conta ainda
        acc_id = create_default_account_for_order(pid)
        order["account_id"] = acc_id


    # 4) adiciona o item na conta (fonte de verdade)
    add_item_to_account(acc_id, item_prato)

    if order.get("desc_new"):
        order["desc_new"] += "\n" + item_desc
    else:
        order["desc_new"] = item_desc

    rebuild_order_desc(order)

    if order.get("status") != "Cancelado":
        order["status"] = "Em preparação"
        order["kitchen_seq"] = bump_kitchen_seq()

    return redirect(f"/conta/{acc_id}")



@app.route("/update_status", methods=["POST"])
def update_status():
    pid = int(request.form["id"])
    new_status = request.form["status"]

    o = get_order(pid)
    if not o:
        return redirect("/")

       # CANCELAR PEDIDO
    if new_status == "Cancelado":
        account_id = o.get(
            "account_id"
        )

        account = (
            accounts.get(
                account_id,
                {}
            )
            if account_id
            else {}
        )

        account_items = list(
            account.get(
                "items",
                []
            )
        )

        linked_order_ids = list(
            account.get(
                "orders",
                []
            )
        )

        if len(linked_order_ids) <= 1:
            order_items = account_items

        else:
            order_items = [
                item
                for item in account_items
                if item.get("order_id") == pid
            ]

            unassigned_items = [
                item
                for item in account_items
                if not item.get("order_id")
            ]

            if (
                unassigned_items
                and linked_order_ids
                and pid == max(linked_order_ids)
            ):
                order_items.extend(
                    unassigned_items
                )

        has_paid_items = any(
            item.get(
                "paid",
                False
            )
            for item in order_items
        )

        if has_paid_items:
            return (
                "Pedido possui pagamento registrado.",
                409,
            )

        o["status"] = "Cancelado"

        liberar_mesa_do_pedido(pid)

        persist_current_state()

        return redirect("/")

        # VOLTAR PRONTO PARA EM PREPARAÇÃO
    if (
        new_status == "Em preparação"
        and o.get("status") == "Pronto"
    ):
        restored_desc = (
            o.get("last_ready_desc")
            or o.get("desc_done")
            or ""
        ).strip()

        done_desc = (
            o.get("desc_done")
            or ""
        ).strip()

        if restored_desc:
            if done_desc == restored_desc:
                o["desc_done"] = ""

            elif done_desc.endswith(
                "\n" + restored_desc
            ):
                o["desc_done"] = done_desc[
                    :-(len(restored_desc) + 1)
                ].rstrip()

            elif not done_desc:
                pass

            else:
                # Compatibilidade com pedidos antigos
                restored_desc = done_desc
                o["desc_done"] = ""

            o["desc_new"] = restored_desc
            rebuild_order_desc(o)

        o["last_ready_desc"] = ""
        o["status"] = "Em preparação"

        persist_current_state()

        return redirect("/")
    #  commit do NOVO quando marcar pronto
    if new_status == "Pronto":
        desc_new = (
            o.get("desc_new") 
            or ""
        ).strip()

        o["last_ready_desc"] = desc_new
        
        if desc_new:
            if o.get("desc_done"):
                o["desc_done"] += "\n" + desc_new
            else:
                o["desc_done"] = desc_new
            o["desc_new"] = ""

            # compat (se ainda usa o["desc"] em algum lugar)
            o["desc"] = o.get("desc_done", "")

    o["status"] = new_status

    persist_current_state()
    
    return redirect("/")



@app.route("/mesas")
def mesas():
    order_id = request.args.get("order_id", type=int)

    # status da mesa depende se a conta da mesa existe e está Aberta
    status_map = {}
    for m in MESAS:
        mid = mesa_account_id(m)
        
        if mid in accounts and mesa_tem_movimento(mid):
            # A mesa permanece ocupada mesmo se a conta já foi fechada/paga.
            status_map[m] = "Ocupada"
        else:
            status_map[m] = "Disponível"
                  

    return render_template_string(
        MESAS_HTML,
        mesas=MESAS,
        status=status_map,
        order_id=order_id,
        mesa_account_id=mesa_account_id,
    )


@app.route("/select_mesa")
def select_mesa():
    mesa = request.args.get("mesa")
    order_id = request.args.get(
        "order_id",
        type=int,
    )

    if mesa not in MESAS:
        abort(400)

    acc_mesa = mesa_account_id(mesa)
    ensure_account(acc_mesa)

    if (
        order_id
        and mesa_ocupada_para_outro_pedido(
            acc_mesa,
            order_id,
        )
    ):
        return redirect(
            f"/mesas?order_id={order_id}"
        )

    if not order_id:
        accounts[acc_mesa]["status"] = "Aberta"

        persist_current_state()

        return redirect(
            f"/conta/{acc_mesa}"
        )

    order = get_order(order_id)

    if not order:
        abort(404)

    old_account_id = order.get("account_id")

    if old_account_id == acc_mesa:
        return redirect("/pedidos")

    old_items = []

    if (
        old_account_id
        and old_account_id in accounts
    ):
        old_items = list(
            accounts[old_account_id].get(
                "items",
                [],
            )
        )

    move_order_to_account(
        order_id,
        acc_mesa,
    )

    if old_items:
        accounts[acc_mesa]["items"].extend(
            old_items
        )

        if old_account_id in accounts:
            accounts[old_account_id]["items"] = []

    if (
        old_account_id
        and old_account_id.startswith("pedido_")
        and old_account_id in accounts
        and not accounts[old_account_id].get("orders")
    ):
        accounts.pop(
            old_account_id,
            None,
        )

    order["mesa_label"] = mesa
    order["direct_label"] = None

    refresh_account_status(
        acc_mesa
    )

    order["conta_status"] = accounts[
        acc_mesa
    ]["status"]

    persist_current_state()

    return redirect("/pedidos")



# rota possivelmente legada da interface antiga
@app.route("/set_direct/<int:order_id>", methods=["POST"])
def set_direct(order_id):
    kind = request.form.get("kind", "").strip().lower()
    o = get_order(order_id)
    if not o:
        abort(404)

    if kind not in ("balcao", "delivery"):
        abort(400)

    acc_id = f"{kind}_{order_id}"
    ensure_account(acc_id)

    old_acc = o.get("account_id")

    if old_acc == acc_id:
        return redirect("/")
    
    old_items = []
    if old_acc and old_acc in accounts:
        old_items = list(accounts[old_acc].get("items", []))

    move_order_to_account(order_id, acc_id)

    # Move os itens da conta antiga para Balcão/Delivery também
    # (mesma ideia da mesa, para a conta não ficar zerada).
    if old_items:
        accounts[acc_id]["items"].extend(old_items)
        if old_acc in accounts:
            accounts[old_acc]["items"] = []

    if old_acc and old_acc.startswith("pedido_") and old_acc in accounts:
        if len(accounts[old_acc].get("orders", [])) == 0:
            accounts.pop(old_acc, None)

    o["mesa_label"] = None
    o["direct_label"] = "Balcão" if kind == "balcao" else "Delivery"

    refresh_account_status(acc_id)

    o["conta_status"] = accounts[acc_id]["status"]
    persist_current_state()

    return redirect("/")


@app.route("/conta/<account_id>")
def conta(account_id):
    # Mesas podem ser abertas mesmo quando ainda estão vazias.
    if account_id.startswith("mesa_"):
        ensure_account(account_id)
    elif account_id not in accounts:
        abort(404)

    account = accounts[account_id]

    page_title = "Conta"
    conta_title = "Conta"

    if account_id.startswith("mesa_"):
        number = account_id.split("_", 1)[1]
        page_title = f"Mesa {number}"
        conta_title = f"Conta da Mesa {number}"

    elif account_id.startswith("balcao_"):
        page_title = "Balcão"
        conta_title = "Conta do Balcão"

    elif account_id.startswith("delivery_"):
        page_title = "Delivery"
        conta_title = "Conta do Delivery"

    elif account_id.startswith("pedido_"):
        number = account_id.split("_", 1)[1]
        page_title = f"Pedido {number}"
        conta_title = f"Conta do Pedido {number}"

    items = prepare_items_for_conta(account_id)
    total = account_total(account_id)
    
    paid_total = account_paid_total(
        account_id
    )

    pending_total = account_pending_total(
        account_id
    )

    has_payments = (
        paid_total > 0.001
    )


    commandas = []

    for pid in account.get("orders", []):
        order = get_order(pid)

        if not order:
            continue

        comanda = (
            order.get("obs_atendimento")
            or ""
        ).strip()

        if comanda and comanda not in commandas:
            commandas.append(comanda)

    return render_template(
        "conta.html",
        account_id=account_id,
        page_title=page_title,
        conta_title=conta_title,
        account_status=account.get("status", "Aberta"),
        commandas=commandas,
        paid_total=paid_total,
        pending_total=pending_total,
        has_payments=has_payments,
        items=items,
        total=total,
        dishes=DISHES,
        extras=EXTRAS,
        money=money,
    )


@app.route("/conta/<account_id>/add_extra", methods=["POST"])
def conta_add_extra(account_id):
    if account_id not in accounts:
        abort(404)

    name = request.form.get(
        "extra_name",
        "",
    ).strip()

    qty = int(
        request.form.get("qty", "1")
        or 1
    )

    qty = max(1, qty)

    found = next(
        (
            extra
            for extra in EXTRAS
            if extra["name"] == name
        ),
        None,
    )

    if not found:
        return redirect(
            f"/conta/{account_id}"
        )

    unit_price = float(
        found["price"]
    )

    extra_item = {
        "kind": "extra",
        "name": name,
        "qty": qty,
        "unit_price": unit_price,
        "subtotal": unit_price * qty,
    }

    # A adição continua dentro do pedido existente.
    # Não cria um novo pedido.
    valid_order_ids = [
        pid
        for pid in accounts[account_id].get(
            "orders",
            [],
        )
        if get_order(pid)
    ]

    if valid_order_ids:
        extra_item["order_id"] = max(
            valid_order_ids
        )

    add_item_to_account(
        account_id,
        extra_item,
    )

    persist_current_state()

    return redirect(
        f"/conta/{account_id}"
    )



@app.route("/conta/<account_id>/add_prato", methods=["POST"])
def conta_add_prato(account_id):
    global next_id
    if account_id not in accounts:
        abort(404)

    tipo = request.form.get("tipo", "PF")
    prato = request.form.get("prato", "")
    feijao = request.form.get("feijao", "")
    arroz = request.form.get("arroz", "")
    macarrao = request.form.get("macarrao", "")
    obs = (request.form.get("obs", "") or "").strip()

    qty = int(request.form.get("qty", "1") or 1)
    qty = max(1, qty)

    # preço automático do prato
    unit_price = float(item_price(tipo, prato))  # <-- usa sua função/tabela
    subtotal = unit_price * qty

    # descrição "da cozinha" desse ITEM (pra anexar no pedido existente)
    qty_label = f" x{qty}" if qty > 1 else ""
    
    item_desc = f"{tipo} — {prato}{qty_label} | {feijao}, {arroz}, {macarrao}"
    if obs:
        item_desc += f" | Obs: {obs}"

   
    target_order = None
    candidates = [o for o in orders if o.get("account_id") == account_id]
    if candidates:
            target_order = max(candidates, key=lambda x: x.get("id", 0))


    # 2) se não existir nenhum pedido ainda, cria UM pedido inicial
    if target_order is None:
        pid = next_id
        next_id += 1

        target_order = {
            "id": pid,
            "desc": item_desc,  # começa com o primeiro prato
            "status": "Em preparação",
            "obs_atendimento": "",
            "conta_status": accounts[account_id]["status"],
            "account_id": account_id,
            "mesa_label": None,
            "direct_label": None,
            "desc_done": "",
            "desc_new": "",

            "kitchen_seq": bump_kitchen_seq(),
        }

        # labels pro painel/cozinha
        if account_id.startswith("mesa_"):
            target_order["mesa_label"] = "Mesa " + account_id.split("_")[1]
        elif account_id.startswith("balcao_"):
            target_order["direct_label"] = "Balcão"
        elif account_id.startswith("delivery_"):
            target_order["direct_label"] = "Delivery"

        orders.append(target_order)

        # vincula pedido na conta
        if target_order["id"] not in accounts[account_id]["orders"]:
            accounts[account_id]["orders"].append(target_order["id"])

    
    # ✅ novo prato entra como "NOVO"
    if target_order.get("desc_new"):
        target_order["desc_new"] += "\n" + item_desc
    else:
        target_order["desc_new"] = item_desc
        

    # volta pra cozinha e impede furar fila
    was_pronto = (target_order.get("status") == "Pronto")

    # sempre volta pra preparação
    target_order["status"] = "Em preparação"

    # SÓ empurra pro fim se ele estava pronto antes
    if was_pronto:
        target_order["kitchen_seq"] = bump_kitchen_seq()


    # compat (se você ainda usa desc em algum lugar)
    target_order["desc"] = "\n".join(filter(None, [
        target_order.get("desc_done", ""),
        target_order.get("desc_new", ""),
    ]))


    # 4) adiciona item na CONTA (lado direito)
    add_item_to_account(account_id, {
        "kind": "prato",
        "name": f"{tipo} — {prato}",
        "qty": qty,
        "unit_price": unit_price,
        "subtotal": subtotal,
        "meta_desc": f"{feijao}, {arroz}, {macarrao}" + (f" | Obs: {obs}" if obs else ""),
        "kitchen_desc": item_desc,
        "order_id": target_order["id"],
    })

    persist_current_state()

    return redirect(f"/conta/{account_id}")



@app.route("/conta/<account_id>/delete_item/<int:item_id>", methods=["POST"])
def conta_delete_item(account_id, item_id):
    if account_id not in accounts:
        abort(404)

    acc = accounts[account_id]
    items = acc.get("items", [])
    item = next((it for it in items if it.get("item_id") == item_id), None)

    if not item:
        return redirect(f"/conta/{account_id}")

    # aplica a regra do xzinho
    if not can_delete_item(account_id, item):
        return redirect(f"/conta/{account_id}")

    order = None

    if item.get("kind") == "prato":
        order = find_order_for_item(account_id, item)
        kitchen_desc = item_kitchen_desc(item)

        # Remove o prato da parte da cozinha também.
        # Primeiro tenta remover do NOVO; se não achar, tenta do JÁ PREPARADO.
        if order and kitchen_desc:
            new_text, removed_new = remove_first_matching_line(order.get("desc_new", ""), kitchen_desc)
            if removed_new:
                order["desc_new"] = new_text
            else:
                done_text, removed_done = remove_first_matching_line(order.get("desc_done", ""), kitchen_desc)
                if removed_done:
                    order["desc_done"] = done_text

            rebuild_order_desc(order)

            if order.get("desc_new"):
                order["status"] = "Em preparação"
            elif order.get("desc_done"):
                order["status"] = "Pronto"

    # Remove o item da conta.
    acc["items"] = [it for it in items if it.get("item_id") != item_id]

    # Se o prato apagado era o único item ligado àquele pedido, tira o pedido vazio dos painéis.
    if order and item.get("kind") == "prato" and not order_has_account_items(account_id, order.get("id")):
        oid = order.get("id")
        if oid in acc.get("orders", []):
            acc["orders"].remove(oid)
        orders[:] = [o for o in orders if o.get("id") != oid]

   
    refresh_account_status(
        account_id
    )  

    persist_current_state()

    return redirect(f"/conta/{account_id}")




@app.route("/conta/<account_id>/fechar",methods=["POST"],)
def fechar_conta(account_id):
    if account_id not in accounts:
        abort(404)

    account = accounts[
        account_id
    ]

    pending_items = [
        item
        for item in account.get(
            "items",
            [],
        )
        if not item.get(
            "paid",
            False,
        )
    ]

    if not pending_items:
        return redirect(
            f"/conta/{account_id}"
        )

    payment_batch = (
        next_payment_batch(
            account_id
        )
    )

    for item in pending_items:
        item["paid"] = True
        item["payment_batch"] = (
            payment_batch
        )

    record_payment(
    account_id,
    payment_batch,
    pending_items,
    )    

    refresh_account_status(
        account_id
    )

    persist_current_state()

    return redirect(
        f"/conta/{account_id}"
    )


@app.route("/conta/<account_id>/liberar_mesa", methods=["POST"])
def liberar_mesa(account_id):
    if account_id not in accounts:
        abort(404)

    if not account_id.startswith(
        "mesa_"
    ):
        abort(400)

    if (
        account_pending_total(
            account_id
        )
        > 0.001
    ):
        return {
            "ok": False,
            "error": (
                "Ainda existe valor pendente "
                "nesta mesa."
            ),
        }, 409

    liberar_mesa_account(
        account_id
    )

    persist_current_state()
    
    return redirect(
        "/pedidos"
    )


@app.route("/conta/<account_id>/abrir", methods=["POST"])
def abrir_conta(account_id):
    if account_id not in accounts:
        abort(404)

    account = accounts[
        account_id
    ]

    paid_items = [
        item
        for item in account.get(
            "items",
            [],
        )
        if item.get(
            "paid",
            False,
        )
    ]

    if not paid_items:
        refresh_account_status(
            account_id
        )

        persist_current_state()

        return redirect(
            f"/conta/{account_id}"
        )

    payment_batches = [
        int(item.get(
            "payment_batch",
            0,
        ))
        for item in paid_items
        if item.get(
            "payment_batch"
        )
    ]

    if payment_batches:
        last_batch = max(
            payment_batches
        )

        items_to_reopen = [
            item
            for item in paid_items
            if int(
                item.get(
                    "payment_batch",
                    0,
                )
            ) == last_batch
        ]

        mark_payment_reopened(
            account_id,
            last_batch,
        )    

    else:
        # Compatibilidade com itens antigos.
        items_to_reopen = paid_items

    for item in items_to_reopen:
        item["paid"] = False
        item.pop(
            "payment_batch",
            None,
        )

    refresh_account_status(
        account_id
    )

    persist_current_state()

    return redirect(
        f"/conta/{account_id}"
    )

@app.route(
    "/encerrar_expediente",
    methods=["POST"],
)
def encerrar_expediente():

    # 1. Não permite encerrar
    # enquanto ainda há pedido sendo preparado.
    for order in orders:
        if order.get("status") == "Em preparação":
            return (
                "Não é possível encerrar o expediente: "
                "há pedidos em preparação.",
                409,
            )

    # 2. Procura itens ainda não pagos.
    # Pedidos cancelados não contam como pendência.
    for account in accounts.values():

        for item in account.get(
            "items",
            [],
        ):
            if item.get(
                "paid",
                False,
            ):
                continue

            order_id = item.get(
                "order_id"
            )

            if order_id is not None:
                order = get_order(
                    order_id
                )

                if (
                    order
                    and order.get("status")
                    == "Cancelado"
                ):
                    continue

            return (
                "Não é possível encerrar o expediente: "
                "há valores ainda não pagos.",
                409,
            )

    # 3. Backup imediatamente antes da limpeza.
    backup_database()

    # 4. Limpa somente a operação.
    orders.clear()
    accounts.clear()

    # NÃO resetamos next_id.
    # NÃO apagamos payments.

    persist_current_state()

    return redirect(
        "/fechamento"
    )

@app.route("/fechamento")
def fechamento():
    date_str = request.args.get(
    "date",
    ""
    
).strip()

    if not date_str:
        date_str = (
        datetime.now()
        .astimezone()
        .date()
        .isoformat()
    )
        
    selected_date = datetime.strptime(
        date_str,
        "%Y-%m-%d",
)

    payment_dates = get_payment_dates_by_month(
        selected_date.year,
        selected_date.month,
)

    payments = get_payments_by_date(
        date_str
    )

    revenue = get_daily_revenue(
        date_str
    )

    monthly_revenue = get_monthly_revenue(
        selected_date.year,
        selected_date.month,
    )

    monthly_paid_count = get_monthly_paid_count(
    selected_date.year,
    selected_date.month,
)
    monthly_reopened_count = get_monthly_reopened_count(
    selected_date.year,
    selected_date.month,
)
    daily_revenue_series = (
    get_daily_revenue_by_month(
        selected_date.year,
        selected_date.month,
    )
)
    revenue_days_count = len(
    daily_revenue_series
)

    average_revenue_day = (
         monthly_revenue
         / revenue_days_count
         if revenue_days_count
         else 0
)

    best_revenue_day = (
        max(
            daily_revenue_series,
            key=lambda item: item["revenue"],
         )
         if daily_revenue_series
         else None
)

    daily_order_count = (
    get_daily_paid_order_count(
        date_str
    )
)

    daily_ticket_average = (
        revenue / daily_order_count
        if daily_order_count
        else 0
)
    monthly_order_count = (
    get_monthly_paid_order_count(
        selected_date.year,
        selected_date.month,
    )
)
   
    paid_count = sum(
    1
    for payment in payments
    if payment["status"] == "Pago"
)
    reopened_count = sum(
    1
    for payment in payments
    if payment["status"] == "Reaberto"
)

    return render_template(
    "fechamento.html",
    date=date_str,
    revenue=revenue,
    payments=payments,
    paid_count=paid_count,
    reopened_count=reopened_count,
    payment_dates=payment_dates,
    monthly_revenue=monthly_revenue,
    monthly_paid_count=monthly_paid_count,
    monthly_reopened_count=monthly_reopened_count,
    daily_revenue_series=daily_revenue_series,
    revenue_days_count=revenue_days_count,
    average_revenue_day=average_revenue_day,
    best_revenue_day=best_revenue_day,
    daily_order_count=daily_order_count,
    daily_ticket_average=daily_ticket_average,
    monthly_order_count=monthly_order_count,

)

@app.route("/api/payment-dates")
def payment_dates_api():
    year = request.args.get(
        "year",
        type=int,
    )

    month = request.args.get(
        "month",
        type=int,
    )

    if (
        year is None
        or month is None
        or month < 1
        or month > 12
    ):
        return {
            "payment_dates": []
        }, 400

    payment_dates = (
        get_payment_dates_by_month(
            year,
            month,
        )
    )

    return {
        "payment_dates": payment_dates
    }


# ---------------- COZINHA (somente visualização) ----------------

COZINHA_HTML = """
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Painel da Cozinha</title>

<style>
  body {
background: #f2f4f7;
color: #111;
font-family: Arial;
margin: 18px;
}

  h1 { margin: 0 0 14px; font-size: 34px; letter-spacing: 1px; }

   .pedido {
border: 2px solid #cfd6e0;
border-radius: 16px;
padding: 18px;
margin-bottom: 18px;
background: #ffffff;
}

  
  .top { display:flex; align-items: baseline; gap: 14px; flex-wrap: wrap; }
  .numero { font-size: 25px; font-weight: 800; }
  .mesa { font-size: 24px; font-weight: 900; color:#9fb0c7; }

  .statusTag {
    font-size: 22px;
    font-weight: 800;
    padding: 8px 14px;
    border-radius: 999px;
    border: 2px solid #333;
  }

  .preparacao { color: #fddc46; }
  .pronto { color: #1e8e3e; }
  .cancelado { color: #c62828; }

  .desc {
font-size: 20px;
margin-top: 12px;
line-height: 1.25;
color: #111;
}
 
 .desc-prato {
font-size: 35px;
line-height: 1.35;
white-space: pre-line;
 
}

</style>
</head>
<body>

<h1>COZINHA</h1>

{% if orders|length == 0 %}
  <div style="color:#9fb0c7; font-size:20px;">Sem pedidos no momento.</div>
{% endif %}

{% for o in orders %}
  <div class="pedido">
    <div class="top">
      {% if o.get("mesa_label") %}
        <div class="mesa">{{o["mesa_label"]}}</div>
      {% elif o.get("direct_label") %}
        <div class="mesa">{{o["direct_label"]}}</div>
      {% endif %}

      <div class="numero">Pedido {{o["id"]}}</div>

      {% if o["status"] == "Em preparação" %}
        <div class="statusTag preparacao">EM PREPARAÇÃO</div>
      {% elif o["status"] == "Pronto" %}
        <div class="statusTag pronto">PRONTO</div>
      {% elif o["status"] == "Cancelado" %}
        <div class="statusTag cancelado">CANCELADO</div>
      {% else %}
        <div class="statusTag">STATUS: {{o["status"]}}</div>
      {% endif %}
    </div>

{% if o.get("desc_new") %}
  <div class="desc" style="border:2px solid rgba(255,184,77,.55); padding:12px; border-radius:12px;">
    <div style="font-weight:900; color:#ffb84d; margin-bottom:8px;">
      🟠 NOVO
    </div>
    <div class="desc-prato">{{ o["desc_new"] }}</div>
  </div>
{% endif %}

{% if o.get("desc_done") %}
  <div class="desc" style="opacity:.55; margin-top:12px;">
    <div style="font-weight:900; color:#9fb0c7; margin-bottom:8px;">
      ⚪ Já preparado
    </div>
    <div class="desc-prato">{{ o["desc_done"] }}</div>
  </div>
{% endif %}

{% if not o.get("desc_new") and not o.get("desc_done") %}
  <div class="desc desc-prato">{{ o["desc"] }}</div>
{% endif %}

  </div>
{% endfor %}

<script>
  setTimeout(() => location.reload(), 2000);
</script>

</body>
</html>
"""

@app.route("/cozinha")
def cozinha():
    kitchen_orders = [
        order
        for order in orders
        if not order.get("hide_from_kitchen")
    ]

    orders_sorted = priority_sort(kitchen_orders)

    return render_template_string(
        COZINHA_HTML,
        orders=orders_sorted,
    )

@app.route("/nova-interface")
def nova_interface():
    mesa_status = {}

    for mesa in MESAS:
        account_id = mesa_account_id(mesa)

        mesa_status[mesa] = (
            "Ocupada"
            if mesa_tem_movimento(account_id)
            else "Disponível"
        )

    return render_template(
        "index.html",
        dishes=DISHES,
        prices=PRICES,
        extras=EXTRAS,
        mesas=MESAS,
        mesa_status=mesa_status,
    )

#atualiza a situação das mesas no momento em que o botão “Vincular mesa”

@app.route("/api/mesas-status")   
def api_mesas_status():
    status = {}

    for mesa in MESAS:
        account_id = mesa_account_id(mesa)

        status[mesa] = (
            "Ocupada"
            if mesa_tem_movimento(account_id)
            else "Disponível"
        )

    return {
        "ok": True,
        "mesas": status,
    }



# --------------------------------------------------
# TESTE DE CONEXÃO DA NOVA INTERFACE
# 
# --------------------------------------------------
# 

@app.route("/teste_novo_pedido", methods=["POST"])
def teste_novo_pedido():
    global next_id

    payload = request.get_json(silent=True) or {}
    raw_items = payload.get("items", [])

    if not isinstance(raw_items, list) or not raw_items:
        return {
            "ok": False,
            "error": "O pedido precisa ter pelo menos um item.",
        }, 400

    destination = payload.get("destination") or {}
    destination_type = str(
        destination.get("type", "none")
    ).strip().lower()

    if destination_type not in (
        "none",
        "delivery",
        "mesa",
    ):
        return {
            "ok": False,
            "error": "Esse destino não é válido.",
        }, 400

    selected_mesa = None
    selected_mesa_account = None

    if destination_type == "mesa":
        selected_mesa = str(
            destination.get("value", "")
        ).strip()

        if selected_mesa not in MESAS:
            return {
                "ok": False,
                "error": "Selecione uma mesa válida.",
            }, 400

        selected_mesa_account = mesa_account_id(
            selected_mesa
        )

        if mesa_tem_movimento(
            selected_mesa_account
        ):
            return {
                "ok": False,
                "error": (
                    f"{selected_mesa} já está ocupada. "
                    "Escolha outra mesa."
                ),
            }, 409

    obs_atendimento = str(
        payload.get("obs_atendimento", "")
    ).strip()[:200]

    prepared_items = []
    kitchen_lines = []

    for position, raw_item in enumerate(raw_items, start=1):
        if not isinstance(raw_item, dict):
            return {
                "ok": False,
                "error": f"Item {position} inválido.",
            }, 400

        kind = str(
            raw_item.get("kind", "")
        ).strip().lower()

        name = str(
            raw_item.get("name", "")
        ).strip()

        try:
            qty = int(raw_item.get("qty", 1))
        except (TypeError, ValueError):
            qty = 1

        qty = max(1, min(qty, 99))

        if kind == "prato":
            if name not in DISHES:
                return {
                    "ok": False,
                    "error": f"Prato inválido: {name or 'sem nome'}.",
                }, 400

            tipo = str(
                raw_item.get("tipo", "PF")
            ).strip()

            feijao = str(
                raw_item.get("feijao", "Tropeiro")
            ).strip()

            arroz = str(
                raw_item.get("arroz", "Com arroz")
            ).strip()

            macarrao = str(
                raw_item.get("macarrao", "Com macarrão")
            ).strip()

            obs = str(
                raw_item.get("obs", "")
            ).strip()[:200]

            if tipo not in (
                "PF",
                "Quentinha",
                "Comercial",
            ):
                return {
                    "ok": False,
                    "error": f"Tipo inválido no prato {name}.",
                }, 400

            unit_price = item_price(tipo, name)

            item_desc = (
                f"{tipo} — {name} | "
                f"{feijao}, {arroz}, {macarrao}"
            )

            if obs:
                item_desc += f" | Obs: {obs}"

            kitchen_desc = (
                f"x{qty} {item_desc}"
                if qty > 1
                else item_desc
            )

            prepared_items.append({
                "kind": "prato",
                "name": name,
                "qty": qty,
                "unit_price": unit_price,
                "subtotal": unit_price * qty,
                "meta_desc": (
                    f"{feijao}, {arroz}, {macarrao}"
                    + (f" | Obs: {obs}" if obs else "")
                ),
                "kitchen_desc": kitchen_desc,
                "meta": {
                    "tipo": tipo,
                    "feijao": feijao,
                    "arroz": arroz,
                    "macarrao": macarrao,
                    "obs": obs,
                },
            })

            kitchen_lines.append(kitchen_desc)
            continue

        if kind == "extra":
            available_prices = [
                float(extra.get("price", 0.0))
                for extra in EXTRAS
                if extra.get("name") == name
            ]

            try:
                submitted_price = float(
                    raw_item.get("price")
                )
            except (TypeError, ValueError):
                submitted_price = None

            unit_price = next(
                (
                    price
                    for price in available_prices
                    if submitted_price is not None
                    and abs(price - submitted_price) < 0.001
                ),
                None,
            )

            if unit_price is None:
                return {
                    "ok": False,
                    "error": f"Extra inválido: {name or 'sem nome'}.",
                }, 400

            prepared_items.append({
                "kind": "extra",
                "name": name,
                "qty": qty,
                "unit_price": unit_price,
                "subtotal": unit_price * qty,
            })
            continue

        return {
            "ok": False,
            "error": f"Tipo inválido no item {position}.",
        }, 400

    pid = next_id
    next_id += 1

    has_dishes = bool(kitchen_lines)

    if has_dishes:
        order_desc = "\n".join(kitchen_lines)
        status = "Em preparação"
        desc_new = order_desc
    else:
        order_desc = "Bebidas e extras"
        status = "Pronto"
        desc_new = ""

    mesa_label = None
    direct_label = None

    if destination_type == "delivery":
        account_id = f"delivery_{pid}"

        ensure_account(account_id)
        accounts[account_id]["status"] = "Aberta"

        if pid not in accounts[account_id]["orders"]:
            accounts[account_id]["orders"].append(pid)

        direct_label = "Delivery"

    elif destination_type == "mesa":
        account_id = selected_mesa_account

        ensure_account(account_id)
        accounts[account_id]["status"] = "Aberta"

        if pid not in accounts[account_id]["orders"]:
            accounts[account_id]["orders"].append(pid)

        mesa_label = selected_mesa

    else:
        account_id = create_default_account_for_order(pid)

    order = {
        "id": pid,
        "desc": order_desc,
        "status": status,
        "obs_atendimento": obs_atendimento,
        "kitchen_seq": bump_kitchen_seq(),

        "conta_status": "Aberta",
        "account_id": account_id,

        "mesa_label": mesa_label,
        "direct_label": direct_label,

        "desc_done": "",
        "desc_new": desc_new,

        "hide_from_kitchen": not has_dishes,
    }

    orders.append(order)

    for item in prepared_items:
        item["order_id"] = pid
        add_item_to_account(account_id, item)

    persist_current_state()

    return {
        "ok": True,
        "order_id": pid,
        "account_id": account_id,
        "account_url": f"/conta/{account_id}",
    }, 201





 # NOVA TELA DE PEDIDOS

@app.route("/pedidos")
def pedidos_page():
    pedidos_view = []

    for order in priority_sort(orders):
        pedido = dict(order)

        account_id = order.get(
            "account_id"
        )

        account = (
            accounts.get(account_id, {})
            if account_id
            else {}
        )

        account_items = list(
            account.get("items", [])
        )

        linked_order_ids = list(
            account.get("orders", [])
        )

        # Quando a conta possui apenas um pedido,
        # todos os itens pertencem ao card desse pedido.
        if len(linked_order_ids) <= 1:
            order_items = account_items

        else:
            order_items = [
                item
                for item in account_items
                if item.get("order_id")
                == order.get("id")
            ]

            # Extras antigos sem order_id aparecem apenas
            # no pedido mais recente da conta.
            unassigned_items = [
                item
                for item in account_items
                if not item.get("order_id")
            ]

            if (
                unassigned_items
                and linked_order_ids
                and order.get("id")
                == max(linked_order_ids)
            ):
                order_items.extend(
                    unassigned_items
                )

        pedido["_items"] = order_items

        pedido["_total"] = sum(
            float(
                item.get(
                    "subtotal",
                    0,
                )
            )
            for item in order_items
        )

        pedido["_paid_total"] = sum(
            float(
                item.get(
                    "subtotal",
                    0,
                )
            )
            for item in order_items
            if item.get(
                "paid",
                False,
            )
        )

        pedido["_pending_total"] = sum(
            float(
                item.get(
                    "subtotal",
                    0,
                )
            )
            for item in order_items
            if not item.get(
                "paid",
                False,
            )
        )

        pedidos_view.append(
            pedido
        )

    # Ordenação exclusiva da página /pedidos.
    # Só rebaixa pedidos que estão prontos
    # e totalmente pagos.
    def pedidos_overview_key(pedido):
        status = pedido.get("status")

        if status == "Em preparação":
            return 0

        if status == "Pronto":
            totalmente_concluido = (
                pedido.get(
                    "_paid_total",
                    0,
                ) > 0.001
                and pedido.get(
                    "_pending_total",
                    0,
                ) <= 0.001
            )

            if totalmente_concluido:
                return 2

            return 1

        if status == "Cancelado":
            return 3

        return 4

    pedidos_view.sort(
        key=pedidos_overview_key
    )
   
    return render_template(
        "pedidos.html",
        pedidos=pedidos_view,
        money=money,
    )





#CONTA ANTIGA
#@app.route("/conta/<account_id>")
def conta_nova(account_id):
    # Mesas podem ser abertas ainda vazias.
    if account_id.startswith("mesa_"):
        ensure_account(account_id)
    elif account_id not in accounts:
        abort(404)

    account = accounts[account_id]

    page_title = "Conta"
    conta_title = "Conta"

    if account_id.startswith("mesa_"):
        number = account_id.split("_", 1)[1]
        page_title = f"Mesa {number}"
        conta_title = f"Conta da Mesa {number}"

    elif account_id.startswith("balcao_"):
        page_title = "Balcão"
        conta_title = "Conta do Balcão"

    elif account_id.startswith("delivery_"):
        page_title = "Delivery"
        conta_title = "Conta do Delivery"

    elif account_id.startswith("pedido_"):
        number = account_id.split("_", 1)[1]
        page_title = f"Pedido {number}"
        conta_title = f"Conta do Pedido {number}"

    items = prepare_items_for_conta(
        account_id
    )

    total = account_total(
        account_id
    )

    return render_template(
        "conta.html",
        account_id=account_id,
        page_title=page_title,
        conta_title=conta_title,
        account_status=account.get(
            "status",
            "Aberta",
        ),
        items=items,
        total=total,
        dishes=DISHES,
        extras=EXTRAS,
        money=money,
    )   
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)