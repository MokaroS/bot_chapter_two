from .commands_handlers import router as commands_router
from .callbacks_handler import router as callbacks_router
from .text_handlers import router as text_router
from .resume_handler import router as resume_router
from .inline_handlers import router as inline_router


router = commands_router
router.include_router(resume_router)
router.include_router(callbacks_router)
router.include_router(text_router)
router.include_router(inline_router)