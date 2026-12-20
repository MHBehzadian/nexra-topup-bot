from .start import router as start_router
from .calc import router as calc_router
from .topup import router as topup_router
from .change_password import router as change_password_router
from .wallet import router as wallet_router
from .admin_settings import router as admin_settings_router
from .user_search import router as user_search_router
from .traffic import router as traffic_router
from .partnership import router as partnership_router
from .tutorials import router as tutorials_router
from .approval import router as approval_router
from .festival import router as festival_router
from .announce import router as announce_router
from .sub_panel import router as sub_panel_router
from .sales_bots import router as sales_bots_router
from .tunnels import router as tunnels_router

all_routers = [
    start_router,
    calc_router,
    topup_router,
    change_password_router,
    wallet_router,
    # before admin_settings: while the section is off it answers its buttons
    tunnels_router,
    admin_settings_router,
    user_search_router,
    traffic_router,
    partnership_router,
    sub_panel_router,
    tutorials_router,
    approval_router,
    festival_router,
    announce_router,
    sales_bots_router,
]
