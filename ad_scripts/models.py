from dataclasses import dataclass, field
from typing import Literal

ProductLine = Literal["auto", "medicare", "final_expense", "aca"]
AdFormat = Literal["yapper", "podcast", "drama", "reaction"]


@dataclass
class StemHook:
    index: int
    text: str  # 1-2 sentences: character, situation, emotion


@dataclass
class AdScript:
    hook: str
    body: str
    cta: str
    visual_notes: str
    product: ProductLine = ""
    format: AdFormat = ""
    stem: str = ""

    def to_dict(self) -> dict:
        return {
            "hook": self.hook,
            "body": self.body,
            "cta": self.cta,
            "visual_notes": self.visual_notes,
            "meta": {
                "product": self.product,
                "format": self.format,
                "stem": self.stem,
            },
        }
