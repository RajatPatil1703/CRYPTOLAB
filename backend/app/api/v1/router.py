from fastapi import APIRouter

from app.api.v1.endpoints import (
    health,
    catalog,
    caesar,
    monoalphabetic,
    playfair,
    hill,
    transposition,
    rc4,
    rsa,
    aes,
    des,
)


router = APIRouter()
router.include_router(rc4.router, tags=["RC4"])
router.include_router(aes.router, tags=["AES"])
router.include_router(des.router, tags=["DES"])

router.include_router(
    health.router,
    prefix="/health",
    tags=["health"]
)

router.include_router(
    catalog.router,
    tags=["catalog"]
)

router.include_router(
    caesar.router,
    tags=["Caesar Cipher"]
)

router.include_router(
    monoalphabetic.router,
    tags=["Monoalphabetic Cipher"]
)

router.include_router(
    playfair.router,
    tags=["Playfair Cipher"]
)

router.include_router(
    hill.router,
    tags=["Hill Cipher"]
)

router.include_router(
    transposition.router,
    tags=["Transposition Cipher"]
)

router.include_router(
    rsa.router,
    tags=["RSA"]
)

from app.api.v1.endpoints import chapter_labs
router.include_router(chapter_labs.router, tags=["Chapters 3 and 4"])

from app.api.v1.endpoints import security_labs
router.include_router(security_labs.router, tags=["Chapters 5 through 8"])

from app.api.v1.endpoints import completion_labs
router.include_router(completion_labs.router, tags=["Syllabus completion exercises"])
