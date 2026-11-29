"""FSM state groups for multi-step bot flows."""

from aiogram.fsm.state import State, StatesGroup


class TopUp(StatesGroup):
    amount_gb = State()
    awaiting_payment = State()
    receipt = State()


class RejectReason(StatesGroup):
    reason = State()


class ApprovePartial(StatesGroup):
    """How much of a receipt's amount actually arrived."""
    amount = State()


class MessageUser(StatesGroup):
    text = State()


class ChangePassword(StatesGroup):
    current_password = State()
    new_password = State()


class Broadcast(StatesGroup):
    text = State()


class GrantTraffic(StatesGroup):
    username = State()
    amount = State()


class WalletTopUp(StatesGroup):
    amount = State()
    receipt = State()


class DebtPayment(StatesGroup):
    receipt = State()


class ToggleWeekly(StatesGroup):
    username = State()


class GrantWallet(StatesGroup):
    telegram_id = State()
    amount = State()


class Partnership(StatesGroup):
    name = State()
    volume = State()
    method = State()


class SearchUser(StatesGroup):
    query = State()


class DeductWallet(StatesGroup):
    amount = State()


class NewInvoice(StatesGroup):
    target = State()
    amount = State()
    description = State()
    due = State()


class InvoicePayment(StatesGroup):
    receipt = State()


class PartPayment(StatesGroup):
    """The customer paying only part of an invoice or a weekly debt."""
    amount = State()


class RecordPartPayment(StatesGroup):
    """The superadmin recording part of a bill as paid outside the bot."""
    amount = State()


class PayAllBills(StatesGroup):
    receipt = State()


class SubPanel(StatesGroup):
    """A reseller making a panel for a colleague (routers/sub_panel.py)."""

    kind = State()
    source = State()
    username = State()
    password = State()


class CreateAdmin(StatesGroup):
    username = State()
    password = State()
    panel = State()
    traffic = State()
    expiry = State()
    telegram_id = State()


class SetPricePerGb(StatesGroup):
    value = State()


class SetEurRate(StatesGroup):
    value = State()


class SetCardNumber(StatesGroup):
    value = State()


class SetForceJoinChannel(StatesGroup):
    value = State()


class AddTutorial(StatesGroup):
    title = State()
    content = State()


class SetBulkPin(StatesGroup):
    value = State()


class PanelHistory(StatesGroup):
    username = State()


class ExportCredentials(StatesGroup):
    pin = State()


class AdjustTraffic(StatesGroup):
    """The superadmin adding traffic to a panel or taking it back."""
    username = State()
    amount = State()


class FestivalCode(StatesGroup):
    """A customer typing a gift code."""
    code = State()


class FestivalBuy(StatesGroup):
    receipt = State()


class GiftCodeAdmin(StatesGroup):
    """The superadmin typing a code of their own, or a code's minimum traffic."""
    code = State()
    min_gb = State()


class Announce(StatesGroup):
    content = State()
    label = State()
    channel = State()
class AddServer(StatesGroup):
    address = State()
    secret = State()


class NewSalesBot(StatesGroup):
    token = State()
    admin = State()
    domain = State()


class BotsNexraUrl(StatesGroup):
    url = State()


class ConnectTunnelManager(StatesGroup):
    url = State()
    key = State()
