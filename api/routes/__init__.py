from fastapi import APIRouter
from controllers import health, items
from views.item import ItemView

router = APIRouter()
router.add_api_route("/health", health.live, methods=["GET"], tags=["health"])
router.add_api_route("/ready", health.ready, methods=["GET"], tags=["health"])
router.add_api_route("/items", items.index, methods=["GET"], response_model=list[ItemView], tags=["items"])
router.add_api_route("/items", items.create, methods=["POST"], response_model=ItemView, status_code=201, tags=["items"])
router.add_api_route("/items/{item_id}", items.show, methods=["GET"], response_model=ItemView, tags=["items"])
router.add_api_route("/items/{item_id}", items.update, methods=["PUT"], response_model=ItemView, tags=["items"])
router.add_api_route("/items/{item_id}", items.destroy, methods=["DELETE"], status_code=204, tags=["items"])
